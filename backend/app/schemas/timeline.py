from pydantic import BaseModel
from datetime import date

class TimelineItem(BaseModel):
    id: int
    document_id: int
    action: str
    due_date: date
    risk: str
    validated: bool
    notified: bool
    class Config:
        orm_mode = True
