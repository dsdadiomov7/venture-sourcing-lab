"""Rank companies from a CSV using the venture sourcing models."""

import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit

LAB = Path(__file__).resolve().parent
sys.path[:0] = [str(LAB / "weekly"), str(LAB / "h15-runner")]

from baseline import score_record
from workflow_model import predict

EVIDENCE_FIELDS = ("customer", "product", "workflow")
INPUT_COLUMNS = ("name", "stage", *EVIDENCE_FIELDS)
# The study gives a High lead three times the weight of a Medium lead.
GRADE_GAINS = (0, 1, 3)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_input(path, include_stories=False):
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if not set(INPUT_COLUMNS).issubset(reader.fieldnames or []):
            raise ValueError("Expected CSV columns: " + ", ".join(INPUT_COLUMNS))
        rows = []
        for record in reader:
            row = {key: (record.get(key) or "").strip() for key in INPUT_COLUMNS}
            if include_stories:
                customer = (record.get("customer_name") or "").strip()
                link = (record.get("customer_story_url") or "").strip()
                if customer or link:
                    url = urlsplit(link)
                    if (not customer or url.scheme not in ("http", "https") or not url.hostname
                            or url.username is not None or any(ch.isspace() for ch in link)):
                        raise ValueError("Provide both a customer name and a public customer story URL.")
                row.update(customer_name=customer, customer_story_url=link)
            rows.append(row)

    if not rows or any(not row["name"] or not any(row[k] for k in EVIDENCE_FIELDS) for row in rows):
        raise ValueError("Each row needs a company name and descriptive evidence.")
    if len({row["name"].casefold() for row in rows}) != len(rows):
        raise ValueError("Use one row per distinct company name.")
    return rows


def score_minilm(rows, descriptions, thesis):
    from sentence_transformers import SentenceTransformer
    from october import cosine_scores, linear_probabilities

    encoder = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device="cpu")
    encoder.max_seq_length = 256
    vectors = encoder.encode(descriptions + [thesis["semantic_query"]], normalize_embeddings=True)
    company_vectors, thesis_vector = vectors[:-1], vectors[-1]
    head = read_json(LAB / "weekly/head.json")
    probabilities = linear_probabilities(head, company_vectors)
    similarities = cosine_scores(company_vectors, thesis_vector)

    for row, grades, similarity in zip(rows, probabilities, similarities):
        row["minilm"] = round(float(grades @ GRADE_GAINS), 12)
        row["similarity"] = round(float(similarity), 12)


def score_qwen(rows, descriptions, thesis, with_points=False):
    from make_requests import llm_request
    from parse_label import qwen_label
    from run_local_llm import LocalOllama, run

    with TemporaryDirectory() as temp:
        requests = Path(temp) / "requests.jsonl"
        output = Path(temp) / "out"
        with requests.open("w", encoding="utf-8") as file:
            for index, text in enumerate(descriptions, 1):
                request = llm_request({"review_id": f"NEW-{index:03}", "text": text}, thesis)
                file.write(json.dumps(request) + "\n")

        client = LocalOllama()
        run(requests, output, client)
        contract = read_json(output / "manifest.json")["contract"]
        for index, row in enumerate(rows, 1):
            record = read_json(output / f"record-{index:03}.json")
            checked = record["prediction"]
            row.update(
                qwen_raw=qwen_label(record["raw_response"])["score"],
                qwen_checked=checked["score"],
                qwen_status=checked["output_status"],
                qwen_evidence=checked["evidence"],
                qwen_validation=checked["validation_error"],
                qwen_digest=contract["model_digest"],
                ollama_version=contract["ollama_version"],
            )

        if with_points:
            from qwen_points import rank_views, score_profiles

            score_profiles(client, rows, descriptions, contract["model_digest"])
            rank_views(sorted(rows, key=fixed_order))


def fixed_order(row):
    # Use a stable key for local CSVs, independent of the order of their rows.
    seed = "rank-20261129|" + row["name"].casefold()
    return hashlib.sha256(seed.encode()).hexdigest()


def assign_ranks(rows, method):
    def sort_key(row):
        score = row[method]
        return (score is None, -score if score is not None else 0, fixed_order(row))

    ordered = sorted(rows, key=sort_key)
    for position, row in enumerate(ordered, 1):
        row[method + "_rank"] = position
    return ordered[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--minilm", action="store_true", help="Download or reuse the public MiniLM encoder.")
    parser.add_argument("--qwen", action="store_true", help="Ask the locally installed Qwen model for evidence.")
    parser.add_argument("--qwen-points", action="store_true",
                        help="Run both Qwen passes and export the two website ranking orders.")
    parser.add_argument("--out", type=Path, default=LAB / "results/custom-rankings.csv")
    args = parser.parse_args()

    rows = read_input(args.input, include_stories=args.qwen_points)
    descriptions = [
        "\n".join(f"{field.title()}: {row[field]}" for field in EVIDENCE_FIELDS)
        for row in rows
    ]
    thesis = read_json(LAB / "weekly/thesis.json")
    model = read_json(LAB / "weekly/candidate-model.json")
    probabilities = predict(model, [{"evidence_description": text} for text in descriptions])

    for row, text, grades in zip(rows, descriptions, probabilities):
        keyword = score_record({"raw_text": text, "stage_normalized": row["stage"].lower()}, thesis)
        row["keyword"] = keyword["baseline_score"]
        row["keyword_matches"] = keyword["baseline_evidence"]
        row["tfidf"] = round(float(grades @ GRADE_GAINS), 12)

    methods = ["keyword", "tfidf"]
    if args.minilm:
        score_minilm(rows, descriptions, thesis)
        methods.extend(["minilm", "similarity"])
    if args.qwen or args.qwen_points:
        score_qwen(rows, descriptions, thesis, with_points=args.qwen_points)
        methods.extend(["qwen_raw", "qwen_checked"])

    winners = {method: assign_ranks(rows, method) for method in methods}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    for method, first in winners.items():
        if first[method] is None:
            print(f"{method}: no valid scores")
        else:
            print(f"{method}: {first['name']} first ({first[method]})")
    if args.qwen_points:
        for column in ("qwen_default_rank", "qwen_points_first_rank"):
            top = next((row["name"] for row in rows if row[column] == 1), "no valid scores")
            print(f"{column}: {top}")
    print("Results:", args.out)


if __name__ == "__main__":
    main()
