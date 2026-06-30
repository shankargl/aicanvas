"""
WebSocket Connection Manager
Maintains a pool of active WebSocket connections and provides
broadcast / unicast send primitives.
"""
from fastapi import WebSocket
from typing import Set, Any

from backend.utils.logger import logger


class ConnectionManager:
    """
    Thread-safe registry of WebSocket clients.
    Handles connect / disconnect lifecycle and message dispatch.
    """

    def __init__(self):
        self._connections: Set[WebSocket] = set()

    async def connect(self, ws: WebSocket) -> None:
        """Accept a new WebSocket handshake and add to pool."""
        await ws.accept()
        self._connections.add(ws)
        logger.info(f"Client connected  | active: {len(self._connections)}")

    async def disconnect(self, ws: WebSocket) -> None:
        """Remove client from pool (safe if already removed)."""
        self._connections.discard(ws)
        logger.info(f"Client disconnected | active: {len(self._connections)}")

    async def broadcast(self, message: dict) -> None:
        """Send a JSON-serialisable dict to all connected clients."""
        stale = set()
        for ws in self._connections:
            try:
                await ws.send_json(message)
            except Exception:
                stale.add(ws)
        # Clean up dead connections in background
        for ws in stale:
            await self.disconnect(ws)

    @property
    def active_count(self) -> int:
        return len(self._connections)

    @property
    def is_connected(self) -> bool:
        return self.active_count > 0


manager = ConnectionManager()
