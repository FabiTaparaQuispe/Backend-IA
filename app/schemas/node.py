from pydantic import BaseModel
from typing import Dict, Any

class Node(BaseModel):
    id: int
    type: str
    label: str
    data: Dict[str, Any]
    related: bool