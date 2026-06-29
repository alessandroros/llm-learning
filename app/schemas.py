from pydantic import BaseModel, Field
from typing import List, Optional

class Source(BaseModel):
    id: str
    title: str
    snippet: str

class RagAnswer(BaseModel):
    answer: str = Field(..., description="Grounded answer to the user question")
    confidence: float = Field(..., ge=0.0, le=1.0)
    citations: List[str] = Field(default_factory=list, description="List of source IDs used")
    follow_up_question: Optional[str] = None