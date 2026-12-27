from app.schema.cicd_schema import AgentAnalyzeRequest, AnalyzeErrorRequest, IncidentItem
from app.service import cicd_service


def ingest_logs(incidents: list[IncidentItem]):
    result = cicd_service.ingest_logs(incidents)
    return {
        "message": "CI/CD incidents ingested successfully",
        "data": result,
    }


def get_all_logs():
    logs = cicd_service.get_all_logs()
    return {
        "count": len(logs),
        "data": logs,
    }


def analyze_error(req: AnalyzeErrorRequest):
    result = cicd_service.analyze_error(req)
    return {
        "message": "CI/CD error analyzed successfully",
        "data": result,
    }


def analyze_with_agent(req: AgentAnalyzeRequest):
    result = cicd_service.analyze_with_agent(req)
    return {
        "message": "Autonomous agent analysis completed",
        "data": result,
    }
