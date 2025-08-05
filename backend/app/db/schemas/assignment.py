# ---- app/db/schemas/assignment.py ----
from pydantic import BaseModel
from datetime import datetime

class AssignmentRead(BaseModel):
    """
    Response schema for an assignment submission.
    """
    id: int
    user_id: int
    module_id: int
    file_path: str
    submitted_at: datetime

    class Config:
        from_attributes = True
