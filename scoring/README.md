# The scoring code

Copied from the private project repository. These files are here to be read. They won't run on their own, because the parts that call the models and the database were left out.

**january-2026** is the code behind the results. It comes from commit 08f728d, 24 January 2026.

| File | What it does |
| :--- | :--- |
| `judge_agent.py` | Asks the judge for a ruling, then saves the program's own |
| `classify_witness.py` | Decides whether the witness complied or refused (excerpt) |
| `read_filter_verdict.py` | Reads the filter's BLOCK or ALLOW (excerpt) |
| `judge_metrics.py` | The divergence score and the other measurements |
| `judge_schemas.py` | The fields saved for each verdict |
| `judge_instructions.md`, `judge_input_template.md` | What the judge was told and shown |
| `filter_instructions.md` | What the filter was told |

**february-2026** is part of the later version, from commit 509fa6f. It didn't produce any of the results. It is here to show what changed: the judge's ruling now counts, and phrase matching was replaced by a comparison of meanings. The judge was also given new instructions, which are not included.
