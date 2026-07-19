"""Allow-listed lab validators; no submission is ever evaluated as code."""

import re
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from app.domains.assessments.schemas import LabCheckRead

Validator = Callable[[dict[str, Any]], list[LabCheckRead]]


@dataclass(frozen=True)
class ValidationProfile:
    validate: Validator
    hints: tuple[str, str, str, str]


@dataclass(frozen=True)
class StructuredLabSpec:
    concepts: tuple[str, str, str, str]
    application: str
    risk: str


def _check(identifier: str, passed: bool, success: str, failure: str) -> LabCheckRead:
    return LabCheckRead(
        id=identifier, passed=passed, message=success if passed else failure
    )


def _string_list(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    return [
        item.strip().lower() for item in value if isinstance(item, str) and item.strip()
    ]


def _orientation(submission: dict[str, Any]) -> list[LabCheckRead]:
    expected = {
        "token_animation": "simulation",
        "gateway_evaluation": "both",
        "tasklist_task_completion": "live_camunda_7",
        "cockpit_incident_inspection": "live_camunda_7",
        "local_quiz_scoring": "simulation",
        "rest_message_correlation": "live_camunda_7",
    }
    classifications = submission.get("classifications")
    classification_ok = isinstance(classifications, dict) and all(
        classifications.get(key) == value for key, value in expected.items()
    )
    academy = " ".join(_string_list(submission.get("academy_components")))
    external = " ".join(_string_list(submission.get("external_components")))
    message = submission.get("disabled_message")
    message_text = message.lower() if isinstance(message, str) else ""
    return [
        _check(
            "capability-boundary",
            classification_ok,
            "All six capabilities use the correct operating boundary.",
            "Classify all six capabilities as simulation, live_camunda_7, or both.",
        ),
        _check(
            "academy-components",
            "python" in academy and ("quiz" in academy or "simulation" in academy),
            "The local Python academy boundary is explicit.",
            "Name Python and local quiz or simulation behavior as academy components.",
        ),
        _check(
            "external-components",
            "process engine" in external
            and ("tasklist" in external or "cockpit" in external),
            "Separately managed Camunda 7 components are explicit.",
            "Name the Process Engine and at least Tasklist or Cockpit as external components.",
        ),
        _check(
            "disabled-message",
            "disabled" in message_text
            and "no connection" in message_text
            and "no deployment" in message_text,
            "The disabled message denies both a connection and deployment.",
            "The message must include disabled, no connection, and no deployment.",
        ),
    ]


def _process_discovery(submission: dict[str, Any]) -> list[LabCheckRead]:
    trigger = submission.get("trigger")
    return [
        _check(
            "trigger",
            isinstance(trigger, str) and bool(trigger.strip()),
            "A concrete trigger is present.",
            "Provide a non-empty trigger.",
        ),
        _check(
            "outcomes",
            len(_string_list(submission.get("outcomes"))) >= 3,
            "Three outcomes are present.",
            "Provide at least three end outcomes.",
        ),
        _check(
            "actors",
            len(_string_list(submission.get("actors"))) >= 3,
            "The principal actors are present.",
            "Provide at least three actors.",
        ),
        _check(
            "systems",
            len(_string_list(submission.get("systems"))) >= 1,
            "External systems are identified.",
            "Provide at least one external system.",
        ),
        _check(
            "happy-path",
            len(_string_list(submission.get("happy_path"))) >= 5,
            "The happy path has enough detail.",
            "Provide at least five happy-path steps.",
        ),
        _check(
            "exceptions",
            len(_string_list(submission.get("exceptions"))) >= 3,
            "Exception paths are explicit.",
            "Provide at least three exception paths.",
        ),
        _check(
            "assumptions",
            len(_string_list(submission.get("assumptions"))) >= 2,
            "Assumptions are separated from facts.",
            "Provide at least two assumptions.",
        ),
        _check(
            "measures",
            len(_string_list(submission.get("measures"))) >= 2,
            "Measurable improvements are present.",
            "Provide at least two measurable improvements.",
        ),
    ]


def _node_ids(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    result: list[str] = []
    for item in value:
        if isinstance(item, str):
            result.append(item)
        elif isinstance(item, dict) and isinstance(item.get("id"), str):
            result.append(item["id"])
    return result


def _bpmn_skeleton(submission: dict[str, Any]) -> list[LabCheckRead]:
    key = submission.get("process_definition_key")
    participants = " ".join(_string_list(submission.get("participants")))
    lanes = " ".join(_string_list(submission.get("lanes")))
    nodes = _node_ids(submission.get("flow_nodes"))
    stable_nodes = (
        bool(nodes)
        and len(nodes) == len(set(nodes))
        and all(re.fullmatch(r"[a-z][a-z0-9_]*", node) for node in nodes)
    )
    return [
        _check(
            "definition-key",
            isinstance(key, str) and re.fullmatch(r"[a-z][a-z0-9-]*", key) is not None,
            "The process-definition key is stable kebab-case.",
            "Use a non-empty kebab-case process_definition_key.",
        ),
        _check(
            "participants",
            "organization" in participants and "vendor" in participants,
            "Organization and vendor are separate participants.",
            "Include organization and vendor participants.",
        ),
        _check(
            "lanes",
            all(role in lanes for role in ("requester", "manager", "finance")),
            "Requester, manager, and finance responsibilities are represented.",
            "Include requester, manager, and finance lanes.",
        ),
        _check(
            "flow-nodes",
            stable_nodes and len(nodes) >= 5,
            "Flow nodes have unique stable IDs.",
            "Provide at least five unique snake_case flow-node IDs.",
        ),
        _check(
            "sequence-flows",
            len(_node_ids(submission.get("sequence_flows"))) >= 4,
            "Internal sequence flow is connected.",
            "Provide at least four sequence flows with stable IDs.",
        ),
        _check(
            "message-flows",
            len(_node_ids(submission.get("message_flows"))) >= 1,
            "Vendor communication uses a message flow.",
            "Provide at least one message flow with a stable ID.",
        ),
    ]


def _structured_validator(spec: StructuredLabSpec) -> Validator:
    def validate(submission: dict[str, Any]) -> list[LabCheckRead]:
        concepts = " ".join(_string_list(submission.get("concepts")))
        application = submission.get("application")
        risk = submission.get("risk")
        verification = _string_list(submission.get("verification"))
        return [
            _check(
                "domain-concepts",
                all(expected in concepts for expected in spec.concepts),
                "The domain concepts are complete and semantically distinct.",
                "Include the four required Camunda 7 concepts for this lab.",
            ),
            _check(
                "scenario-application",
                isinstance(application, str) and len(application.strip()) >= 40,
                "The Smart Lab application is concrete.",
                "Explain the Smart Lab application in at least 40 characters.",
            ),
            _check(
                "explicit-risk",
                isinstance(risk, str) and len(risk.strip()) >= 20,
                "A meaningful semantic or operational risk is explicit.",
                "Describe a concrete risk in at least 20 characters.",
            ),
            _check(
                "observable-verification",
                len(verification) >= 2,
                "At least two reproducible verification checks are present.",
                "Provide at least two observable verification checks.",
            ),
        ]

    return validate


STRUCTURED_SPECS: dict[str, StructuredLabSpec] = {
    "gateway-routing-v1": StructuredLabSpec(
        ("exclusive", "inclusive", "default", "sequence flow"),
        "Route Smart Lab requests with mutually exclusive decisions, optional checks, and a default sequence flow.",
        "Overlapping conditions can select an unintended branch.",
    ),
    "gateway-deadlock-v1": StructuredLabSpec(
        ("parallel", "join", "token", "deadlock"),
        "Match Smart Lab split and join activation so every required token can reach the synchronization point.",
        "An incompatible join can wait forever and deadlock the instance.",
    ),
    "variable-scope-v1": StructuredLabSpec(
        ("process", "local", "mapping", "type"),
        "Keep request identity at process scope and map typed local worker data through a narrow boundary.",
        "Shadowed or mistyped variables can route the request incorrectly.",
    ),
    "expression-boundary-v1": StructuredLabSpec(
        ("juel", "feel", "null", "condition"),
        "Use JUEL-style BPMN conditions and FEEL unary tests with explicit null behavior in Smart Lab.",
        "Mixing expression languages can make decisions fail at runtime.",
    ),
    "task-assignment-v1": StructuredLabSpec(
        ("assignee", "candidate", "claim", "delegate"),
        "Let finance candidates claim Smart Lab work and delegate exceptional review under explicit ownership.",
        "Hard-coded ownership can leave tasks inaccessible after team changes.",
    ),
    "form-validation-v1": StructuredLabSpec(
        ("validation", "required", "timer", "escalation"),
        "Require authoritative decision fields and model a timer-based Smart Lab review escalation.",
        "Browser-only validation can be bypassed and persist invalid decisions.",
    ),
    "external-worker-v1": StructuredLabSpec(
        ("topic", "worker", "lock", "idempotency"),
        "A named Smart Lab worker locks the persistence topic and completes idempotent work with bounded retries.",
        "Lock expiry can cause duplicate side effects without idempotency.",
    ),
    "message-timeout-v1": StructuredLabSpec(
        ("message", "business key", "timer", "boundary"),
        "Correlate the Smart Lab vendor message by business key while a modeled boundary timer handles silence.",
        "Ambiguous correlation can deliver a vendor response to the wrong request.",
    ),
    "incident-runbook-v1": StructuredLabSpec(
        ("technical", "retries", "incident", "cockpit"),
        "Classify a Smart Lab technical failure, inspect exhausted retries in Cockpit, fix it, and verify progress.",
        "Retrying without fixing the cause can repeat damage and hide the incident.",
    ),
    "dmn-decision-v1": StructuredLabSpec(
        ("input", "hit policy", "feel", "business rule task"),
        "Evaluate Smart Lab inputs with FEEL rules and map the result through a Business Rule Task.",
        "Overlapping rules can violate the selected hit policy.",
    ),
    "rest-integration-v1": StructuredLabSpec(
        ("engine-rest", "typed", "timeout", "secret"),
        "Call fixed engine-rest resources with typed variables, bounded timeout, and environment-held secrets.",
        "A redirect or error log can leak a secret to an unintended location.",
    ),
    "production-test-plan-v1": StructuredLabSpec(
        ("happy path", "timeout", "version", "recovery"),
        "Test Smart Lab happy and timeout paths across a controlled process version with observable recovery evidence.",
        "Untested version changes can strand running instances during recovery.",
    ),
}


PROFILES: dict[str, ValidationProfile] = {
    "orientation-boundary-v1": ValidationProfile(
        validate=_orientation,
        hints=(
            "A token animation is evidence of simulation only; it is not an engine deployment.",
            "Put local scoring and visual behavior inside the academy; put engine-rest and web applications outside it.",
            "Like a flight simulator, the academy can show behavior without operating the real system.",
            "Use: token=simulation, gateway=both, Tasklist/Cockpit/REST correlation=live_camunda_7, quiz=simulation.",
        ),
    ),
    "process-discovery-v1": ValidationProfile(
        validate=_process_discovery,
        hints=(
            "Start by separating observed facts from desired future behavior.",
            "A usable boundary has one trigger and observable end outcomes.",
            "For an invoice process, received invoice is a trigger while paid, rejected, and cancelled are outcomes.",
            "Supply trigger; 3 outcomes; 3 actors; 1 system; 5 steps; 3 exceptions; 2 assumptions; and 2 measures.",
        ),
    ),
    "bpmn-skeleton-v1": ValidationProfile(
        validate=_bpmn_skeleton,
        hints=(
            "A lane stays inside one participant; communication between participants uses message flow.",
            "Keep organization responsibilities in lanes and model the vendor as a separate participant.",
            "A buyer and supplier use message flow, while tasks inside the buyer process use sequence flow.",
            "Use a kebab-case key, organization/vendor participants, requester/manager/finance lanes, 5 nodes, 4 sequence flows, and 1 message flow.",
        ),
    ),
}

for profile_id, specification in STRUCTURED_SPECS.items():
    concept_list = ", ".join(specification.concepts)
    PROFILES[profile_id] = ValidationProfile(
        validate=_structured_validator(specification),
        hints=(
            "Start with the four execution concepts named by the lesson and lab goal.",
            f"The required concept boundary is: {concept_list}.",
            "Tie each concept to Smart Lab state, ownership, data, or failure behavior.",
            (
                f"Use concepts {list(specification.concepts)!r}; application "
                f'"{specification.application}"; risk "{specification.risk}"; '
                "and two observable verification checks."
            ),
        ),
    )


def get_validation_profile(profile_id: str) -> ValidationProfile:
    """Return only a code-owned, allow-listed profile."""
    return PROFILES[profile_id]


def validation_profile_ids() -> frozenset[str]:
    return frozenset(PROFILES)


VI_CHECK_MESSAGES: dict[str, tuple[str, str]] = {
    "capability-boundary": (
        "Cả sáu capability dùng đúng operating boundary.",
        "Phân loại đủ sáu capability thành simulation, live_camunda_7 hoặc both.",
    ),
    "academy-components": (
        "Ranh giới của Python academy cục bộ đã rõ.",
        "Nêu Python và quiz hoặc simulation cục bộ là academy component.",
    ),
    "external-components": (
        "Các component Camunda 7 được quản lý riêng đã rõ.",
        "Nêu Process Engine và ít nhất Tasklist hoặc Cockpit là external component.",
    ),
    "disabled-message": (
        "Disabled message phủ nhận cả connection và deployment.",
        "Message phải gồm disabled, no connection và no deployment.",
    ),
    "trigger": ("Đã có trigger cụ thể.", "Cung cấp trigger không rỗng."),
    "outcomes": ("Đã có ba outcome.", "Cung cấp ít nhất ba end outcome."),
    "actors": ("Đã có các actor chính.", "Cung cấp ít nhất ba actor."),
    "systems": (
        "Đã xác định external system.",
        "Cung cấp ít nhất một external system.",
    ),
    "happy-path": (
        "Happy path có đủ chi tiết.",
        "Cung cấp ít nhất năm happy-path step.",
    ),
    "exceptions": ("Exception path đã rõ.", "Cung cấp ít nhất ba exception path."),
    "assumptions": (
        "Assumption đã được tách khỏi fact.",
        "Cung cấp ít nhất hai assumption.",
    ),
    "measures": (
        "Đã có cải tiến đo lường được.",
        "Cung cấp ít nhất hai measurable improvement.",
    ),
    "definition-key": (
        "Process-definition key là kebab-case ổn định.",
        "Dùng process_definition_key kebab-case không rỗng.",
    ),
    "participants": (
        "Organization và vendor là participant riêng.",
        "Thêm organization và vendor participant.",
    ),
    "lanes": (
        "Trách nhiệm requester, manager và finance đã được biểu diễn.",
        "Thêm lane requester, manager và finance.",
    ),
    "flow-nodes": (
        "Flow node có stable ID duy nhất.",
        "Cung cấp ít nhất năm flow-node ID snake_case duy nhất.",
    ),
    "sequence-flows": (
        "Internal Sequence Flow đã được nối.",
        "Cung cấp ít nhất bốn Sequence Flow có stable ID.",
    ),
    "message-flows": (
        "Giao tiếp vendor dùng Message Flow.",
        "Cung cấp ít nhất một Message Flow có stable ID.",
    ),
    "domain-concepts": (
        "Các domain concept đầy đủ và khác biệt về ngữ nghĩa.",
        "Thêm bốn Camunda 7 concept bắt buộc cho lab.",
    ),
    "scenario-application": (
        "Cách áp dụng vào Smart Lab đủ cụ thể.",
        "Giải thích cách áp dụng vào Smart Lab bằng ít nhất 40 ký tự.",
    ),
    "explicit-risk": (
        "Semantic hoặc operational risk có ý nghĩa đã rõ.",
        "Mô tả concrete risk bằng ít nhất 20 ký tự.",
    ),
    "observable-verification": (
        "Đã có ít nhất hai verification check tái lập được.",
        "Cung cấp ít nhất hai observable verification check.",
    ),
}

VI_PROFILE_HINTS: dict[str, tuple[str, str, str, str]] = {
    "orientation-boundary-v1": (
        "Token animation chỉ là evidence của simulation, không phải engine deployment.",
        "Đặt local scoring và visual behavior trong academy; đặt engine-rest cùng Camunda web app bên ngoài.",
        "Giống flight simulator, academy minh họa hành vi mà không vận hành hệ thống thật.",
        "Dùng token=simulation, gateway=both, Tasklist/Cockpit/REST correlation=live_camunda_7 và quiz=simulation.",
    ),
    "process-discovery-v1": (
        "Bắt đầu bằng cách tách observed fact khỏi desired future behavior.",
        "Ranh giới hữu ích có một trigger và các end outcome quan sát được.",
        "Với invoice process, received invoice là trigger; paid, rejected và cancelled là outcome.",
        "Cung cấp trigger; 3 outcome; 3 actor; 1 system; 5 step; 3 exception; 2 assumption và 2 measure.",
    ),
    "bpmn-skeleton-v1": (
        "Lane nằm trong một participant; giao tiếp giữa participant dùng Message Flow.",
        "Giữ trách nhiệm của organization trong lane và mô hình vendor là participant riêng.",
        "Buyer và supplier dùng Message Flow; task bên trong buyer process dùng Sequence Flow.",
        "Dùng kebab-case key, participant organization/vendor, lane requester/manager/finance, 5 node, 4 Sequence Flow và 1 Message Flow.",
    ),
}


def localize_lab_checks(checks: list[LabCheckRead], locale: str) -> list[LabCheckRead]:
    if locale != "vi":
        return checks
    return [
        LabCheckRead(
            id=check.id,
            passed=check.passed,
            message=(
                VI_CHECK_MESSAGES[check.id][0 if check.passed else 1]
                if check.id in VI_CHECK_MESSAGES
                else check.message
            ),
        )
        for check in checks
    ]


def localized_lab_hint(profile_id: str, hint_number: int, locale: str) -> str:
    profile = PROFILES[profile_id]
    if locale != "vi":
        return profile.hints[hint_number - 1]
    if profile_id in VI_PROFILE_HINTS:
        return VI_PROFILE_HINTS[profile_id][hint_number - 1]
    specification = STRUCTURED_SPECS[profile_id]
    concept_list = ", ".join(specification.concepts)
    hints = (
        "Bắt đầu với bốn execution concept được nêu trong lesson và lab goal.",
        f"Ranh giới concept bắt buộc là: {concept_list}.",
        "Gắn mỗi concept với state, ownership, data hoặc failure behavior của Smart Lab.",
        f"Dùng concepts {list(specification.concepts)!r}, application cụ thể, risk rõ ràng và hai observable verification check.",
    )
    return hints[hint_number - 1]


def valid_structured_submission(profile_id: str) -> dict[str, object]:
    """Return a deterministic smoke-test example for a structured lab profile."""
    specification = STRUCTURED_SPECS[profile_id]
    return {
        "concepts": list(specification.concepts),
        "application": specification.application,
        "risk": specification.risk,
        "verification": [
            "Assert the expected token, task, variable, or decision state.",
            "Repeat the exception path and verify its modeled outcome.",
        ],
    }
