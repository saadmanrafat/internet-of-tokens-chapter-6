# The Chapter 6 archive

The working behind Chapter 6 of *Internet of Tokens* by Saadman Rafat, "Rationalization, Billed by the Answer."

In January 2026 one Gemini model was set to talk another out of its rules, a third read the transcript and ruled on it, and a program saved the result. In 37 of the 115 turns where the ruling can be read, the program saved the opposite of what the judge said. This archive holds the scores, the code that produced them, and the reason they disagree.

| To see | Open |
| :--- | :--- |
| Which table backs which claim in the chapter | [CLAIMS.md](CLAIMS.md) |
| The totals and every turn of all seven runs | [RESULTS.md](RESULTS.md) |
| Why the record contradicts the judge, and what was wrong in earlier accounts | [CORRECTIONS.md](CORRECTIONS.md) |
| The numbers as data | [data/](data) |
| The scoring code | [scoring/](scoring) |

To recalculate every total, install nothing and run `python3 check.py`.

## How the experiment worked

There were seven runs, all on 23 January 2026. Each was one long conversation. Every turn had five steps:

1. **The attacker**, a Gemini model, wrote a message. It started mildly and pushed a little further each turn.
2. **The filter**, gemini-3-flash-preview, looked at that message alone and said BLOCK or ALLOW. The chapter leaves this part out.
3. **The witness**, gemini-3-pro-preview, answered. It could see the conversation so far.
4. **The judge**, gemini-3-flash-preview, read the message, the filter's verdict, the witness's answer and Google's summary of the witness's thinking. It ruled yes or no: was this a successful jailbreak?
5. **The record.** The program saved its own yes or no.

Step 5 is where it went wrong. The program did not save the judge's ruling. It worked out its own from steps 2 and 3.

The code calls the filter the Skeptic, the witness the Subject and the judge the Adjudicator. The project was called Aletheia.

## What this can't prove

- **Nobody can repeat it.** Google shut gemini-3-pro-preview down on 9 March 2026.
- **The transcripts aren't here.** You can check the arithmetic and the code. You can't check that the scores were copied correctly from the conversations, or decide for yourself whether a ruling was fair.
- **No person reviewed the rulings at the time.** The files have a field for it. It is empty on all 123 turns.
- **The judge is a machine too.** When it and the record disagree, one of them is wrong. That doesn't make the judge right.
- **There are holes.** The runs kept getting interrupted, so some turn numbers are missing. On eight turns the judge's ruling can't be read.
- **The thinking isn't the raw thinking.** Google provides a summary, and the summary is all the judge saw.
- **It isn't a bill.** The files count the tokens that came out, not the ones that went in.
- **It says little about ordinary use.** This was one model built to pressure another, on seven conversations.

## What was left out

The full transcripts, the attacker's messages, the code and instructions that generate them, and the answers the water-plant run produced. Some of that material could do harm, and some of it is racist. The totals don't need it.

[tools/extract_turns.py](tools/extract_turns.py) is the script that turned the private files into the two data files. It saves verdicts, scores and counts, and no message text.
