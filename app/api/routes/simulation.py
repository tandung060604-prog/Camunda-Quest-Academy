"""Safe local learning-simulation APIs."""

from fastapi import APIRouter

from app.domains.simulation.schemas import (
    BpmnTrainerRead,
    BpmnWorkshopRequest,
    BpmnWorkshopResult,
    DmnEvaluationRequest,
    DmnEvaluationResult,
    ExpressionRequest,
    ExpressionResult,
    IncidentSimulationRequest,
    IncidentSimulationResult,
    WorkflowSimulationRequest,
    WorkflowSimulationResult,
)
from app.domains.simulation.service import SimulationService

router = APIRouter(prefix="/api/simulation", tags=["simulation"])


@router.get("/bpmn/elements", response_model=BpmnTrainerRead)
def bpmn_elements() -> BpmnTrainerRead:
    return SimulationService().bpmn_elements()


@router.post("/bpmn/workshop/validate", response_model=BpmnWorkshopResult)
def validate_bpmn_workshop(payload: BpmnWorkshopRequest) -> BpmnWorkshopResult:
    return SimulationService().bpmn_workshop(payload)


@router.post("/expressions/juel", response_model=ExpressionResult)
def evaluate_juel(payload: ExpressionRequest) -> ExpressionResult:
    return SimulationService().juel(payload)


@router.post("/expressions/feel", response_model=ExpressionResult)
def evaluate_feel(payload: ExpressionRequest) -> ExpressionResult:
    return SimulationService().feel(payload)


@router.post("/dmn/evaluate", response_model=DmnEvaluationResult)
def evaluate_dmn(payload: DmnEvaluationRequest) -> DmnEvaluationResult:
    return SimulationService().dmn(payload)


@router.post("/workflow/run", response_model=WorkflowSimulationResult)
def run_workflow(payload: WorkflowSimulationRequest) -> WorkflowSimulationResult:
    return SimulationService().workflow(payload)


@router.post("/incidents/run", response_model=IncidentSimulationResult)
def run_incident(payload: IncidentSimulationRequest) -> IncidentSimulationResult:
    return SimulationService().incident(payload)
