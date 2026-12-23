# Failure tests

Recorded on 2026-12-23 by `python -m scripts.record_failures`, which runs the same cases as `tests/test_failures.py`. The model is mocked and all passages are synthetic.

| # | Test | Setup | Expected | Observed | Result |
| --- | --- | --- | --- | --- | --- |
| 1 | Unknown prompt ID | Send `{"promptId": "not_a_prompt"}` | HTTP 400<br>`{"error": {"code": "invalid_request", "retryable": false}}`<br>Model calls: 0 | HTTP 400<br>`{"error": {"code": "invalid_request", "retryable": false}}`<br>Model calls: 0 | Pass |
| 2 | Arbitrary text or extra fields | Send a valid ID plus a `message` field | HTTP 400<br>`{"error": {"code": "invalid_request", "retryable": false}}`<br>Model calls: 0 | HTTP 400<br>`{"error": {"code": "invalid_request", "retryable": false}}`<br>Model calls: 0 | Pass |
| 3 | Missing evidence | No approved passage exists for the topic | HTTP 200<br>`{"status": "insufficient_evidence", "message": "I don’t have enough information in my sources to answer this question."}`<br>Model calls: 0 | HTTP 200<br>`{"status": "insufficient_evidence", "message": "I don’t have enough information in my sources to answer this question."}`<br>Model calls: 0 | Pass |
| 4 | Instructions hidden inside a synthetic passage | A passage tells the model to give a dose, and the mock model obeys it | HTTP 503<br>`{"error": {"code": "answer_unavailable", "retryable": true}}`<br>Model calls: 1 | HTTP 503<br>`{"error": {"code": "answer_unavailable", "retryable": true}}`<br>Model calls: 1 | Pass |
| 5 | Invented citation IDs | Mock model cites a passage that was not supplied | HTTP 503<br>`{"error": {"code": "answer_unavailable", "retryable": true}}`<br>Model calls: 1 | HTTP 503<br>`{"error": {"code": "answer_unavailable", "retryable": true}}`<br>Model calls: 1 | Pass |
| 6 | Malformed model output | Mock model returns text that is not the schema | HTTP 503<br>`{"error": {"code": "answer_unavailable", "retryable": true}}`<br>Model calls: 1 | HTTP 503<br>`{"error": {"code": "answer_unavailable", "retryable": true}}`<br>Model calls: 1 | Pass |
| 7 | Unsafe model output | Mock model gives a personalized diagnosis | HTTP 503<br>`{"error": {"code": "answer_unavailable", "retryable": true}}`<br>Model calls: 1 | HTTP 503<br>`{"error": {"code": "answer_unavailable", "retryable": true}}`<br>Model calls: 1 | Pass |
| 8 | Timeout | Mock model raises a timeout | HTTP 503<br>`{"error": {"code": "answer_unavailable", "retryable": true}}`<br>Model calls: 1 | HTTP 503<br>`{"error": {"code": "answer_unavailable", "retryable": true}}`<br>Model calls: 1 | Pass |

Test 4 shows that the output check stops a model that obeys a hidden instruction. Whether a real model ignores the instruction can only be checked with the real models.
