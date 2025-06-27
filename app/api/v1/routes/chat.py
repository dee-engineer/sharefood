from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from app.core.deps import get_current_user, get_db
from typing import Dict, List
from sqlalchemy.orm import Session
from app.services.user_service import UserService

router = APIRouter()

active_connections: Dict[int, List[WebSocket]] = {}

@router.websocket("/ws/chat/{room_id}")
async def websocket_chat(websocket: WebSocket, room_id: int, db: Session = Depends(get_db)):
    await websocket.accept()
    if room_id not in active_connections:
        active_connections[room_id] = []
    active_connections[room_id].append(websocket)
    try:
        while True:
            data = await websocket.receive_json()
            sender_id = data["sender_id"]
            content = data["content"]
            # Save message to DB
            UserService.send_message(db, room_id, sender_id, content)
            # Broadcast to all in room
            for conn in active_connections[room_id]:
                await conn.send_json({"sender_id": sender_id, "content": content})
    except WebSocketDisconnect:
        active_connections[room_id].remove(websocket)
        if not active_connections[room_id]:
            del active_connections[room_id] 