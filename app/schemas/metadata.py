from pydantic import BaseModel
from typing import List

class Metadata(BaseModel):
    totalNodes: int
    totalEdges: int
    categoriesQueried: List[str]