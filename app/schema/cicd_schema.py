import pydantic


class IncidentItem(pydantic.BaseModel):
    id: str
    stage: str
    error: str
    cause: str
    resolution: str
    category: str
    status: str


class AnalyzeErrorRequest(pydantic.BaseModel):
    error_log: str
    top_k: int = 3


class AgentAnalyzeRequest(pydantic.BaseModel):
    error_log: str
    owner: str | None = None
    repo: str | None = None
