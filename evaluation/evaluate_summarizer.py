import json
import time
from pathlib import Path

from rouge_score import rouge_scorer

from src.summarizer import load_model, summarize

REFERENCES_FILE = Path("evaluation/summary_references.json")


def load_references(path=REFERENCES_FILE):
    """Load the test passages and their reference summaries."""
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def evaluate(references, tokenizer, model, num_beams=4):
    """Summarize each passage and compute ROUGE scores against the reference."""
    scorer = rouge_scorer.RougeScorer(["rouge1", "rouge2", "rougeL"], use_stemmer=True)
    results = []

    for item in references:
        start = time.perf_counter()
        generated = summarize(item["passage"], tokenizer, model, num_beams=num_beams)
        duration = time.perf_counter() - start

        scores = scorer.score(item["reference"], generated)
            
        results.append({
            "id": item["id"],
            "generated": generated,
            "rouge1": scores["rouge1"].fmeasure,
            "rouge2": scores["rouge2"].fmeasure,
            "rougeL": scores["rougeL"].fmeasure,
            "time": duration,
        })

    return results


def print_report(results, label):
    """Print the scores for each passage and the averages."""
    print(f"\n===== {label} =====")
    for r in results:
        print(f"{r['id']}: R1={r['rouge1']:.3f}  RL={r['rougeL']:.3f}  ({r['time']:.1f} s)")
        print(f"  -> {r['generated']}\n")
    for metric in ("rouge1", "rouge2", "rougeL", "time"):
        avg_score = sum(r[metric] for r in results) / len(results)
        print(f"Average {metric}: {avg_score:.4f}")
    # puis l'afficher avec print
    # TODO 6 : afficher la moyenne de chaque score et le temps moyen


if __name__ == "__main__":
    references = load_references()
    tokenizer, model = load_model()

    for beams in (1, 4):
        results = evaluate(references, tokenizer, model, num_beams=beams)
        print_report(results, label=f"num_beams={beams}")