"""Facade for safe local Camunda 7 learning simulations."""

from app.domains.simulation.bpmn_workshop import validate_bpmn_workshop
from app.domains.simulation.dmn import evaluate_decision_table
from app.domains.simulation.expressions import evaluate_expression
from app.domains.simulation.schemas import (
    BpmnElementRead,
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
from app.domains.simulation.workflow import simulate_incident, simulate_purchase

SCOPE_NOTICE = "Limited teaching subset only; no Camunda 7 engine, full JUEL runtime, or full FEEL/DMN engine."

BPMN_ELEMENTS = (
    BpmnElementRead(
        id="start-event",
        name="Start Event",
        category="event",
        svg_shape="single-circle",
        semantic_use="Marks where a process instance begins.",
        common_mistake="Using multiple unqualified starts without distinct triggers.",
    ),
    BpmnElementRead(
        id="end-event",
        name="End Event",
        category="event",
        svg_shape="bold-circle",
        semantic_use="Marks a completed path and its end result.",
        common_mistake="Treating a task with no outgoing flow as an explicit end.",
    ),
    BpmnElementRead(
        id="user-task",
        name="User Task",
        category="activity",
        svg_shape="rounded-rectangle",
        semantic_use="Waits for human work, commonly completed through Tasklist.",
        common_mistake="Using it for an automated REST or database operation.",
    ),
    BpmnElementRead(
        id="exclusive-gateway",
        name="Exclusive Gateway",
        category="gateway",
        svg_shape="diamond-x",
        semantic_use="Selects one outgoing path whose condition is true.",
        common_mistake="Overlapping conditions without a clear order or default flow.",
    ),
    BpmnElementRead(
        id="parallel-gateway",
        name="Parallel Gateway",
        category="gateway",
        svg_shape="diamond-plus",
        semantic_use="Creates or synchronizes concurrent token paths.",
        common_mistake="Using conditions on parallel outgoing sequence flows.",
    ),
    BpmnElementRead(
        id="message-event",
        name="Message Catch Event",
        category="event",
        svg_shape="double-circle-envelope",
        semantic_use="Waits for a correlated message with an explicit message name.",
        common_mistake="Confusing a message with an internal sequence flow.",
    ),
    BpmnElementRead(
        id="pool-lane",
        name="Pool and Lane",
        category="participant",
        svg_shape="partitioned-rectangle",
        semantic_use="Separates participants and partitions responsibility inside one participant.",
        common_mistake="Modeling an external vendor as an internal lane.",
    ),
    BpmnElementRead(
        id="message-flow",
        name="Message Flow",
        category="connector",
        svg_shape="dashed-arrow",
        semantic_use="Represents communication between separate participants.",
        common_mistake="Drawing it between activities inside the same pool.",
    ),
)


class SimulationService:
    def bpmn_elements(self) -> BpmnTrainerRead:
        return BpmnTrainerRead(
            elements=list(BPMN_ELEMENTS),
            supported_scope="Semantic recognition trainer; it is not a BPMN modeler or executable XML validator.",
        )

    def bpmn_workshop(self, payload: BpmnWorkshopRequest) -> BpmnWorkshopResult:
        return validate_bpmn_workshop(payload)

    def juel(self, payload: ExpressionRequest) -> ExpressionResult:
        return ExpressionResult(
            dialect="limited-juel",
            result=evaluate_expression(payload.expression, payload.variables, "juel"),
            supported_scope=(
                "${...} or #{...}, scalar variables, parentheses, !, &&, ||, "
                "and == != < <= > >= only. No methods, properties, beans, or arithmetic."
            ),
        )

    def feel(self, payload: ExpressionRequest) -> ExpressionResult:
        return ExpressionResult(
            dialect="limited-feel",
            result=evaluate_expression(payload.expression, payload.variables, "feel"),
            supported_scope=(
                "Scalar variables, parentheses, not/and/or, and = != < <= > >= only. "
                "No contexts, lists, functions, dates, or arithmetic."
            ),
        )

    def dmn(self, payload: DmnEvaluationRequest) -> DmnEvaluationResult:
        return evaluate_decision_table(payload)

    def workflow(self, payload: WorkflowSimulationRequest) -> WorkflowSimulationResult:
        return simulate_purchase(payload)

    def incident(self, payload: IncidentSimulationRequest) -> IncidentSimulationResult:
        return simulate_incident(payload)
