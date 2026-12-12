"""Stream agent service for v2 API"""
import asyncio
import json
import logging
from typing import AsyncGenerator, Dict, Any, List
from datetime import datetime

from src.web.v2.models.stream import (
    AgentAskInput,
    TurnStatus,
    SSEEvent,
    TurnResultResponse,
)

logger = logging.getLogger("wren-ai-service")


class StreamAgentService:
    """Service for handling streaming agent interactions"""

    def __init__(self):
        # In-memory storage for turn results (should use database in production)
        self._turn_results: Dict[int, TurnResultResponse] = {}
        self._turn_status: Dict[int, TurnStatus] = {}
        self._cancellation_flags: Dict[int, bool] = {}

    async def stream_agent_ask(
        self,
        data: AgentAskInput,
        thread_id: int,
        response_id: int,
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Stream agent response with thinking, tool calls, and answer.

        This is a placeholder implementation that demonstrates the SSE structure.
        You'll need to integrate with your actual LLM and tool execution pipeline.
        """

        # Store events for replay (as plain dicts, not SSEEvent objects)
        events: List[Dict[str, Any]] = []
        self._turn_status[response_id] = TurnStatus.RUNNING
        self._cancellation_flags[response_id] = False

        try:
            # Init event
            init_event = {
                "event": "init",
                "data": json.dumps({
                    "threadId": thread_id,
                    "threadResponseId": response_id,
                })
            }
            events.append(init_event)
            yield init_event

            # Check cancellation
            if self._cancellation_flags.get(response_id, False):
                self._turn_status[response_id] = TurnStatus.INTERRUPTED
                return

            # Emit a plan first
            plan_event = {
                "event": "plan",
                "data": json.dumps({
                    "block_id": "plan_0",
                    "title": "Analysis Plan",
                    "description": "Breaking down the task into steps",
                    "todos": [
                        {"id": "1", "text": "Analyze the question", "status": "completed"},
                        {"id": "2", "text": "Query the database", "status": "in_progress"},
                        {"id": "3", "text": "Analyze results", "status": "pending"},
                        {"id": "4", "text": "Generate visualization", "status": "pending"},
                        {"id": "5", "text": "Provide answer", "status": "pending"},
                    ]
                })
            }
            events.append(plan_event)
            yield plan_event

            await asyncio.sleep(0.3)

            # Thinking stream
            thinking_text = "Let me analyze this question and determine what data I need to query..."
            for i, chunk in enumerate(self._chunk_text(thinking_text, 10)):
                thinking_event = {
                    "event": "thinking",
                    "data": json.dumps({
                        "block_id": "thinking_0",
                        "content": chunk,
                        "index": i,
                    })
                }
                events.append(thinking_event)
                yield thinking_event
                await asyncio.sleep(0.1)  # Simulate streaming

                if self._cancellation_flags.get(response_id, False):
                    self._turn_status[response_id] = TurnStatus.INTERRUPTED
                    return

            # Thinking done
            thinking_done_event = {
                "event": "thinking_done",
                "data": json.dumps({"block_id": "thinking_0"})
            }
            events.append(thinking_done_event)
            yield thinking_done_event

            # Update plan: query in progress -> completed
            plan_update_event = {
                "event": "plan_update",
                "data": json.dumps({
                    "block_id": "plan_0",
                    "todo_id": "2",
                    "status": "completed"
                })
            }
            events.append(plan_update_event)
            yield plan_update_event

            # Update plan: analyze results -> in_progress
            plan_update_event2 = {
                "event": "plan_update",
                "data": json.dumps({
                    "block_id": "plan_0",
                    "todo_id": "3",
                    "status": "in_progress"
                })
            }
            events.append(plan_update_event2)
            yield plan_update_event2

            # Tool call example
            tool_call_event = {
                "event": "tool_call",
                "data": json.dumps({
                    "id": "tool_call_1",
                    "name": "query_database",
                    "arguments": {
                        "sql": "SELECT * FROM users LIMIT 10",
                        "description": "Fetch user data"
                    }
                })
            }
            events.append(tool_call_event)
            yield tool_call_event

            await asyncio.sleep(0.5)  # Simulate tool execution

            # Tool result
            tool_result_event = {
                "event": "tool_result",
                "data": json.dumps({
                    "id": "tool_call_1",
                    "result": {
                        "rows": 10,
                        "columns": ["id", "name", "email"],
                        "preview": [
                            {"id": 1, "name": "Alice", "email": "alice@example.com"},
                            {"id": 2, "name": "Bob", "email": "bob@example.com"}
                        ]
                    }
                })
            }
            events.append(tool_result_event)
            yield tool_result_event

            if self._cancellation_flags.get(response_id, False):
                self._turn_status[response_id] = TurnStatus.INTERRUPTED
                return

            # Update plan: analyze completed, visualization in progress
            plan_update_event3 = {
                "event": "plan_update",
                "data": json.dumps({
                    "block_id": "plan_0",
                    "todo_id": "3",
                    "status": "completed"
                })
            }
            events.append(plan_update_event3)
            yield plan_update_event3

            plan_update_event4 = {
                "event": "plan_update",
                "data": json.dumps({
                    "block_id": "plan_0",
                    "todo_id": "4",
                    "status": "in_progress"
                })
            }
            events.append(plan_update_event4)
            yield plan_update_event4

            # Answer stream with more detailed explanation
            answer_text = """Based on the query results, I found **10 users** in the database.

**Key Findings:**
- Total users: 10
- Data includes: User IDs, Names, and Email addresses

**Sample Data:**
The first two records show:
1. **Alice** (ID: 1) - alice@example.com
2. **Bob** (ID: 2) - bob@example.com

**Data Quality:**
- All records have complete information
- Email addresses follow standard format
- User IDs are sequential

Would you like me to analyze specific aspects of this data or create a visualization?"""

            for i, chunk in enumerate(self._chunk_text(answer_text, 15)):
                answer_event = {
                    "event": "answer",
                    "data": json.dumps({
                        "block_id": "answer_0",
                        "content": chunk,
                        "index": i,
                    })
                }
                events.append(answer_event)
                yield answer_event
                await asyncio.sleep(0.08)

                if self._cancellation_flags.get(response_id, False):
                    self._turn_status[response_id] = TurnStatus.INTERRUPTED
                    return

            # Update plan: answer in progress
            plan_update_event5 = {
                "event": "plan_update",
                "data": json.dumps({
                    "block_id": "plan_0",
                    "todo_id": "4",
                    "status": "completed"
                })
            }
            events.append(plan_update_event5)
            yield plan_update_event5

            plan_update_event6 = {
                "event": "plan_update",
                "data": json.dumps({
                    "block_id": "plan_0",
                    "todo_id": "5",
                    "status": "in_progress"
                })
            }
            events.append(plan_update_event6)
            yield plan_update_event6

            # Generate a chart after the answer
            chart_event = {
                "event": "chart",
                "data": json.dumps({
                    "block_id": "chart_0",
                    "title": "User Distribution",
                    "chartSpec": {
                        "title": {
                            "text": "Users in Database",
                            "left": "center"
                        },
                        "tooltip": {
                            "trigger": "item"
                        },
                        "xAxis": {
                            "type": "category",
                            "data": ["Alice", "Bob", "Charlie", "Diana", "Eve"]
                        },
                        "yAxis": {
                            "type": "value"
                        },
                        "series": [{
                            "name": "User ID",
                            "type": "bar",
                            "data": [1, 2, 3, 4, 5],
                            "itemStyle": {
                                "color": "#1890ff"
                            }
                        }]
                    }
                })
            }
            events.append(chart_event)
            yield chart_event

            # Optional: Ask a question (human-in-the-loop)
            # Uncomment to test human-in-the-loop
            # question_event = {
            #     "event": "question",
            #     "data": json.dumps({
            #         "block_id": "question_0",
            #         "questionId": "q1",
            #         "question": "Would you like me to analyze a specific user or show more details?",
            #         "options": ["Analyze Alice", "Show all users", "Data quality check"]
            #     })
            # }
            # events.append(question_event)
            # yield question_event

            # Mark plan as fully completed
            plan_update_event7 = {
                "event": "plan_update",
                "data": json.dumps({
                    "block_id": "plan_0",
                    "todo_id": "5",
                    "status": "completed"
                })
            }
            events.append(plan_update_event7)
            yield plan_update_event7

            # Done
            done_event = {
                "event": "done",
                "data": json.dumps({
                    "usage": {
                        "tokens": 1500,
                        "cost": 0.015
                    }
                })
            }
            events.append(done_event)
            yield done_event

            # Store result for replay (convert plain dicts to SSEEvent objects)
            self._turn_results[response_id] = TurnResultResponse(
                threadId=thread_id,
                threadResponseId=response_id,
                status=TurnStatus.FINISHED,
                events=[SSEEvent(event=e["event"], data=e["data"]) for e in events],
            )
            self._turn_status[response_id] = TurnStatus.FINISHED

        except Exception as e:
            logger.error(f"Error in stream_agent_ask: {e}")
            error_event = {
                "event": "error",
                "data": json.dumps({
                    "message": str(e)
                })
            }
            yield error_event
            self._turn_status[response_id] = TurnStatus.FAILED
            raise

    def _chunk_text(self, text: str, chunk_size: int) -> List[str]:
        """Split text into chunks for streaming"""
        words = text.split()
        chunks = []
        current_chunk = []

        for word in words:
            current_chunk.append(word)
            if len(current_chunk) >= chunk_size:
                chunks.append(" ".join(current_chunk) + " ")
                current_chunk = []

        if current_chunk:
            chunks.append(" ".join(current_chunk))

        return chunks

    async def get_turn_result(self, response_id: int) -> TurnResultResponse:
        """Get complete turn result for replay"""
        if response_id not in self._turn_results:
            raise ValueError(f"Turn result not found for response_id: {response_id}")

        return self._turn_results[response_id]

    async def get_turn_status(self, response_id: int) -> TurnStatus:
        """Get turn status"""
        return self._turn_status.get(response_id, TurnStatus.NOT_STARTED)

    async def cancel_turn(self, response_id: int) -> bool:
        """Cancel a running turn"""
        if response_id in self._turn_status:
            self._cancellation_flags[response_id] = True
            return True
        return False
