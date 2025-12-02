from typing import List, Dict, Optional
from pydantic import BaseModel

class AgentResponse(BaseModel):
    """Schema for the Splunk agent's response."""
    
    query: str  # The Splunk query generated or executed
    summary: str  # High-level summary of what was done
    results: Optional[List[Dict]] = None  # Parsed results from Splunk (if executed)
    reasoning: str  # Agent's reasoning steps (Thoughts from ReAct)
