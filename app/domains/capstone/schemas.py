"""Bounded milestone submissions and public capstone results."""

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class CapstoneModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class DiscoverySubmission(CapstoneModel):
    trigger: str = Field(min_length=5, max_length=300)
    outcomes: list[str] = Field(min_length=3, max_length=8)
    actors: list[str] = Field(min_length=3, max_length=12)
    exceptions: list[str] = Field(min_length=2, max_length=12)
    assumptions: list[str] = Field(min_length=2, max_length=10)


class BpmnElement(CapstoneModel):
    id: str = Field(pattern=r"^[a-z][a-z0-9_]*$", max_length=100)
    type: Literal[
        "start_event",
        "end_event",
        "user_task",
        "service_task",
        "external_task",
        "exclusive_gateway",
        "intermediate_catch_event",
    ]


class BpmnFlow(CapstoneModel):
    id: str = Field(pattern=r"^[a-z][a-z0-9_]*$", max_length=100)
    source: str = Field(min_length=1, max_length=100)
    target: str = Field(min_length=1, max_length=100)


class BpmnDesignSubmission(CapstoneModel):
    process_definition_key: str = Field(pattern=r"^[a-z][a-z0-9-]*$", max_length=100)
    participants: list[str] = Field(min_length=2, max_length=8)
    lanes: list[str] = Field(min_length=3, max_length=12)
    flow_nodes: list[BpmnElement] = Field(min_length=6, max_length=50)
    sequence_flows: list[BpmnFlow] = Field(min_length=5, max_length=80)
    message_flows: list[BpmnFlow] = Field(min_length=1, max_length=20)


class VariableDefinition(CapstoneModel):
    name: str = Field(pattern=r"^[A-Za-z_][A-Za-z0-9_]*$", max_length=80)
    type: Literal["String", "Boolean", "Integer", "Double", "Json"]
    scope: Literal["process", "local"]


class FormFieldDefinition(CapstoneModel):
    id: str = Field(pattern=r"^[A-Za-z_][A-Za-z0-9_]*$", max_length=80)
    type: Literal["text", "number", "boolean", "select"]
    required: bool


class VariablesFormsSubmission(CapstoneModel):
    variables: list[VariableDefinition] = Field(min_length=3, max_length=30)
    form_fields: list[FormFieldDefinition] = Field(min_length=3, max_length=30)
    validation_rules: list[str] = Field(min_length=2, max_length=20)
    input_mapping: list[str] = Field(min_length=1, max_length=20)
    output_mapping: list[str] = Field(min_length=1, max_length=20)


class CapstoneDmnRule(CapstoneModel):
    id: str = Field(pattern=r"^[a-z][a-z0-9_-]*$", max_length=80)
    conditions: dict[str, str | int | float | bool] = Field(min_length=1, max_length=10)
    output: dict[str, str | int | float | bool] = Field(min_length=1, max_length=10)


class ExpressionsDmnSubmission(CapstoneModel):
    juel_conditions: list[str] = Field(min_length=2, max_length=12)
    dmn_rules: list[CapstoneDmnRule] = Field(min_length=2, max_length=30)
    feel_unary_tests: list[str] = Field(min_length=2, max_length=20)
    hit_policy: Literal["FIRST", "UNIQUE", "COLLECT"]
    null_handling: str = Field(min_length=10, max_length=500)


class ServiceExternalTaskSubmission(CapstoneModel):
    implementation_boundary: str = Field(min_length=10, max_length=500)
    external_task_topic: str = Field(pattern=r"^[a-z][a-z0-9-]*$", max_length=100)
    worker_lifecycle: list[str] = Field(min_length=4, max_length=12)
    idempotency_key: str = Field(min_length=3, max_length=100)
    retry_policy: str = Field(min_length=10, max_length=500)


class EventsMessagesSubmission(CapstoneModel):
    message_name: str = Field(pattern=r"^[a-z][a-z0-9-]*$", max_length=100)
    business_key: str = Field(min_length=3, max_length=100)
    correlation_variables: list[str] = Field(min_length=1, max_length=10)
    timer_definition: str = Field(min_length=3, max_length=100)
    timeout_path: list[str] = Field(min_length=2, max_length=12)


class ErrorHandlingSubmission(CapstoneModel):
    bpmn_errors: list[str] = Field(min_length=1, max_length=10)
    technical_failures: list[str] = Field(min_length=2, max_length=12)
    retry_strategy: str = Field(min_length=10, max_length=500)
    incident_response: list[str] = Field(min_length=3, max_length=12)
    recovery_owner: str = Field(min_length=3, max_length=100)


class TestCaseDefinition(CapstoneModel):
    name: str = Field(min_length=3, max_length=100)
    path: Literal["happy", "rejection", "timeout", "technical_failure"]
    expected: str = Field(min_length=5, max_length=300)


class TestingExplanationSubmission(CapstoneModel):
    test_cases: list[TestCaseDefinition] = Field(min_length=4, max_length=20)
    observability_evidence: list[str] = Field(min_length=2, max_length=12)
    versioning_plan: str = Field(min_length=10, max_length=500)
    limitations: list[str] = Field(min_length=2, max_length=12)
    final_explanation: str = Field(min_length=80, max_length=3000)


class CapstoneSubmissionRequest(BaseModel):
    submission: dict[str, Any]


class RubricCheckRead(BaseModel):
    id: str
    passed: bool
    required: bool
    points: int
    max_points: int
    message: str


class CapstoneMilestoneRead(BaseModel):
    id: str
    title: str
    max_score: int
    status: Literal["not_started", "submitted", "passed"]
    score: int
    checks: list[RubricCheckRead]
    submission: dict[str, Any] | None
    submission_example: dict[str, Any]
    updated_at: datetime | None


class CapstoneRead(BaseModel):
    learner_id: str
    project_name: Literal["Smart Lab Purchase Approval"] = "Smart Lab Purchase Approval"
    milestones: list[CapstoneMilestoneRead]
    total_score: int
    mandatory_complete: bool
    completed: bool


class CapstoneSubmissionRead(BaseModel):
    milestone: CapstoneMilestoneRead
    total_score: int
    mandatory_complete: bool
    completed: bool


class CapstoneValidationRead(BaseModel):
    learner_id: str
    total_score: int
    mandatory_complete: bool
    completed: bool
    missing_milestones: list[str]
    blocked_checks: list[str]
    xp_awarded: int
