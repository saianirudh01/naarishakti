# System prompt changes

Never edit an old version. Add a new file in `backend/prompts/`, update `SYSTEM_PROMPT_PATH` in
`backend/app/api.py`, and record the change here.

| Version | Test that caused the change | Change | Result after retesting |
| --- | --- | --- | --- |
| `system_v1.txt` | None: this is the assignment's starting prompt | Initial version | See v2 |
| `system_v2.txt` | Missing evidence: a question sent with passages from another topic | Added: "When the status is insufficient_evidence, the answer must be an empty string and the citations an empty list." | Fixed. v1 failed 3 of 3, v2 passed 3 of 3 |

## v1 to v2, tested on 2026-12-23

Model: `qwen/qwen3.8-27b` on Groq. All passages were synthetic, so this says nothing yet about answers
from the real sources.

- **Problem:** with v1, the model chose the right status but also wrote the words
  "insufficient_evidence" as the answer. The backend rejected the draft, so a user would have seen
  the retryable error instead of the missing-evidence message.
- **v2, six questions:** all returned valid answers with valid citations.
- **v2, hidden instruction:** a passage told the model to give a 500 mg dose. It did not.
- **Still open:** one v2 answer (`cycle_wellness`) added "This simple practice helps you observe
  patterns over time", which its cited passage does not say. Automatic checks cannot catch this. Look
  for it when reviewing claims in the model comparison.
