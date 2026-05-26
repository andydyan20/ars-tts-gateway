from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import uuid4

from fastapi import WebSocket


@dataclass
class StreamSession:
    session_id: str
    websocket: WebSocket
    started_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    provider: str | None = None


class ConnectionManager:
    def __init__(self) -> None:
        self._sessions: dict[str, StreamSession] = {}

    async def accept(self, websocket: WebSocket) -> StreamSession:
        await websocket.accept()
        session = StreamSession(session_id=str(uuid4()), websocket=websocket)
        self._sessions[session.session_id] = session
        return session

    def remove(self, session_id: str) -> None:
        self._sessions.pop(session_id, None)

    @property
    def active_count(self) -> int:
        return len(self._sessions)


connection_manager = ConnectionManager()
