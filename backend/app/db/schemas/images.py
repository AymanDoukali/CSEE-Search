from pydantic import BaseModel
from typing import List

class ImageList(BaseModel):
    images: List[str]
