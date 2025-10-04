from pydantic import BaseModel
from typing import List, Optional

class TryOnRequest(BaseModel):
    user_image_url: str
    cloth_image_url: str
    num_variations: int = 4

class TryOnResult(BaseModel):
    url: str
    index: int

class TryOnResponse(BaseModel):
    session_id: str
    results: List[TryOnResult]
    status: str
    message: Optional[str] = None
