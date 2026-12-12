"""Stream data models for v2 API"""
from enum import Enum
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class TurnStatus(str, Enum):
    """Turn status values"""
    NOT_STARTED = "NOT_STARTED"
    RUNNING = "RUNNING"
    FINISHED = "FINISHED"
    INTERRUPTED = "INTERRUPTED"
    FAILED = "FAILED"


class AgentAskInput(BaseModel):
    """Input for agent ask request"""
    question: str = Field(..., description="User's question")
    threadId: Optional[int] = Field(None, description="Existing thread ID to continue conversation")
    memoryNamespace: Optional[str] = Field(None, description="Memory namespace for user context")
    attachments: Optional[List[str]] = Field(default_factory=list, description="Upload session IDs")
    idempotencyKey: str = Field(..., description="Idempotency key for retry safety")


class ThinkingChunk(BaseModel):
    """Thinking stream chunk"""
    block_id: str
    content: str
    index: int


class ToolCall(BaseModel):
    """Tool call information"""
    id: str
    name: str
    arguments: Dict[str, Any]


class ToolResult(BaseModel):
    """Tool execution result"""
    id: str
    result: Any
    error: Optional[str] = None


class AnswerChunk(BaseModel):
    """Answer stream chunk"""
    block_id: str
    content: str
    index: int


class UsageInfo(BaseModel):
    """Token usage information"""
    tokens: int
    cost: float


class SSEEvent(BaseModel):
    """SSE event structure"""
    event: str
    data: Any  # Can be dict or string (JSON string)


class TurnResultResponse(BaseModel):
    """Complete turn result for replay"""
    threadId: int
    threadResponseId: int
    status: TurnStatus
    events: List[SSEEvent]


class TurnStatusResponse(BaseModel):
    """Turn status response"""
    status: TurnStatus


class UploadSessionResponse(BaseModel):
    """Upload session response"""
    uploadSessionId: str
    files: List[str]


class CancellationResponse(BaseModel):
    """Cancellation response"""
    cancelled: bool
