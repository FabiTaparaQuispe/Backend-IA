from pydantic import BaseModel
from typing import List
from schemas.node import Node
from schemas.edge import Edge
from schemas.metadata import Metadata

class GraphQueryResponse(BaseModel):
    nodes: List[Node]
    edges: List[Edge]
    metadata: Metadata
    ai_response: str = ""