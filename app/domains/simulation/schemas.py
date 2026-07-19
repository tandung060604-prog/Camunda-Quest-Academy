"""Bounded input and output schemas for local simulations."""

from typing import Literal

from pydantic import BaseModel, Field

Scalar = str | int | float | bool | None


class ExpressionRequest(BaseModel):
    expression: str = Field(min_length=1, max_length=300)
    variables: dict[str, Scalar] = Field(default_factory=dict, max_length=30)


class ExpressionResult(BaseModel):
    mode: Literal["simulation"] = "simulation"
    dialect: Literal["limited-juel", "limited-feel"]
    result: bool
    supported_scope: str


class DmnRuleInput(BaseModel):
    id: str = Field(min_length=1, max_length=80, pattern=r"^[a-z][a-z0-9_-]*$")
    conditions: dict[str, Scalar] = Field(min_length=1, max_length=20)
    output: dict[str, Scalar] = Field(min_length=1, max_length=20)


class DmnEvaluationRequest(BaseModel):
    inputs: dict[str, Scalar] = Field(min_length=1, max_length=20)
    rules: list[DmnRuleInput] = Field(min_length=1, max_length=50)
    hit_policy: Literal["FIRST", "UNIQUE", "COLLECT"] = "FIRST"


class DmnEvaluationResult(BaseModel):
    mode: Literal["simulation"] = "simulation"
    hit_policy: str
    matched_rule_ids: list[str]
    outputs: list[dict[str, Scalar]]
    supported_scope: str


class WorkflowSimulationRequest(BaseModel):
    request_id: str = Field(min_length=1, max_length=80)
    amount: float = Field(ge=0, le=1_000_000_000)
    manager_approved: bool
    finance_threshold: float = Field(default=1000, ge=0, le=1_000_000_000)
    finance_approved: bool = True
    vendor_outcome: Literal["message_received", "timeout"] = "message_received"
    persistence_outcome: Literal["success", "technical_failure"] = "success"


class TokenStep(BaseModel):
    element_id: str
    element_type: str
    label: str
    state: Literal["entered", "waiting", "completed", "incident", "ended"]


class WorkflowSimulationResult(BaseModel):
    mode: Literal["simulation"] = "simulation"
    process_definition_key: Literal["smart-lab-purchase-approval"] = (
        "smart-lab-purchase-approval"
    )
    status: Literal["approved", "rejected", "timed_out", "incident"]
    trace: list[TokenStep]
    variables: dict[str, Scalar]
    engine_instance_id: None = None
    notice: str


class IncidentSimulationRequest(BaseModel):
    scenario: Literal[
        "failed_job",
        "external_task_retries_exhausted",
        "bpmn_error",
        "business_rejection",
    ]
    action: Literal["inspect", "retry", "resolve"] = "inspect"


class IncidentSimulationResult(BaseModel):
    mode: Literal["simulation"] = "simulation"
    scenario: str
    classification: Literal["technical_incident", "business_outcome"]
    creates_incident: bool
    cockpit_visible: bool
    action_result: str
    learning_note: str


class BpmnElementRead(BaseModel):
    id: str
    name: str
    category: str
    svg_shape: str
    semantic_use: str
    common_mistake: str


class BpmnTrainerRead(BaseModel):
    mode: Literal["simulation"] = "simulation"
    elements: list[BpmnElementRead]
    supported_scope: str


class BpmnWorkshopNodeInput(BaseModel):
    id: str = Field(min_length=1, max_length=40, pattern=r"^[a-z][a-z0-9_]*$")
    element_type: Literal[
        "start-event",
        "end-event",
        "user-task",
        "service-task",
        "exclusive-gateway",
        "parallel-gateway",
        "message-event",
    ]
    label: str = Field(min_length=1, max_length=100)
    lane: str = Field(
        default="main",
        min_length=1,
        max_length=40,
        pattern=r"^[a-z][a-z0-9_-]*$",
    )


class BpmnWorkshopFlowInput(BaseModel):
    id: str = Field(min_length=1, max_length=40, pattern=r"^[a-z][a-z0-9_]*$")
    source_id: str = Field(min_length=1, max_length=40)
    target_id: str = Field(min_length=1, max_length=40)
    condition: str = Field(default="", max_length=160)
    is_default: bool = False


class BpmnWorkshopRequest(BaseModel):
    locale: Literal["vi", "en"] = "vi"
    nodes: list[BpmnWorkshopNodeInput] = Field(min_length=2, max_length=14)
    flows: list[BpmnWorkshopFlowInput] = Field(min_length=1, max_length=28)


class BpmnWorkshopCheck(BaseModel):
    code: str
    passed: bool
    severity: Literal["error", "warning"]
    message: str
    related_ids: list[str] = Field(default_factory=list)


class BpmnWorkshopResult(BaseModel):
    mode: Literal["simulation"] = "simulation"
    valid: bool
    score: int = Field(ge=0, le=100)
    checks: list[BpmnWorkshopCheck]
    node_count: int
    flow_count: int
    supported_scope: str
    engine_instance_id: None = None
