from pydantic import BaseModel
from typing import Literal, Optional, Union

class Finding(BaseModel):
    action_type: str
    deadline_type: Literal["absolute", "relative", "unknown"]
    deadline_value: Optional[Union[str, int]]
    risk_level: Literal["low", "medium", "high"]
    requires_human_validation: bool
