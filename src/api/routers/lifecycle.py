from fastapi import APIRouter
from plyer import notification

from RelayX.core.delete_account import shutdown_backend
from RelayX.core.tor_bootstrap import stop_tor
from RelayX.utils.config import user_onion
from RelayX.core.send_undelivered import undelivered_send

router = APIRouter()


@router.post("/init")
async def init_state():
    """Initializes User state and sends undelivered messages."""
    if not user_onion:
        notification.notify(title="RelayX Core: [Severe]", message=f"Unable to load your Networking Identity. Please restart the Network service", timeout=4)
        return {"Error" : "Networking Identity not found"}
    asyncio.create_task(undelivered_send())
    return {"Status" : "Initialized", "user_onion" : user_onion}


@router.post("/shutdown")
async def shutdown() -> None:
    """Shuts the Local ASGI server down."""
    try:
        stop_tor()
        await shutdown_backend()
    except Exception as e:
        return {"status": "Fail", "msg":e}