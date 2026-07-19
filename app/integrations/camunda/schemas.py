"""Bounded local API schemas for the optional Camunda 7 adapter."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

CamundaScalar = str | int | float | bool | None
VariableType = Literal["String", "Integer", "Long", "Double", "Boolean"]
PROCESS_KEY_PATTERN = r"^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$"
IDENTIFIER_PATTERN = r"^[A-Za-z_][A-Za-z0-9_-]*$"


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class VariableValueInfo(StrictModel):
    transient: bool = False


class CamundaVariable(StrictModel):
    value: CamundaScalar
    type: VariableType | None = None
    value_info: VariableValueInfo | None = None

    @model_validator(mode="after")
    def validate_typed_value(self) -> "CamundaVariable":
        if self.value is None or self.type is None:
            return self
        valid = {
            "String": isinstance(self.value, str),
            "Integer": isinstance(self.value, int) and not isinstance(self.value, bool),
            "Long": isinstance(self.value, int) and not isinstance(self.value, bool),
            "Double": isinstance(self.value, (int, float))
            and not isinstance(self.value, bool),
            "Boolean": isinstance(self.value, bool),
        }
        if not valid[self.type]:
            raise ValueError(f"value does not match Camunda type {self.type}")
        return self


VariableName = Annotated[
    str,
    Field(min_length=1, max_length=80, pattern=IDENTIFIER_PATTERN),
]
Variables = dict[VariableName, CamundaVariable]


class DeploymentCreateRequest(StrictModel):
    deployment_name: str = Field(min_length=1, max_length=120, pattern=r"^[^\r\n]+$")
    resource_name: str = Field(
        min_length=6,
        max_length=128,
        pattern=r"^[A-Za-z0-9][A-Za-z0-9._-]*\.(?:bpmn|bpmn20\.xml)$",
    )
    bpmn_xml: str = Field(min_length=1, max_length=1_000_000)
    enable_duplicate_filtering: bool = True
    deploy_changed_only: bool = True


class StartProcessRequest(StrictModel):
    process_definition_key: str = Field(
        min_length=1, max_length=100, pattern=PROCESS_KEY_PATTERN
    )
    business_key: str | None = Field(default=None, min_length=1, max_length=255)
    variables: Variables = Field(default_factory=dict, max_length=50)


class CorrelateMessageRequest(StrictModel):
    message_name: str = Field(min_length=1, max_length=100, pattern=PROCESS_KEY_PATTERN)
    business_key: str | None = Field(default=None, min_length=1, max_length=255)
    process_instance_id: str | None = Field(default=None, min_length=1, max_length=128)
    correlation_variables: Variables = Field(default_factory=dict, max_length=30)
    process_variables: Variables = Field(default_factory=dict, max_length=50)
    correlate_all: bool = False


class ExternalTaskTopic(StrictModel):
    topic_name: str = Field(min_length=1, max_length=100, pattern=PROCESS_KEY_PATTERN)
    lock_duration: int = Field(ge=1_000, le=600_000)
    variables: list[VariableName] = Field(default_factory=list, max_length=50)


class FetchExternalTasksRequest(StrictModel):
    worker_id: str = Field(min_length=1, max_length=100, pattern=IDENTIFIER_PATTERN)
    max_tasks: int = Field(ge=1, le=20)
    use_priority: bool = True
    topics: list[ExternalTaskTopic] = Field(min_length=1, max_length=10)

    @model_validator(mode="after")
    def unique_topics(self) -> "FetchExternalTasksRequest":
        names = [topic.topic_name for topic in self.topics]
        if len(names) != len(set(names)):
            raise ValueError("topic names must be unique")
        return self


class ExternalTaskCompleteRequest(StrictModel):
    worker_id: str = Field(min_length=1, max_length=100, pattern=IDENTIFIER_PATTERN)
    variables: Variables = Field(default_factory=dict, max_length=50)
    local_variables: Variables = Field(default_factory=dict, max_length=50)


class ExternalTaskBpmnErrorRequest(StrictModel):
    worker_id: str = Field(min_length=1, max_length=100, pattern=IDENTIFIER_PATTERN)
    error_code: str = Field(min_length=1, max_length=100)
    error_message: str | None = Field(default=None, max_length=500)
    variables: Variables = Field(default_factory=dict, max_length=50)


class ExternalTaskFailureRequest(StrictModel):
    worker_id: str = Field(min_length=1, max_length=100, pattern=IDENTIFIER_PATTERN)
    error_message: str = Field(min_length=1, max_length=500)
    error_details: str | None = Field(default=None, max_length=2_000)
    retries: int = Field(ge=0, le=100)
    retry_timeout: int = Field(ge=0, le=3_600_000)
    variables: Variables = Field(default_factory=dict, max_length=50)
    local_variables: Variables = Field(default_factory=dict, max_length=50)


class CamundaHealthRead(BaseModel):
    status: Literal["disabled", "connected", "error"]
    mode: Literal["live_camunda_7"] = "live_camunda_7"
    engine_names: list[str] = Field(default_factory=list)
    message: str
    connection_made: bool
    simulation_available: bool = True
    setup_documentation: str


class CamundaOperationRead(BaseModel):
    mode: Literal["live_camunda_7"] = "live_camunda_7"
    operation: Literal[
        "deployment",
        "process_start",
        "message_correlation",
        "external_task_fetch",
        "external_task_complete",
        "external_task_bpmn_error",
        "external_task_failure",
    ]
    status: Literal["completed"] = "completed"
    data: object = None
