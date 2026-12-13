from dataclasses import dataclass

class BaseEvent:
    pass


class BaseError(Exception):
    pass

@dataclass(slots=True, kw_only=True)
class ErrorEvent(BaseEvent):
    error: BaseError