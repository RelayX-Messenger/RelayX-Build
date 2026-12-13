from pydantic import BaseModel

class BaseResponseModel(BaseModel):
    """Base Response model for """
    status: bool
    message: str


class BlockStateResponse(BaseModel):