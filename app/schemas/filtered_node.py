from pydantic import BaseModel, Field

class FilteredNode(BaseModel):
    id: int = Field(description="Unique identifier of the node")

class FilteredNodeList(BaseModel):
    nodes: list[FilteredNode] = Field(description="Unique identifier of the relevant node (e.g., article, author, or journal)")
    response: str = Field(description="AI response after filtering the content based on the query/input. It must be concise and relevant to the query. It should not include any information about the filtering process or mention the table of contents, ids, or technical details.")