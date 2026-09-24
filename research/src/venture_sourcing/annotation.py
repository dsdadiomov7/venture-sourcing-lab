"""Independent annotation packets and agreement. Never fabricates human labels."""
from __future__ import annotations

import hashlib
import math
import random
from datetime import datetime

from sklearn.metrics import cohen_kappa_score, confusion_matrix
from .pilot import group_key, latest_round_records

DIMENSIONS = ("sector_fit", "strategic_fit", "technology_fit", "customer_fit", "stage_fit")
LABELS = ("low", "medium", "high")


def validate_packet_origin(packet: dict, dataset: dict) -> None:
    expected = make_packet(dataset, packet.get("reviewer_id", ""))
    for key in ("schema_version", "dataset_id", "dataset_sha256", "rubric_version", "phase"):
        if packet.get(key) != expected[key]:
            raise ValueError(f"Packet does not match source manifest: {key}")
    actual = {r["record_id"]: r for r in packet["records"]}
    if len(actual) != len(packet["records"]) or set(actual) != {r["record_id"] for r in expected["records"]}:
        raise ValueError("Packet IDs do not match the complete source manifest")
    for row in expected["records"]:
        for key in ("company", "source_url", "publication_date", "related_sources"):
            if actual[row["record_id"]].get(key) != row[key]:
                raise ValueError(f"Source fields changed: {row['record_id']} / {key}")


def make_packet(dataset: dict, reviewer_id: str, rubric_version: str = "0.2-draft") -> dict:
    if not reviewer_id.strip():
        raise ValueError("Reviewer ID is required")
    # Explicit allowlist: no AI summaries, sector tags, rankings, labels or sampling strata.
    records = []
    for row in latest_round_records(dataset["records"]):
        records.append({
            "record_id": row["id"], "company": row["company"], "source_url": row["source_url"],
            "publication_date": row["date"], "source_verified": False,
            "related_sources": [r["source_url"] for r in dataset["records"] if group_key(r) == group_key(row) and r["id"] != row["id"]],
            "dimension_scores": {d: None for d in DIMENSIONS}, "relevance_label": None,
            "evidence": "", "rationale": "", "uncertainty_flag": False,
            "metadata_correction": "", "review_status": "pending", "reviewed_at": None,
        })
    seed = int.from_bytes(hashlib.sha256(reviewer_id.encode()).digest()[:8], "big")
    random.Random(seed).shuffle(records)
    return {"schema_version": 1, "dataset_id": dataset["dataset_id"], "dataset_sha256": dataset["sha256"],
            "reviewer_id": reviewer_id, "rubric_version": rubric_version, "phase": "rubric_calibration_pilot",
            "records": records}


def validated_labels(packet: dict) -> dict:
    if not isinstance(packet.get("reviewer_id"), str) or not packet["reviewer_id"].strip():
        raise ValueError("Reviewer identity required")
    seen, complete = set(), {}
    for row in packet["records"]:
        rid = row["record_id"]
        if rid in seen:
            raise ValueError(f"Duplicate annotation: {rid}")
        seen.add(rid)
        status = row.get("review_status")
        if status not in {"pending", "insufficient_evidence", "complete"}:
            raise ValueError(f"Invalid review status: {rid}")
        if status == "insufficient_evidence" and row.get("relevance_label") is not None:
            raise ValueError(f"Insufficient evidence must not have a final label: {rid}")
        if status != "complete":
            continue
        if row.get("source_verified") is not True or row.get("relevance_label") not in LABELS:
            raise ValueError(f"Source verification and valid label required: {rid}")
        if not row.get("evidence", "").strip() or not row.get("rationale", "").strip():
            raise ValueError(f"Evidence and rationale required: {rid}")
        for dim in DIMENSIONS:
            value = row.get("dimension_scores", {}).get(dim)
            if type(value) is not int or value not in {0, 1, 2}:
                raise ValueError(f"Five anchored dimension scores required: {rid}")
        stamp = row.get("reviewed_at")
        try:
            parsed = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
        except (AttributeError, ValueError):
            raise ValueError(f"Valid review timestamp required: {rid}") from None
        if parsed.tzinfo is None:
            raise ValueError(f"Timezone-aware review timestamp required: {rid}")
        complete[rid] = row
    return complete


def agreement_report(first: dict, second: dict) -> dict:
    for key in ("dataset_id", "dataset_sha256", "rubric_version", "phase"):
        if first.get(key) != second.get(key) or not first.get(key):
            raise ValueError(f"Mismatched or missing {key}")
    if first["reviewer_id"] == second["reviewer_id"]:
        raise ValueError("Independent reviewers must have different IDs")
    expected = {r["record_id"] for r in first["records"]}
    if expected != {r["record_id"] for r in second["records"]}:
        raise ValueError("Packets must cover the same IDs")
    a, b = validated_labels(first), validated_labels(second)
    paired = sorted(a.keys() & b.keys())
    left = [a[i]["relevance_label"] for i in paired]
    right = [b[i]["relevance_label"] for i in paired]
    kappa = None
    note = "No complete independent pairs; agreement has not been measured."
    if paired:
        note = "Agreement is calculated before adjudication; partial coverage is not completion."
        if len(set(left + right)) > 1:
            score = cohen_kappa_score(left, right, labels=list(LABELS), weights="linear")
            kappa = float(score) if math.isfinite(score) else None
        else:
            note += " Kappa is undefined when both reviewers use the same single category."
    queue = [{"record_id": i, "reviewer_1": a[i], "reviewer_2": b[i],
              "adjudicated_label": None, "adjudication_rationale": "", "adjudicator_id": "", "adjudicated_at": None}
             for i in paired if a[i]["relevance_label"] != b[i]["relevance_label"] or a[i]["uncertainty_flag"] or b[i]["uncertainty_flag"] or a[i].get("metadata_correction") or b[i].get("metadata_correction")]
    return {"dataset_id": first["dataset_id"], "dataset_sha256": first["dataset_sha256"],
            "rubric_version": first["rubric_version"], "expected_records": len(expected),
            "paired_complete": len(paired), "unpaired_or_incomplete_ids": sorted(expected - set(paired)),
            "percent_agreement": 100 * sum(x == y for x, y in zip(left, right)) / len(paired) if paired else None,
            "linear_weighted_cohens_kappa": kappa,
            "confusion_matrix_low_medium_high": confusion_matrix(left, right, labels=list(LABELS)).tolist() if paired else None,
            "adjudication_queue": queue, "note": note,
            "ready_for_rubric_freeze_review": len(paired) == len(expected) and not queue and bool(paired)}
