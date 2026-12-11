from datetime import datetime, timezone
from pydantic import BaseModel, Field, ConfigDict
from typing import List

class PostInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    author: str = Field(min_length=1, max_length=100)
    content: str = Field(min_length=1, max_length=10000)
    source_platform: str = Field(default="Other", max_length=30)
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class BulkPostInput(BaseModel):
    posts: List[PostInput] = Field(min_length=1, max_length=1000)
