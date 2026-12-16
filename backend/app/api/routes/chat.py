from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse

from app.schemas.chat import ChatRequest, ChatResponse, ErrorResponse
from app.services.chat import ChatService
from app.services.errors import ChatServiceError

router = APIRouter(tags=["chat"])


async def get_chat_service(request: Request) -> ChatService:
    return request.app.state.chat_service


@router.post(
    "/api/chat",
    response_model=ChatResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Unknown prompt ID, missing field, or extra request field."},
        413: {"model": ErrorResponse, "description": "Request body exceeds the configured limit."},
        503: {"model": ErrorResponse, "description": "Retryable provider, timeout, or draft validation failure."},
    },
    operation_id="create_chat_answer",
    summary="Answer one predefined women's health prompt",
    description=(
        "Accepts only a server-catalog promptId. The service retrieves up to three approved, "
        "topic-matched passages, skips generation when evidence is missing, validates model "
        "output and passage citations, and resolves source links on the server."
    ),
)
async def post_chat(
    body: ChatRequest,
    chat_service: ChatService = Depends(get_chat_service),
) -> ChatResponse | JSONResponse:
    try:
        return await chat_service.answer(body.promptId)
    except ChatServiceError:
        return JSONResponse(
            status_code=503,
            content={
                "error": {
                    "code": "chat_unavailable",
                    "message": "I couldn't load an answer. Please try again.",
                }
            },
        )
