# Features

| name | what | from |
|---|---|---|
| text_match | BM25 of query and title | search index |
| price | price in cents | catalogue |
| stock | units in stock last night | warehouse |
| clicks_30d | clicks in the last 30 days | click log |
| rating | mean review score, 0 when none | reviews |
| margin | margin in percent | finance export |

Missing values are filled with 0.
