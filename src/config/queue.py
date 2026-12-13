import asyncio


incoming_queue: asyncio.Queue[str] = asyncio.Queue()
state_queue = asyncio.Queue() # Deprecated. Remove this queue and its use cases.

pending_ack : dict[str, asyncio.Event] = {}

pending_ack_lock = asyncio.Lock()
rotation_lock = asyncio.Lock()
pending_lock = asyncio.Lock()
