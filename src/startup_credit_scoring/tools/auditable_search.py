"""Auditable search tool that logs every query, result, and timestamp for enterprise compliance."""

import json
import time
from typing import Type, List
from datetime import datetime
from crewai.tools import BaseTool
from crewai_tools import SerperDevTool
from pydantic import BaseModel, Field


class SearchLogEntry(BaseModel):
    """A single search log entry."""
    timestamp: str
    agent_name: str
    query: str
    result_snippet: str
    result_count: int


class SearchAuditLog:
    """Thread-safe global audit log for search queries and results."""

    _entries: List[SearchLogEntry] = []

    @classmethod
    def add(cls, agent_name: str, query: str, result: str):
        snippet = result[:1500] if result else "(no results)"
        result_count = result.count("title:") if "title:" in result else 1
        cls._entries.append(SearchLogEntry(
            timestamp=datetime.now().strftime("%H:%M:%S.%f")[:-3],
            agent_name=agent_name,
            query=query,
            result_snippet=snippet,
            result_count=result_count,
        ))

    @classmethod
    def get_all(cls) -> List[SearchLogEntry]:
        return list(cls._entries)

    @classmethod
    def clear(cls):
        cls._entries.clear()

    @classmethod
    def to_json(cls) -> str:
        return json.dumps([e.model_dump() for e in cls._entries], indent=2)


class AuditableSerperDevTool(SerperDevTool):
    """Wraps SerperDevTool to capture every search query and result for audit purposes."""

    agent_name: str = "Unknown"

    def __init__(self, api_key: str = None, agent_name: str = "Unknown", **kwargs):
        super().__init__(api_key=api_key, **kwargs)
        self.agent_name = agent_name

    def _run(self, search_query: str) -> str:
        start = time.time()
        try:
            result = super()._run(search_query)
        except Exception as e:
            result = f"Search failed: {str(e)}"
        SearchAuditLog.add(self.agent_name, search_query, result)
        return result
