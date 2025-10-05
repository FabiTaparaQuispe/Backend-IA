from pydantic import BaseModel

class Edge(BaseModel):
    id: int
    source: int
    target: int
    label: str