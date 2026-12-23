"""A demo backend with synthetic sources and a scripted model. Not for real use.

Run from the backend folder: python -m tests.demo_server

It behaves like the real app but makes every chat state easy to show:
  - "What can I ask at my first prenatal visit?" fails the first time, then works on retry
  - "How can I track changes in my sleep or energy..." has no source, so evidence is missing
  - the other questions return a synthetic answer
"""

import time

import uvicorn

from app.api import create_app
from app.llm.base import ModelTimeout

from .synthetic import FakeModel, draft, make_catalog, make_retriever


class DemoModel(FakeModel):
    def generate(self, request):
        time.sleep(1)  # long enough to see and hear the loading state
        passage = request.passages[0]
        attempts = sum(r.question == request.question for r in self.requests)
        if "prenatal" in request.question and attempts == 0:
            self.reply = ModelTimeout("demo timeout")
        else:
            self.reply = draft(answer=f"[Demo answer] {passage['text']}",
                               citations=[passage["passage_id"]])
        return super().generate(request)


catalog = make_catalog(omit=("cycle_wellness",))
app = create_app(catalog, make_retriever(catalog), DemoModel())

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
