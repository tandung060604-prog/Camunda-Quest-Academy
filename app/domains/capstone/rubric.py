"""Deterministic Smart Lab Purchase Approval capstone rubric."""

from collections.abc import Callable
from dataclasses import dataclass

from app.domains.capstone.schemas import (
    BpmnDesignSubmission,
    CapstoneModel,
    DiscoverySubmission,
    ErrorHandlingSubmission,
    EventsMessagesSubmission,
    ExpressionsDmnSubmission,
    RubricCheckRead,
    ServiceExternalTaskSubmission,
    TestingExplanationSubmission,
    VariablesFormsSubmission,
)

Scorer = Callable[[CapstoneModel], list[RubricCheckRead]]


@dataclass(frozen=True, slots=True)
class MilestoneDefinition:
    id: str
    title: str
    max_score: int
    model: type[CapstoneModel]
    score: Scorer
    example: dict[str, object]


def _check(
    identifier: str,
    passed: bool,
    points: int,
    message: str,
    *,
    required: bool = False,
) -> RubricCheckRead:
    return RubricCheckRead(
        id=identifier,
        passed=passed,
        required=required,
        points=points if passed else 0,
        max_points=points,
        message=(f"Passed: {message}" if passed else f"Improve: {message}"),
    )


def _text(items: list[str]) -> str:
    return " ".join(items).lower()


def _discovery(model: CapstoneModel) -> list[RubricCheckRead]:
    item = DiscoverySubmission.model_validate(model)
    outcomes = _text(item.outcomes)
    actors = _text(item.actors)
    exceptions = _text(item.exceptions)
    return [
        _check(
            "concrete-trigger",
            "request" in item.trigger.lower() and "submit" in item.trigger.lower(),
            2,
            "trigger names a submitted request",
            required=True,
        ),
        _check(
            "three-outcomes",
            all(term in outcomes for term in ("approv", "reject", "timeout")),
            2,
            "outcomes cover approval, rejection, and timeout",
            required=True,
        ),
        _check(
            "actors",
            all(
                term in actors for term in ("requester", "manager", "finance", "vendor")
            ),
            2,
            "actors include requester, manager, finance, and vendor",
            required=True,
        ),
        _check(
            "exceptions",
            len(item.exceptions) >= 3
            and "timeout" in exceptions
            and ("technical" in exceptions or "failure" in exceptions),
            2,
            "exceptions include timeout and technical failure",
        ),
        _check(
            "assumptions",
            len(item.assumptions) >= 2,
            2,
            "at least two assumptions remain explicit",
        ),
    ]


def _bpmn(model: CapstoneModel) -> list[RubricCheckRead]:
    item = BpmnDesignSubmission.model_validate(model)
    participants = _text(item.participants)
    lanes = _text(item.lanes)
    node_ids = {node.id for node in item.flow_nodes}
    node_types = {node.type for node in item.flow_nodes}
    flows_valid = all(
        flow.source in node_ids and flow.target in node_ids
        for flow in [*item.sequence_flows, *item.message_flows]
    )
    return [
        _check(
            "process-key",
            item.process_definition_key == "smart-lab-purchase-approval",
            4,
            "uses the stable Smart Lab process-definition key",
            required=True,
        ),
        _check(
            "participant-boundary",
            "organization" in participants and "vendor" in participants,
            4,
            "organization and vendor are separate participants",
            required=True,
        ),
        _check(
            "responsibility-lanes",
            all(role in lanes for role in ("requester", "manager", "finance")),
            4,
            "requester, manager, and finance are lanes",
            required=True,
        ),
        _check(
            "semantic-nodes",
            {
                "start_event",
                "end_event",
                "user_task",
                "exclusive_gateway",
                "intermediate_catch_event",
                "external_task",
            }.issubset(node_types),
            4,
            "nodes cover start/end, human decision, gateway, message wait, and external work",
            required=True,
        ),
        _check(
            "valid-flows",
            flows_valid
            and len(item.sequence_flows) >= 5
            and len(item.message_flows) >= 1,
            4,
            "flows reference stable nodes and include vendor message flow",
            required=True,
        ),
    ]


def _variables_forms(model: CapstoneModel) -> list[RubricCheckRead]:
    item = VariablesFormsSubmission.model_validate(model)
    variables = {variable.name: variable for variable in item.variables}
    fields = {field.id: field for field in item.form_fields}
    return [
        _check(
            "required-variables",
            {"request_id", "amount", "manager_approved"}.issubset(variables),
            2,
            "defines request_id, amount, and manager_approved",
            required=True,
        ),
        _check(
            "variable-types",
            variables.get("amount") is not None
            and variables["amount"].type in {"Integer", "Double"}
            and variables.get("manager_approved") is not None
            and variables["manager_approved"].type == "Boolean",
            2,
            "amount and manager approval use compatible types",
            required=True,
        ),
        _check(
            "variable-scope",
            all(variable.scope in {"process", "local"} for variable in item.variables)
            and any(variable.scope == "process" for variable in item.variables),
            2,
            "scope decisions include process scope",
        ),
        _check(
            "required-form-fields",
            {"item", "amount", "request_id"}.issubset(fields)
            and fields["amount"].required,
            2,
            "form captures required item, amount, and request ID",
            required=True,
        ),
        _check(
            "mappings-validation",
            bool(
                len(item.validation_rules) >= 2
                and item.input_mapping
                and item.output_mapping
            ),
            2,
            "validation plus input/output mappings are explicit",
        ),
    ]


def _expressions_dmn(model: CapstoneModel) -> list[RubricCheckRead]:
    item = ExpressionsDmnSubmission.model_validate(model)
    juel = _text(item.juel_conditions)
    dmn = " ".join(str(rule.model_dump()) for rule in item.dmn_rules).lower()
    nulls = item.null_handling.lower()
    return [
        _check(
            "juel-conditions",
            ("${" in juel or "#{" in juel)
            and any(operator in juel for operator in (">", "==", "<")),
            3,
            "uses wrapped Unified EL/JUEL-style gateway conditions",
            required=True,
        ),
        _check(
            "dmn-rules",
            len(item.dmn_rules) >= 2 and "amount" in dmn and "decision" in dmn,
            3,
            "DMN rules map amount inputs to a decision output",
            required=True,
        ),
        _check(
            "feel-unary-tests",
            len(item.feel_unary_tests) >= 2
            and any(
                operator in _text(item.feel_unary_tests) for operator in ("<", ">", "[")
            ),
            3,
            "FEEL unary tests cover ranges or comparisons",
            required=True,
        ),
        _check(
            "hit-policy",
            item.hit_policy in {"FIRST", "UNIQUE", "COLLECT"},
            3,
            "declares a supported hit policy",
            required=True,
        ),
        _check(
            "null-handling",
            "null" in nulls
            and any(term in nulls for term in ("reject", "default", "error")),
            3,
            "documents an explicit null strategy",
        ),
    ]


def _service_external(model: CapstoneModel) -> list[RubricCheckRead]:
    item = ServiceExternalTaskSubmission.model_validate(model)
    lifecycle = _text(item.worker_lifecycle)
    boundary = item.implementation_boundary.lower()
    retry = item.retry_policy.lower()
    return [
        _check(
            "implementation-boundary",
            "external task" in boundary
            and ("java delegate" in boundary or "engine" in boundary),
            2,
            "separates external-task work from in-engine implementation",
        ),
        _check(
            "topic",
            item.external_task_topic == "persist-purchase-decision",
            2,
            "uses stable topic persist-purchase-decision",
            required=True,
        ),
        _check(
            "worker-lifecycle",
            all(term in lifecycle for term in ("fetch", "lock", "complete", "failure")),
            2,
            "worker covers fetch-and-lock, complete, and failure",
            required=True,
        ),
        _check(
            "idempotency",
            any(
                term in item.idempotency_key.lower() for term in ("request", "business")
            ),
            2,
            "idempotency key derives from request or business identity",
            required=True,
        ),
        _check(
            "retry-policy",
            "retr" in retry
            and any(term in retry for term in ("backoff", "zero", "incident")),
            2,
            "retry policy explains exhaustion or backoff",
        ),
    ]


def _events_messages(model: CapstoneModel) -> list[RubricCheckRead]:
    item = EventsMessagesSubmission.model_validate(model)
    correlation = _text(item.correlation_variables)
    timeout = _text(item.timeout_path)
    return [
        _check(
            "message-name",
            item.message_name == "vendor-quote-received",
            2,
            "uses stable message name vendor-quote-received",
            required=True,
        ),
        _check(
            "business-key",
            "request" in item.business_key.lower(),
            2,
            "business key identifies the purchase request",
            required=True,
        ),
        _check(
            "correlation",
            "request" in correlation,
            2,
            "correlation variables include request identity",
            required=True,
        ),
        _check(
            "timer",
            item.timer_definition.startswith(("P", "R"))
            or "day" in item.timer_definition.lower(),
            2,
            "timer has an explicit duration or cycle",
            required=True,
        ),
        _check(
            "timeout-path",
            "notify" in timeout and ("end" in timeout or "close" in timeout),
            2,
            "timeout path notifies and reaches an end",
            required=True,
        ),
    ]


def _errors(model: CapstoneModel) -> list[RubricCheckRead]:
    item = ErrorHandlingSubmission.model_validate(model)
    business = _text(item.bpmn_errors)
    technical = _text(item.technical_failures)
    retry = item.retry_strategy.lower()
    incident = _text(item.incident_response)
    return [
        _check(
            "business-errors",
            any(term in business for term in ("reject", "policy", "business")),
            2,
            "models expected business errors separately",
            required=True,
        ),
        _check(
            "technical-failures",
            any(
                term in technical
                for term in ("network", "database", "persist", "timeout")
            ),
            2,
            "identifies technical integration failures",
            required=True,
        ),
        _check(
            "retry-strategy",
            "retr" in retry
            and any(term in retry for term in ("backoff", "count", "zero")),
            2,
            "retry strategy is bounded",
        ),
        _check(
            "incident-response",
            all(term in incident for term in ("inspect", "fix", "retry")),
            2,
            "incident response inspects, fixes, and retries",
            required=True,
        ),
        _check(
            "recovery-owner",
            bool(item.recovery_owner.strip()),
            2,
            "assigns operational recovery ownership",
        ),
    ]


def _testing(model: CapstoneModel) -> list[RubricCheckRead]:
    item = TestingExplanationSubmission.model_validate(model)
    paths = {case.path for case in item.test_cases}
    evidence = _text(item.observability_evidence)
    versioning = item.versioning_plan.lower()
    limitations = _text(item.limitations)
    explanation = item.final_explanation.lower()
    return [
        _check(
            "mandatory-path-tests",
            {"happy", "rejection", "timeout", "technical_failure"}.issubset(paths),
            4,
            "tests all mandatory process paths",
            required=True,
        ),
        _check(
            "asserted-results",
            all(len(case.expected.strip()) >= 5 for case in item.test_cases),
            2,
            "every test has an observable expected result",
        ),
        _check(
            "observability",
            any(term in evidence for term in ("history", "cockpit", "incident", "log")),
            2,
            "collects operational evidence",
        ),
        _check(
            "versioning",
            any(term in versioning for term in ("version", "migration", "instance")),
            2,
            "addresses definition versioning or migration",
        ),
        _check(
            "limitations",
            "simulation" in limitations
            and ("engine" in limitations or "live" in limitations),
            2,
            "states the local simulation boundary",
            required=True,
        ),
        _check(
            "final-explanation",
            all(term in explanation for term in ("camunda 7", "process", "simulation")),
            3,
            "final explanation connects Camunda 7, process design, and simulation",
            required=True,
        ),
    ]


MILESTONES = (
    MilestoneDefinition(
        "01-discovery",
        "Process discovery",
        10,
        DiscoverySubmission,
        _discovery,
        {
            "trigger": "Requester submits a purchase request",
            "outcomes": [
                "approved and notified",
                "rejected and notified",
                "vendor timeout and notified",
            ],
            "actors": ["requester", "manager", "finance", "vendor"],
            "exceptions": [
                "vendor timeout",
                "technical persistence failure",
                "policy rejection",
            ],
            "assumptions": [
                "finance threshold requires confirmation",
                "vendor SLA requires confirmation",
            ],
        },
    ),
    MilestoneDefinition(
        "02-bpmn-design",
        "BPMN design",
        20,
        BpmnDesignSubmission,
        _bpmn,
        {
            "process_definition_key": "smart-lab-purchase-approval",
            "participants": ["organization", "vendor"],
            "lanes": ["requester", "manager", "finance"],
            "flow_nodes": [
                {"id": "start_request", "type": "start_event"},
                {"id": "task_manager", "type": "user_task"},
                {"id": "gateway_decision", "type": "exclusive_gateway"},
                {"id": "event_vendor", "type": "intermediate_catch_event"},
                {"id": "external_persist", "type": "external_task"},
                {"id": "end_approved", "type": "end_event"},
            ],
            "sequence_flows": [
                {"id": f"flow_{index}", "source": source, "target": target}
                for index, (source, target) in enumerate(
                    [
                        ("start_request", "task_manager"),
                        ("task_manager", "gateway_decision"),
                        ("gateway_decision", "event_vendor"),
                        ("event_vendor", "external_persist"),
                        ("external_persist", "end_approved"),
                    ],
                    1,
                )
            ],
            "message_flows": [
                {
                    "id": "message_vendor_quote",
                    "source": "event_vendor",
                    "target": "external_persist",
                }
            ],
        },
    ),
    MilestoneDefinition(
        "03-variables-forms",
        "Variables and forms",
        10,
        VariablesFormsSubmission,
        _variables_forms,
        {
            "variables": [
                {"name": "request_id", "type": "String", "scope": "process"},
                {"name": "amount", "type": "Double", "scope": "process"},
                {"name": "manager_approved", "type": "Boolean", "scope": "process"},
            ],
            "form_fields": [
                {"id": "request_id", "type": "text", "required": True},
                {"id": "item", "type": "text", "required": True},
                {"id": "amount", "type": "number", "required": True},
            ],
            "validation_rules": ["amount must be positive", "item is required"],
            "input_mapping": ["form amount to process amount"],
            "output_mapping": ["decision to manager_approved"],
        },
    ),
    MilestoneDefinition(
        "04-expressions-dmn",
        "Expressions and DMN",
        15,
        ExpressionsDmnSubmission,
        _expressions_dmn,
        {
            "juel_conditions": ["${amount > 1000}", "${manager_approved == true}"],
            "dmn_rules": [
                {
                    "id": "low",
                    "conditions": {"amount": "<= 1000"},
                    "output": {"decision": "approve"},
                },
                {
                    "id": "high",
                    "conditions": {"amount": "> 1000"},
                    "output": {"decision": "review"},
                },
            ],
            "feel_unary_tests": ["[0..1000]", "> 1000"],
            "hit_policy": "FIRST",
            "null_handling": "Reject null amount as a validation error before decision evaluation.",
        },
    ),
    MilestoneDefinition(
        "05-service-external-tasks",
        "Service and external tasks",
        10,
        ServiceExternalTaskSubmission,
        _service_external,
        {
            "implementation_boundary": "Use an external task worker instead of an in-engine Java Delegate for Python persistence.",
            "external_task_topic": "persist-purchase-decision",
            "worker_lifecycle": [
                "fetch and lock",
                "perform idempotent work",
                "complete",
                "report failure with retries",
            ],
            "idempotency_key": "purchase request business key",
            "retry_policy": "Use bounded retries with backoff; zero retries creates an incident for investigation.",
        },
    ),
    MilestoneDefinition(
        "06-events-messages",
        "Events and messages",
        10,
        EventsMessagesSubmission,
        _events_messages,
        {
            "message_name": "vendor-quote-received",
            "business_key": "purchase request ID",
            "correlation_variables": ["request_id"],
            "timer_definition": "P2D",
            "timeout_path": ["notify requester", "end timed out"],
        },
    ),
    MilestoneDefinition(
        "07-error-handling",
        "Error handling",
        10,
        ErrorHandlingSubmission,
        _errors,
        {
            "bpmn_errors": ["business policy rejection"],
            "technical_failures": ["database persistence failure", "network timeout"],
            "retry_strategy": "Retry three times with backoff, then set retries to zero.",
            "incident_response": [
                "inspect incident in Cockpit",
                "fix root cause",
                "retry failed job",
            ],
            "recovery_owner": "operations engineer",
        },
    ),
    MilestoneDefinition(
        "08-testing-explanation",
        "Testing and final explanation",
        15,
        TestingExplanationSubmission,
        _testing,
        {
            "test_cases": [
                {
                    "name": "approved request",
                    "path": "happy",
                    "expected": "approved end event",
                },
                {
                    "name": "manager rejects",
                    "path": "rejection",
                    "expected": "rejected end event",
                },
                {
                    "name": "vendor silent",
                    "path": "timeout",
                    "expected": "timeout notification and end",
                },
                {
                    "name": "persistence fails",
                    "path": "technical_failure",
                    "expected": "retries then incident",
                },
            ],
            "observability_evidence": ["history activity", "Cockpit incident"],
            "versioning_plan": "Deploy a new process-definition version and assess active-instance migration separately.",
            "limitations": [
                "academy uses Simulation Mode",
                "no live Process Engine deployment",
            ],
            "final_explanation": "This Camunda 7 process separates human decisions, external work, messages, timers, and incidents. The academy Simulation Mode verifies deterministic paths but does not deploy a real process instance, so live operational behavior must be tested separately.",
        },
    ),
)

MILESTONES_BY_ID = {milestone.id: milestone for milestone in MILESTONES}
