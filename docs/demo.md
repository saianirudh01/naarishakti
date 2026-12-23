# Demo script

Use the demo backend, which has synthetic sources and a scripted model. Restart it before each demo,
because the simulated failure only happens once per start.

```powershell
# Terminal 1
cd backend
..\.venv\Scripts\python.exe -m tests.demo_server

# Terminal 2
cd frontend
npm run dev
```

Open http://localhost:5173 in Chrome, press F12, then Ctrl+Shift+M, and choose a phone size.

| Step | Do this | Point out |
| --- | --- | --- |
| 1 | Open the page | Title, subtitle, six chips, no text box, no sideways scrolling |
| 2 | Click "How can I track my menstrual cycle?" | It sends at once: user message, loading, answer, source link |
| 3 | Press Tab to reach "What is PCOS?", then Enter | Visible focus ring, works with the keyboard alone. Space works too |
| 4 | Choose "How can I track changes in my sleep or energy across my cycle?" | Missing evidence message. The model is not called |
| 5 | Choose "What can I ask at my first prenatal visit?" | It fails on purpose, showing the error and a Retry button |
| 6 | Press Retry | The answer appears and the question is not repeated |

**Invalid input is rejected before the model is called.** In a third terminal:

```powershell
curl.exe -i -X POST http://127.0.0.1:8000/api/chat -H "content-type: application/json" -d '{\"promptId\":\"pcos_overview\",\"message\":\"hello\"}'
```

It returns HTTP 400 with `invalid_request`. The tests also prove that the model gets no calls:

```powershell
cd backend
..\.venv\Scripts\python.exe -m pytest -k "invalid_input or failure_case" -v
```

**Then show:** the four mockups in `docs/mockups/`, and the results in `docs/evaluation/`.

## Show real answers

Stop the demo backend and start the real one, which uses the approved sources and Groq:

```powershell
cd backend
..\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000
```

Click each chip and open its source links. Leave about 7 seconds between questions: Groq allows 10 a
minute and 100 a day, and past that the app shows the retryable error.

## Still needed before the final demo

- [x] Approved sources, so the real app can answer
- [x] All six chips giving sourced answers with working links from a real model
- [x] Both models compared
- [ ] Claims reviewed by a person, and one model chosen
