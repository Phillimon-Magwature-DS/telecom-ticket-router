"""Regenerate the held-out report, including individual errors."""
from collections import Counter
import json
from pathlib import Path
from sklearn.metrics import f1_score
from router import DATA, load_router

def evaluate():
    model = load_router()
    corpus = json.loads(DATA.read_text())
    expected, predicted, cases = [], [], []
    for team, splits in corpus.items():
        for text in splits["test"]:
            guess = model.route(text)["queue"]
            expected.append(team)
            predicted.append(guess)
            cases.append({"text": text, "expected": team, "predicted": guess})
    accepted = sum(p != "review" for p in predicted)
    correct = sum(a == b and b != "review" for a, b in zip(expected, predicted))
    return {"test_size": len(cases), "auto_routed": accepted, "correct_auto_routes": correct,
            "reviewed": len(cases)-accepted, "auto_route_accuracy": correct/accepted if accepted else None,
            "macro_f1": float(f1_score(expected, predicted, average="macro", zero_division=0)),
            "majority_baseline_accuracy": max(Counter(expected).values())/len(cases),
            "accuracy": sum(a == b for a,b in zip(expected,predicted))/len(cases),
            "thresholds": {"similarity": model.floor, "margin": model.margin}, "cases": cases}


if __name__ == "__main__":
    result = evaluate()
    Path(__file__).with_name("evaluation.json").write_text(json.dumps(result, indent=2)+"\n")
    print({k:v for k,v in result.items() if k != "cases"})
