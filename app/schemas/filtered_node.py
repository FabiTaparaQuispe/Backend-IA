from pydantic import BaseModel, Field

class FilteredNode(BaseModel):
    id: int = Field(description="Unique identifier of the node")

class FilteredNodeList(BaseModel):
    nodes: list[FilteredNode] = Field(description="List of filtered nodes")
    response: str = Field(description="AI response explaining the filtering")