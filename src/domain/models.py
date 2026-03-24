from typing import List
from pydantic import BaseModel, Field

class ContentSummary(BaseModel):
    id: str
    title: str
    description: str
    tags: List[str]

class ContentItem(ContentSummary):
    content: str
    raw_content: str
