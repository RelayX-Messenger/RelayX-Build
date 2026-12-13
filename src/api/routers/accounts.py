from fastapi import APIRouter
from plyer import notification

from RelayX.models.request_models import DeleteAccont
from RelayX.core.delete_account import perform_account_deletion
from RelayX.database.crud import set_block_status
from RelayX.models.request_models import BlockStatus
from RelayX.core.onion_loader import load_blocked

router = APIRouter()


@router.post("/set_block_state", response_model = )
async def set_block(request : BlockStatus):
    try:
        onion, block_status = request.onion, request.block_status
        await set_block_status(onion, block_status)
        await load_blocked()
        return {"status" : "Success", "msg": f"User has been {'Blocked' if block_status else 'Unblocked'}"}
    except Exception as e:
        return {"status" : "failed", "msg" : f"[ERROR]\n{e}"}


@router.delete("/delete_account")
async def delete_account(req : DeleteAccont):
    if not req.confirm:
        return {"status": "Auth not completed"}
    await perform_account_deletion()
    notification.notify(title="RelayX Core : Account Deletion successful.", message="Your RelayX Account has been deleted. Restart the app to setup a new Account.", timeout=4)
    return

