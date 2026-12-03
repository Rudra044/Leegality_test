from pydantic import BaseModel, Field

class NodeCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)

class EdgeCreate(BaseModel):
    source: str = Field(min_length=1, max_length=100)
    destination: str = Field(min_length=1, max_length=100)
    latency: float = Field(gt=0)

class ShortestRouteRequest(BaseModel):
    source: str = Field(min_length=1, max_length=100)
    destination: str = Field(min_length=1, max_length=100)