from uuid import UUID
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
router=APIRouter()
@router.websocket("/ws/projects/{project_id}/activity")
async def activity(ws:WebSocket,project_id:UUID):
    await ws.accept()
    try:
        await ws.send_json({"event":"connected","project_id":str(project_id),"message":"Connected. Live Redis event broadcasting is a follow-up task."})
        while True: await ws.receive_text()
    except WebSocketDisconnect: pass
