"""
WebSocket Message Handler
Defines the message protocol and routes incoming client commands.
"""
import json
from fastapi import WebSocket, WebSocketDisconnect

from backend.websocket.manager import manager
from backend.utils.logger import logger


class WebSocketHandler:
    """
    Manages the lifecycle of a single WebSocket connection:
    accepts, reads messages in a loop, dispatches them, and cleans up.
    """

    async def handle_connection(self, ws: WebSocket) -> None:
        """Main coroutine — runs per-client until disconnect."""
        await manager.connect(ws)
        try:
            while True:
                raw = await ws.receive_text()
                await self._dispatch(ws, raw)
        except WebSocketDisconnect:
            pass
        except Exception as exc:
            logger.error(f"WebSocket error: {exc}")
        finally:
            await manager.disconnect(ws)

    async def _dispatch(self, ws: WebSocket, raw: str) -> None:
        """
        Route an incoming message to the correct handler based on 'type'.
        Unknown types are silently ignored.
        """
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            return

        msg_type = data.get("type")
        if msg_type == "ping":
            # Respond to client heartbeats
            await ws.send_json({"type": "pong"})
        elif msg_type == "tool":
            # Tool change forwarded to all clients for state sync
            await manager.broadcast(data)
        elif msg_type == "command":
            await manager.broadcast(data)
        # Future: gesture calibration, settings changes, etc.


handler = WebSocketHandler()
