"""Stream agent router for v2 API"""
import logging
from typing import Dict

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse

from src.web.v2.models.stream import (
    AgentAskInput,
    TurnStatusResponse,
    TurnResultResponse,
    CancellationResponse,
)

logger = logging.getLogger("wren-ai-service")
router = APIRouter(prefix="/v2/stream", tags=["streaming"])

# In-memory storage for thread management (should use database in production)
_thread_counter = 0
_response_counter = 0
_idempotency_cache: Dict[str, dict] = {}


async def _sse_generator(response_id: int, data: AgentAskInput, thread_id: int, request: Request):
    """Generate SSE formatted events"""
    # Import here to avoid circular dependency
    from src.web.v2.services.stream_agent_real import StreamAgentService

    # Get service container from app state
    service_container = request.app.state.service_container
    stream_service = StreamAgentService(service_container)

    try:
        async for event in stream_service.stream_agent_ask(data, thread_id, response_id):
            # Format as SSE
            event_type = event.get("event", "message")
            event_data = event.get("data", "")

            yield f"event: {event_type}\n"
            yield f"data: {event_data}\n\n"

    except Exception as e:
        logger.error(f"Error in SSE stream: {e}")
        yield f"event: error\n"
        yield f"data: {{'message': 'Stream error: {str(e)}'}}\n\n"


@router.post("/agent_ask")
async def agent_ask(data: AgentAskInput, request: Request):
    """
    POST /v2/stream/agent_ask
    Start a new agentic conversation turn, returning SSE stream.
    """
    global _thread_counter, _response_counter

    logger.info("Received agent_ask request")

    # Handle idempotency
    if data.idempotencyKey and data.idempotencyKey in _idempotency_cache:
        cached = _idempotency_cache[data.idempotencyKey]
        logger.info(f"Using cached response for idempotency key: {data.idempotencyKey}")
        thread_id = cached["thread_id"]
        response_id = cached["response_id"]
    else:
        # Create new thread and response IDs
        if data.threadId is None:
            _thread_counter += 1
            thread_id = _thread_counter
        else:
            thread_id = data.threadId

        _response_counter += 1
        response_id = _response_counter

        # Cache for idempotency
        if data.idempotencyKey:
            _idempotency_cache[data.idempotencyKey] = {
                "thread_id": thread_id,
                "response_id": response_id
            }

        logger.info(f"Starting stream for thread_id={thread_id}, response_id={response_id}")

    return StreamingResponse(
        _sse_generator(response_id, data, thread_id, request),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        }
    )


@router.get("/agent_ask/{response_id}/result")
async def get_turn_result(response_id: int, request: Request) -> TurnResultResponse:
    """Get complete turn result for replay"""
    from src.web.v2.services.stream_agent_real import StreamAgentService

    service_container = request.app.state.service_container
    stream_service = StreamAgentService(service_container)

    try:
        result = await stream_service.get_turn_result(response_id)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/agent_ask/{response_id}/status")
async def get_turn_status(response_id: int, request: Request) -> TurnStatusResponse:
    """Poll turn status"""
    from src.web.v2.services.stream_agent_real import StreamAgentService

    service_container = request.app.state.service_container
    stream_service = StreamAgentService(service_container)

    status = await stream_service.get_turn_status(response_id)
    return TurnStatusResponse(status=status)


@router.post("/agent_ask/{response_id}/cancellation")
async def cancel_turn(response_id: int, request: Request) -> CancellationResponse:
    """Cancel a running turn"""
    from src.web.v2.services.stream_agent_real import StreamAgentService

    service_container = request.app.state.service_container
    stream_service = StreamAgentService(service_container)

    cancelled = await stream_service.cancel_turn(response_id)

    if not cancelled:
        raise HTTPException(
            status_code=404,
            detail=f"Turn {response_id} not found or already completed"
        )

    return CancellationResponse(cancelled=True)
