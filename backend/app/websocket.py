"""Push new alerts to every connected dashboard."""
from urllib.parse import urlparse

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

router = APIRouter()
clients: set[WebSocket] = set()


async def broadcast(alerts):
    for client in list(clients):
        try:
            for alert in alerts:
                await client.send_json(alert)
        except Exception:  # a closed tab must not stop the others
            clients.discard(client)


@router.websocket("/ws/alerts")
async def alerts_socket(socket: WebSocket):
    # Browsers let any website open a WebSocket to localhost, so only accept
    # pages served from this machine. Scripts send no Origin header.
    origin = socket.headers.get("origin")
    if origin and urlparse(origin).hostname not in ("localhost", "127.0.0.1"):
        await socket.close(code=1008)
        return
    await socket.accept()
    clients.add(socket)
    try:
        while True:
            await socket.receive_text()  # waits until the client leaves
    except WebSocketDisconnect:
        pass
    finally:
        clients.discard(socket)
