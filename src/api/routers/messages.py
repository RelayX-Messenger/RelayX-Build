from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
import asyncio

from RelayX.models.request_models import SendModel
from RelayX.core.send_msg import _helper_send

router = APIRouter()


@router.post("/send")
async def send_message(model : SendModel):
    asyncio.create_task(_helper_send(model))
    return {"ok" : True}

from RelayX.database.crud import delete_message
from RelayX.models.request_models import DeleteChat


@router.delete("/delete_message")
async def delete_one_message(request: DeleteChat):
    deleted = await delete_message(request.msg_id)
    if deleted:
        return {"status" : "success", "msg" : "Deleted successfully"}
    else:
        raise HTTPException(status_code=404, detail="Message not found")

from RelayX.utils.queue import incoming_queue
from RelayX.database.crud import get_username, fetch_by_id


@router.websocket("/recieve/{recipient_onion}")
async def recieve_message(websocket : WebSocket, recipient_onion : str):
    await websocket.accept()
    try:
        if not await get_username(recipient_onion):
            await websocket.send_json({"error" : "Recipient not found"})
            return
        
        while True:
            msg_id = await incoming_queue.get()
            msg = fetch_by_id(msg_id)
            if not msg:
                continue
            await websocket.send_json({"message" : msg})
    except WebSocketDisconnect:
        print("[WEBSOCKET DISCONNECT]\nClient disconnected from /state")