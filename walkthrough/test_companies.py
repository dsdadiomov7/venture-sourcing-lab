"""Score a CSV of new companies with the archived rules and trained weights."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

LAB = Path(__file__).resolve().parent
sys.path[:0] = [str(LAB / "weekly"), str(LAB / "h15-runner")]
from baseline import score_record
from workflow_model import predict

def read_json(file):
    return json.loads((LAB / file).read_text())

def read_input(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fields = ["name", "stage", "customer", "product", "workflow"]
        if not set(fields) <= set(reader.fieldnames or []):
            raise ValueError("Expected CSV columns: " + ", ".join(fields))
        rows = [{k:(r[k] or "").strip() for k in fields} for r in reader]
    if not rows or any(not r["name"] or not any(r[k] for k in fields[2:]) for r in rows):
        raise ValueError("Each row needs a company name and descriptive evidence.")
    if len({r["name"].casefold() for r in rows}) != len(rows):
        raise ValueError("Use one row per distinct company name.")
    return rows

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--minilm", action="store_true", help="Download or reuse the public MiniLM encoder.")
    parser.add_argument("--qwen", action="store_true", help="Ask the locally installed Qwen model for evidence.")
    parser.add_argument("--out", type=Path, default=LAB/"results/custom-rankings.csv")
    args = parser.parse_args()
    rows = read_input(args.input)
    texts = ["\n".join(f"{k.title()}: {r[k]}" for k in ["customer","product","workflow"]) for r in rows]
    thesis = read_json("weekly/thesis.json")
    probabilities = predict(read_json("weekly/candidate-model.json"), [{"evidence_description":t} for t in texts])
    methods = ["keyword","tfidf"]
    for row, evidence, probs in zip(rows, texts, probabilities):
        result = score_record({"raw_text":evidence,"stage_normalized":row["stage"].lower()}, thesis)
        row.update(keyword=result["baseline_score"], keyword_matches=result["baseline_evidence"],
                   tfidf=round(float(probs @ [0,1,3]), 12))
    if args.minilm:
        from sentence_transformers import SentenceTransformer
        from october import linear_probabilities, cosine_scores
        model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device="cpu")
        model.max_seq_length = 256
        vec = model.encode(texts + [thesis["semantic_query"]], normalize_embeddings=True)
        probs = linear_probabilities(read_json("weekly/head.json"), vec[:-1])
        sims = cosine_scores(vec[:-1], vec[-1])
        for row,p,s in zip(rows,probs,sims):
            row.update(minilm=round(float(p @ [0,1,3]),12), similarity=round(float(s),12))
        methods += ["minilm","similarity"]
    if args.qwen:
        from make_requests import llm_request
        from run_local_llm import LocalOllama, run
        from parse_label import qwen_label
        with TemporaryDirectory() as temp:
            root = Path(temp)
            requests = [llm_request({"review_id":f"NEW-{i:03}","text":t},thesis) for i,t in enumerate(texts,1)]
            req = root / "requests.jsonl"
            req.write_text("".join(json.dumps(r)+"\n" for r in requests))
            run(req, root/"out", LocalOllama())
            version = json.loads((root/"out/manifest.json").read_text())["contract"]
            for i,row in enumerate(rows,1):
                record = json.loads((root/f"out/record-{i:03}.json").read_text())
                checked = record["prediction"]
                row.update(qwen_raw=qwen_label(record["raw_response"])["score"], qwen_checked=checked["score"],
                           qwen_status=checked["output_status"], qwen_evidence=checked["evidence"],
                           qwen_validation=checked["validation_error"], qwen_digest=version["model_digest"],
                           ollama_version=version["ollama_version"])
        methods += ["qwen_raw","qwen_checked"]
    for method in methods:
        def rank_key(row):
            tie = hashlib.sha256(("rank-20261129|"+row["name"].casefold()).encode()).hexdigest()
            score = row[method]
            return (score is None, -score if score is not None else 0, tie)
        for rank,row in enumerate(sorted(rows,key=rank_key),1):
            row[method+"_rank"] = rank
    args.out.parent.mkdir(parents=True,exist_ok=True)
    with args.out.open("w",newline="",encoding="utf-8") as file:
        writer = csv.DictWriter(file,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for m in methods:
        best = min(rows,key=lambda r:r[m+"_rank"])
        print(f"{m}: {best['name']} first ({best[m]})" if best[m] is not None else f"{m}: no valid scores")
    print("Results:", args.out)

if __name__ == "__main__":
    main()
