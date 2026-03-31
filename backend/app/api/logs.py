"""
日志WebSocket路由
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from typing import List
import asyncio

from app.utils.jwt import decode_token
from app.api.search import search_logs

router = APIRouter(prefix="/logs", tags=["日志"])

# 存储活跃的WebSocket连接
active_connections: List[WebSocket] = []


class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    
    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
    
    async def send_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)
    
    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                pass


manager = ConnectionManager()


@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    token: str = Query(None),
    task_id: str = Query(None),
):
    """WebSocket日志推送"""
    # 验证Token
    if not token:
        await websocket.close(code=4001, reason="缺少认证Token")
        return
    
    payload = decode_token(token)
    if not payload:
        await websocket.close(code=4001, reason="Token无效或已过期")
        return
    
    await manager.connect(websocket)
    
    try:
        # 如果指定了task_id，持续推送该任务的日志
        if task_id:
            last_index = 0
            while True:
                logs = search_logs.get(task_id, [])
                if len(logs) > last_index:
                    for log in logs[last_index:]:
                        await manager.send_message(log, websocket)
                    last_index = len(logs)
                await asyncio.sleep(0.5)
        else:
            # 保持连接
            while True:
                data = await websocket.receive_text()
                await manager.send_message(f"收到: {data}", websocket)
    
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        manager.disconnect(websocket)
