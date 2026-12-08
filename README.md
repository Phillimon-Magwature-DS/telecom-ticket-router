# Telecom Ticket Router

A customer writes “My wallet transfer is pending.” Which support team should handle it? This Python service retrieves similar labelled tickets, recommends one of four telecom queues, and returns a human-review decision when the evidence is weak or two queues score too closely.

## Run the demo

Use Python 3.12. From the repository root:

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python -m uvicorn app:app
```

Open http://127.0.0.1:8000/docs and try POST /route with the request below. Try “zzzqqq” to see the review path. GET /health exposes model version and indexed example count.

```json
{"text":"My wallet transfer is pending"}
```

The API returns a queue, the highest cosine similarity, its lead over the second queue, and a model version. A queue is a routing recommendation. Integration with a ticketing system is outside this demo.

## How it works

1. Fit a character 3–5 gram TF-IDF index on 40 labelled examples across network, billing, bundles and mobile money. Character fragments allow partial matches on related spellings.
2. Score each queue by its most similar indexed example. A narrow lead means two queues have similar supporting examples.
3. Tune minimum similarity and lead on 16 development examples. A wrong automatic assignment costs four units and unnecessary human review costs one. This illustrative cost assumption is configurable in router.py.
4. Freeze the thresholds for the 25-ticket test set. The API uses the same routing code as the evaluator. No external model API or customer account access is needed.

## Evaluation

| Measure | Held-out result |
|---|---:|
| Automatically assigned | 15 of 25 |
| Correct among automatic assignments | 15 of 15 |
| Sent to review | 10 of 25 |
| Correct final queue, including review | 20 of 25 |
| Five-class macro F1 | 0.803 |
| Constant-class accuracy baseline | 20% |

Five in-scope tickets reached review. All five tickets labelled for review were deferred. The comparison exposes the operational cost of conservative routing. Read evaluation.json for each decision or reproduce the report with `python evaluate.py`.

## Evidence and deployment limits

All 81 English examples were written for this demonstration. They include ambiguous and out-of-scope messages. Train, development and test texts are distinct, but share an author and vocabulary. The small test set cannot establish reliability on live carrier traffic. Similarity measures lexical overlap and is not a calibrated probability. A production pilot should evaluate unseen agent-labelled tickets over time, especially mixed-language messages and overlapping billing and bundle issues. This local demo does not persist request text.
