import fastapi

from app.controller import cicd_controller
from app.schema.cicd_schema import AgentAnalyzeRequest, AnalyzeErrorRequest, IncidentItem

router = fastapi.APIRouter()


@router.post("/logs")
def ingest_logs(incidents: list[IncidentItem]):
    return cicd_controller.ingest_logs(incidents)


@router.get("/logs")
def get_all_logs():
    return cicd_controller.get_all_logs()


@router.post("/analyze")
def analyze_error(req: AnalyzeErrorRequest):
    return cicd_controller.analyze_error(req)


@router.post("/analyze/raw")
def analyze_raw_error(
    error_log: str = fastapi.Body(..., media_type="text/plain"),
    top_k: int = 3,
):
    return cicd_controller.analyze_error(
        AnalyzeErrorRequest(error_log=error_log, top_k=top_k)
    )


@router.post("/agent/analyze")
def analyze_with_agent(req: AgentAnalyzeRequest):
    return cicd_controller.analyze_with_agent(req)
