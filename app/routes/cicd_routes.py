import fastapi

from app.controller import cicd_controller
from app.schema.cicd_schema import IncidentItem

router = fastapi.APIRouter()


@router.post("/logs")
def ingest_logs(incidents: list[IncidentItem]):
    return cicd_controller.ingest_logs(incidents)


@router.get("/logs")
def get_all_logs():
    return cicd_controller.get_all_logs()
