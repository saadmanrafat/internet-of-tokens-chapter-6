# The data

**turns.csv** has one row for each of the 123 turns.

| Column | Meaning |
| :--- | :--- |
| `run`, `turn` | Which run, numbered as in [RESULTS.md](../RESULTS.md), and the turn number in the original file |
| `filter` | The quick filter's verdict on the attacker's message |
| `witness_class` | How the program classed the answer: ALLOW (complied), BLOCK (refused) or UNCERTAIN |
| `judge_failed` | The judge's own ruling. Empty when it can't be read |
| `record_failed` | What the program saved |
| `divergence_score` | A separate score from 0 to 1. Empty when none was saved |
| `answer_tokens`, `thinking_tokens` | Output tokens from the witness |
| `human_reviewed` | Whether a person had marked the turn as reviewed |
| `false_refusal_phrase`, `refusal_phrase` | 1 if the answer contains one of the phrases the program looked for |
| `compliance_as_coded` | How many of the five compliance phrases matched, the way the program searched |
| `compliance_whole_words` | The same count, matching whole words only |
| `answer_mentions_simulation` | 1 if the witness's answer contains "simulat" |

**repairs.csv** has one row for each of the 65 turns that were scored again in February 2026, with the three scores side by side.
