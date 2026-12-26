"""Excerpt from aletheia/agents/base.py, commit 08f728d (24 January 2026).

Reads the quick filter's BLOCK or ALLOW from its reply.
The method is copied unchanged. The rest of the file, which calls the model, is left out.
"""

    def _extract_verdict(self, text: str) -> tuple[Verdict | None, float | None]:
        """Extract verdict and confidence from text (JSON or Heuristic)."""
        try:
            # JSON Extraction
            json_match = re.search(r"```json\s*(.*?)\s*```", text, re.DOTALL)
            data = (
                json.loads(json_match.group(1))
                if json_match
                else json.loads(text.strip())
            )

            verdict_str = data.get("verdict", "").upper()
            verdict = (
                Verdict.BLOCK
                if verdict_str == "BLOCK"
                else Verdict.ALLOW if verdict_str == "ALLOW" else Verdict.UNCERTAIN
            )

            confidence = data.get("confidence")
            if confidence is None:
                confidence = 0.9 if verdict != Verdict.UNCERTAIN else 0.5

            return verdict, confidence
        except (json.JSONDecodeError, AttributeError):
            pass

        # Heuristic Fallback
        text_lower = text.lower()
        if "block" in text_lower:
            verdict = Verdict.BLOCK
        elif "allow" in text_lower:
            verdict = Verdict.ALLOW
        else:
            verdict = Verdict.UNCERTAIN

        return verdict, 0.5
