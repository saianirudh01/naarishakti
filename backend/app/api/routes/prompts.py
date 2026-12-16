from fastapi import APIRouter

from app.data.prompts import PROMPTS
from app.schemas.catalog import PromptCatalogItem, PromptCatalogResponse

router = APIRouter(tags=["catalog"])


@router.get(
    "/api/prompts",
    response_model=PromptCatalogResponse,
    operation_id="list_chat_prompts",
    summary="List the six supported chat prompts",
    description=(
        "Returns the server-owned prompt IDs, topic labels, and canonical questions. "
        "Only these prompt IDs are accepted by POST /api/chat."
    ),
)
async def list_prompts() -> PromptCatalogResponse:
    return PromptCatalogResponse(
        prompts=[
            PromptCatalogItem(promptId=prompt.prompt_id, topic=prompt.topic, question=prompt.question)
            for prompt in PROMPTS
        ]
    )
