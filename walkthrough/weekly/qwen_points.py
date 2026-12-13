"""Apply the hosted shortlist's second Qwen pass and both ranking orders."""

import json
import math
from pathlib import Path

from run_local_llm import MODEL

PROMPT = json.loads(Path(__file__).with_name("qwen-prompt.json").read_text(encoding="utf-8"))


def question_payload(text, question):
    return {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": PROMPT["system"]},
            {"role": "user", "content": f"Profile: {text}\n\n{question} Reply Yes or No only."},
        ],
        "think": False,
        "stream": False,
        "options": PROMPT["options"],
        "logprobs": True,
        "top_logprobs": 20,
    }


def yes_support(response):
    """Normalize the first token's Yes and No probability mass."""
    msg = response["message"]
    if (response["model"] != MODEL or response["done"] is not True
            or response["done_reason"] not in ("stop", "length")
            or msg["role"] != "assistant" or msg.get("tool_calls")):
        raise ValueError("Unexpected response")
    if not response.get("logprobs"):
        raise RuntimeError("The 100-point assessment needs first-token log probabilities in Ollama.")
    first = response["logprobs"][0]
    if len(response["logprobs"]) != 1 or first["token"] != msg["content"]:
        raise ValueError("Expected exactly one answer token")
    votes = {"yes": 0.0, "no": 0.0}
    for candidate in first["top_logprobs"]:
        label = candidate["token"].strip().lower()
        if label in votes:
            value = candidate["logprob"]
            if not math.isfinite(value) or value > 0:
                raise ValueError("Invalid token weight")
            votes[label] += math.exp(value)
    total = votes["yes"] + votes["no"]
    if not 0.5 <= total <= 1.001 or first["token"].strip().lower() not in votes:
        raise ValueError("Insufficient support for a binary answer")
    return votes["yes"] / total


def points_for(p, customer_story=False):
    """Cap each narrow use case by the evidence for its parent category."""
    weights = PROMPT["weights"]
    raw = {}
    for category, detail in (("insurance", "core"), ("automation", "operations"),
                             ("benefits", "workplace")):
        base = PROMPT["base"][category]
        extra = weights[category] - base
        raw[category] = base * p[category] + extra * min(p[category], p[detail])
    strongest_area = max(p[k] for k in ("insurance", "automation", "benefits"))
    raw["fit"] = weights["fit"] * min(p["fit"], strongest_area)
    raw["evidence"] = weights["evidence"] * (p["evidence"] + int(customer_story)) / 2
    return {name: round(value, 1) for name, value in raw.items()}


def assess(replies, customer_story=False):
    if replies.keys() != PROMPT["questions"].keys():
        raise ValueError("Incomplete set of Qwen answers")
    try:
        support = {k: yes_support(answer) for k, answer in replies.items()}
    except (AttributeError, KeyError, ValueError, IndexError, TypeError):
        return None
    return points_for(support, customer_story)


def score_profiles(client, rows, descriptions, digest):
    for row, text in zip(rows, descriptions, strict=True):
        questions = PROMPT["questions"]
        size = len(text.encode()) + len(PROMPT["system"].encode())
        if size + max(len(q.encode()) for q in questions.values()) + 512 > PROMPT["options"]["num_ctx"]:
            raise ValueError("Profile too long for the 100-point assessment")
        replies = {k: client.call("/api/chat", question_payload(text, q)) for k, q in questions.items()}
        if client.fingerprint()["digest"] != digest:
            raise RuntimeError("Qwen changed between assessments")
        awards = assess(replies, bool(row.get("customer_story_url")))
        row["qwen_rubric"] = PROMPT["version"]
        row["qwen_points_status"] = "valid" if awards is not None else "invalid_response"
        row["qwen_points"] = round(sum(awards.values()), 1) if awards is not None else None
        for key in PROMPT["weights"]:
            row["points_" + key] = awards[key] if awards is not None else None


def rank_views(rows):
    """Rank the whole pool twice. Input order settles exact ties in both scores."""
    for name, primary, secondary in (
        ("qwen_default_rank", "qwen_raw", "qwen_points"),
        ("qwen_points_first_rank", "qwen_points", "qwen_raw"),
    ):
        eligible = []
        for row in rows:
            row[name] = None
            if row[primary] is not None:
                eligible.append(row)

        def key(row):
            # A valid zero takes precedence over a missing secondary score.
            other = row[secondary]
            return (-row[primary], other is None, -other if other is not None else 0)

        for rank, row in enumerate(sorted(eligible, key=key), 1):
            row[name] = rank
