# listwise_v3

Trained 6 May 2031, compared with base on clicks_2031_04.

NDCG@10 went from 0.412 to 0.431. Recall@50 is flat (0.780 to 0.779).
Latency went up a bit, 11 ms to 16 ms at p95.

Queries with one word gain most. Long queries (5 words or more) lose
a little, 0.388 to 0.381, we think because text_match is weak there.

New products show up higher since is_new was added. Not clear yet if
people click them or if the model only learned the launch week.

Next: try without margin, look at long queries by hand.
