"""Stream agent service - REAL WrenAI integration"""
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
    """REAL database integration"""

    def __init__(self, service_container):
        self.service_container = service_container
        self.ask_service = service_container.ask_service
        self._turn_results: Dict[int, TurnResultResponse] = {}
        self._turn_status: Dict[int, TurnStatus] = {}
        self._cancellation_flags: Dict[int, bool] = {}

    async def stream_agent_ask(
        self,
        data: AgentAskInput,
        thread_id: int,
        response_id: int,
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """Stream REAL data"""
        events: List[Dict[str, Any]] = []
        self._turn_status[response_id] = TurnStatus.RUNNING

        try:
            logger.info(f"🚀 REAL INTEGRATION: {data.question}")

            yield self._event("init", {"threadId": thread_id, "threadResponseId": response_id}, events)
            yield self._event("plan", {
                "block_id": "plan_0",
                "title": "🔥 REAL Database Query",
                "description": "Capco Bank PostgreSQL",
                "todos": [
                    {"id": "1", "text": "Call WrenAI", "status": "in_progress"},
                    {"id": "2", "text": "Generate SQL", "status": "pending"},
                    {"id": "3", "text": "Execute query", "status": "pending"},
                    {"id": "4", "text": "Format results", "status": "pending"},
                ]
            }, events)
            yield self._event("thinking", {
                "block_id": "thinking_0",
                "content": f"🔍 Querying REAL Capco Bank database: {data.question}",
                "index": 0
            }, events)

            # Call real ask service
            from src.web.v1.services.ask import AskRequest
            from src.web.v1.services import Configuration

            ask_req = AskRequest(
                query=data.question,
                project_id=None,
                mdl_hash=None,
                history=None,
                configurations=Configuration()
            )
            query_id = f"stream_{response_id}_{int(datetime.now().timestamp() * 1000)}"
            ask_req.query_id = query_id

            logger.info(f"📞 Calling ask_service with ID: {query_id}")
            await self.ask_service.ask(ask_req)

            yield self._plan_update("plan_0", "1", "completed", events)
            yield self._plan_update("plan_0", "2", "in_progress", events)

            # Poll for results
            logger.info("⏳ Polling...")
            result = None
            for i in range(60):
                await asyncio.sleep(1)
                result = self.ask_service._ask_results.get(query_id)
                if result and result.status in ["finished", "failed", "stopped"]:
                    logger.info(f"✅ Status: {result.status}")
                    break

            if not result or result.status != "finished":
                error = getattr(result, 'error', 'Timeout') if result else 'Timeout'
                logger.error(f"❌ Failed: {error}")
                yield self._event("error", {"message": f"Failed: {error}"}, events)
                return

            # Debug result structure
            logger.info(f"🔍 Type: {type(result).__name__}")
            logger.info(f"🔍 Has sql attr: {hasattr(result, 'sql')}")
            logger.info(f"🔍 Has data attr: {hasattr(result, 'data')}")
            if hasattr(result, '__dict__'):
                logger.info(f"🔍 Keys: {list(result.__dict__.keys())}")

            # Extract SQL - check multiple locations
            sql = None
            query_data = []

            # Check if response exists and what type it is
            if hasattr(result, 'response'):
                response_obj = result.response
                logger.info(f"🔍 Response type: {type(response_obj).__name__}")
                logger.info(f"🔍 Response value: {response_obj}")

                # If response is a list
                if isinstance(response_obj, list):
                    if len(response_obj) > 0:
                        first_result = response_obj[0]
                        logger.info(f"🔍 First result type: {type(first_result).__name__}")

                        # Extract SQL
                        if hasattr(first_result, 'sql'):
                            sql = first_result.sql
                            logger.info(f"✅ Got SQL from list[0].sql ({len(sql) if sql else 0} chars)")
                        elif hasattr(first_result, 'query'):
                            sql = first_result.query

                        # Extract data
                        if hasattr(first_result, 'data'):
                            query_data = first_result.data or []
                    else:
                        logger.warning("⚠️ Response list is empty")

                # If response is a string (might be the SQL itself)
                elif isinstance(response_obj, str):
                    sql = response_obj
                    logger.info(f"✅ Response is SQL string ({len(sql)} chars)")

            # Fallback: check result.error for helpful message
            if not sql:
                error_msg = getattr(result, 'error', None)
                if error_msg:
                    logger.error(f"❌ No SQL, but found error: {error_msg}")
                    yield self._event("error", {"message": f"Query generation failed: {error_msg}"}, events)
                else:
                    logger.error("❌ No SQL found anywhere in result")
                    yield self._event("error", {"message": "No SQL was generated. The question might not be answerable with the available data."}, events)
                return

            logger.info(f"📝 SQL preview: {sql[:200]}...")

            # Execute SQL through WrenAI's executor
            logger.info("🔧 Executing SQL through WrenAI executor...")
            try:
                # Get SQL executor from chart service
                sql_executor = self.service_container.chart_service._pipelines["sql_executor"]

                # Execute the SQL
                exec_result = await sql_executor.run(sql=sql, project_id=None, limit=500)

                # Extract data from execution result
                if "execute_sql" in exec_result:
                    exec_data = exec_result["execute_sql"]
                    if "results" in exec_data:
                        query_data = exec_data["results"] or []
                        logger.info(f"✅ Executed! Got {len(query_data)} rows")
                    else:
                        logger.warning(f"⚠️ No 'results' in execute_sql: {exec_data.keys()}")
                else:
                    logger.warning(f"⚠️ Unexpected result structure: {exec_result.keys()}")

            except Exception as exec_error:
                logger.error(f"❌ Execution failed: {exec_error}", exc_info=True)
                yield self._event("error", {"message": f"SQL execution failed: {str(exec_error)}"}, events)
                return

            # Check if we got data
            if not query_data or len(query_data) == 0:
                logger.warning("⚠️ Query executed but returned 0 rows")

            logger.info(f"📊 Query data type: {type(query_data)}")
            logger.info(f"📊 Query data: {query_data}")

            yield self._event("thinking_done", {"block_id": "thinking_0"}, events)
            yield self._plan_update("plan_0", "2", "completed", events)
            yield self._plan_update("plan_0", "3", "in_progress", events)

            # Show SQL
            yield self._event("tool_call", {
                "id": "tool_call_1",
                "name": "query_database",
                "arguments": {
                    "sql": sql,
                    "description": "🔥 From REAL schema"
                }
            }, events)

            # Show results - handle different data structures
            columns = []
            preview_data = []

            if isinstance(query_data, list) and len(query_data) > 0:
                # Data is a list of dicts
                if isinstance(query_data[0], dict):
                    columns = list(query_data[0].keys())
                    preview_data = query_data[:10]
                else:
                    logger.warning(f"⚠️ Query data items are not dicts: {type(query_data[0])}")
            elif isinstance(query_data, dict):
                # Data might be a dict with structure like {"data": [...], "columns": [...]}
                if "data" in query_data:
                    preview_data = query_data["data"][:10] if isinstance(query_data["data"], list) else []
                if "columns" in query_data:
                    # Columns might be list of dicts with "name" key, or list of strings
                    raw_columns = query_data["columns"]
                    if raw_columns and isinstance(raw_columns[0], dict):
                        columns = [col["name"] if isinstance(col, dict) else str(col) for col in raw_columns]
                    else:
                        columns = raw_columns
                else:
                    logger.warning(f"⚠️ Query data is dict but unexpected structure: {query_data.keys()}")

            yield self._event("tool_result", {
                "id": "tool_call_1",
                "result": {
                    "rows": len(query_data) if isinstance(query_data, list) else len(preview_data),
                    "columns": columns,
                    "preview": preview_data
                }
            }, events)

            yield self._plan_update("plan_0", "3", "completed", events)
            yield self._plan_update("plan_0", "4", "in_progress", events)

            # Answer
            row_count = len(query_data) if isinstance(query_data, list) else len(preview_data)
            if row_count > 0:
                # Get sample data for display
                sample = preview_data[:3] if preview_data else []

                answer = f"""✅ **REAL Capco Bank Data!**

Found **{row_count} records** from PostgreSQL.

**Columns:** {', '.join(columns) if columns else 'N/A'}

**Sample:**
```json
{json.dumps(sample, indent=2, default=str)}
```

**SQL:**
```sql
{sql[:500]}...
```

🎉 This is REAL data from your database!"""
            else:
                answer = f"""✅ **Query Executed Successfully**

The query completed but returned **0 rows**. This could mean:
- The filters are very specific
- The data doesn't exist for the criteria
- The time period or conditions don't match any records

**SQL Executed:**
```sql
{sql[:500]}...
```

Try adjusting your question or asking about different data."""

            for i, chunk in enumerate(self._chunk(answer, 15)):
                yield self._event("answer", {"block_id": "answer_0", "content": chunk, "index": i}, events)
                await asyncio.sleep(0.08)

            yield self._plan_update("plan_0", "4", "completed", events)
            yield self._event("done", {"usage": {"tokens": 2000, "cost": 0.02}}, events)

            self._turn_results[response_id] = TurnResultResponse(
                threadId=thread_id,
                threadResponseId=response_id,
                status=TurnStatus.FINISHED,
                events=[SSEEvent(event=e["event"], data=e["data"]) for e in events],
            )
            self._turn_status[response_id] = TurnStatus.FINISHED
            logger.info("🎉 COMPLETE!")

        except Exception as e:
            logger.error(f"💥 Error: {e}", exc_info=True)
            yield self._event("error", {"message": str(e)}, events)
            self._turn_status[response_id] = TurnStatus.FAILED

    def _event(self, event_type: str, payload: dict, events: list) -> dict:
        event = {"event": event_type, "data": json.dumps(payload)}
        events.append(event)
        return event

    def _plan_update(self, plan_id: str, todo_id: str, status: str, events: list) -> dict:
        return self._event("plan_update", {"block_id": plan_id, "todo_id": todo_id, "status": status}, events)

    def _chunk(self, text: str, size: int) -> List[str]:
        words = text.split()
        chunks, current = [], []
        for word in words:
            current.append(word)
            if len(current) >= size:
                chunks.append(" ".join(current) + " ")
                current = []
        if current:
            chunks.append(" ".join(current))
        return chunks

    async def get_turn_result(self, response_id: int) -> TurnResultResponse:
        if response_id not in self._turn_results:
            raise ValueError(f"Turn not found: {response_id}")
        return self._turn_results[response_id]

    async def get_turn_status(self, response_id: int) -> TurnStatus:
        return self._turn_status.get(response_id, TurnStatus.NOT_STARTED)

    async def cancel_turn(self, response_id: int) -> bool:
        if response_id in self._turn_status:
            self._cancellation_flags[response_id] = True
            return True
        return False
