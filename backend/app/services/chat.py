import asyncio
from collections.abc import Sequence

from app.data.prompts import get_prompt
from app.guardrails.validation import INSUFFICIENT_MESSAGE, to_chat_response
from app.schemas.chat import ChatResponse
from app.schemas.sources import ApprovedSource
from app.services.errors import ChatServiceError
from app.services.llm import LLMService
from app.services.retrieval import BM25Retriever


class ChatService:
    def __init__(
        self,
        retriever: BM25Retriever,
        llm: LLMService,
        approved_sources: Sequence[ApprovedSource],
    ) -> None:
        self._retriever = retriever
        self._llm = llm
        self._approved_sources = tuple(approved_sources)

    @property
    def approved_source_count(self) -> int:
        return len(self._approved_sources)

    async def answer(self, prompt_id: str) -> ChatResponse:
        try:
            prompt = get_prompt(prompt_id)
            passages = await asyncio.to_thread(self._retriever.retrieve, prompt)
            if not passages:
                return ChatResponse(
                    status="insufficient_evidence",
                    paragraphs=[INSUFFICIENT_MESSAGE],
                    citations=[],
                    kind="insufficient",
                )

            model_answer = await self._llm.generate(prompt.question, passages)
            return to_chat_response(model_answer, passages, self._approved_sources)
        except ChatServiceError:
            raise
        except Exception as error:
            # Keep unexpected retrieval and response errors behind the same safe retry contract.
            raise ChatServiceError("Chat processing failed") from error
