import asyncio

from RelayX.database.crud import add_message
from RelayX.models.request_models import SendModel
from keygen.generate_keys import handshake_initiator, make_init_message
from utilities.network.tor_transport import relay_send, send_via_tor_transport
from RelayX.utils import queue
from utilities.encryptdecrypt.encrypt_message import encrypt_message
from RelayX.utils import config

async def ack_relay_send(message: str, user_onion: str, recipient_onion: str, msg_id: str) -> bool:
    event = asyncio.Event()
    async with queue.pending_ack_lock:
        queue.pending_ack[msg_id] = event
    try:
        for Attempt in range(5):
            session_key = config.session_key.get(recipient_onion)
            if session_key is None:
                return False
            cipher = encrypt_message(session_key, message)
            await relay_send(message=cipher, user_onion=user_onion, recipient_onion=recipient_onion,msg_uuid=msg_id, show_route=True)
            try:
                await asyncio.wait_for(event.wait(), timeout=15)
                return True
            except asyncio.TimeoutError:
                continue
        return False
    except Exception as e:
        return e
    finally:
        async with queue.pending_ack_lock:
            queue.pending_ack.pop(msg_id, None)

async def _helper_send(model: SendModel):
    global user_onion
    msg_id = str(uuid.uuid4())
    recipient_onion = model.recipient_onion
    if recipient_onion not in config.session_key:
        await handshake_initiator(user_onion, recipient_onion, send_via_tor_transport, make_init_message)
    try:
        if config.session_key[recipient_onion] is None:
            return
    except KeyError:
        pass
    plaintext = model.msg
    await ack_relay_send(plaintext, user_onion, recipient_onion, msg_id)
    await add_message(config.user_onion, recipient_onion, plaintext, msg_id)
    config.message_count += 1
    if config.message_count >= ROTATE_AFTER_MESSAGES:
        await handshake_initiator(config.user_onion, recipient_onion, send_via_tor_transport, make_init_message)
        config.message_count = 0
