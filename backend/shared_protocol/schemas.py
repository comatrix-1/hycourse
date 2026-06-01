from pydantic import BaseModel, Field
from typing import Optional, Dict, Any

class AgentRequest(BaseModel):
    """Standard request format for all worker agents."""
    task: str = Field(..., description="The specific instruction for the agent.")
    context: Optional[Dict[str, Any]] = Field(default={}, description="Additional context or previous results.")

class AgentResponse(BaseModel):
    """Standard response format from all worker agents."""
    result: str = Field(..., description="The textual output of the agent.")
    metadata: Optional[Dict[str, Any]] = Field(default={}, description="Any structured data to return.")