import pydantic


class IncidentItem(pydantic.BaseModel):
    id: str
    stage: str
    error: str
    cause: str
    resolution: str
    category: str
    status: str
