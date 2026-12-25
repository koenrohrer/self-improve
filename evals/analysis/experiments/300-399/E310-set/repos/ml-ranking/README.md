# ml-ranking

Training configs and evaluation notes for the product ranking on the Pellmark shop search.

- `configs/` one YAML per model
- `eval/` notes and a table of offline results
- `features.md` what goes into the model
- `score.py` works out NDCG for a list of graded results

Example: `python3 score.py 3,2,0,1`
