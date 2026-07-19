"""Deterministic checks for the bounded BPMN teaching workshop."""

from collections import Counter, defaultdict, deque

from app.domains.simulation.errors import SimulationInputError
from app.domains.simulation.schemas import (
    BpmnWorkshopCheck,
    BpmnWorkshopFlowInput,
    BpmnWorkshopRequest,
    BpmnWorkshopResult,
)

ACTIVITY_TYPES = {"user-task", "service-task"}
GATEWAY_TYPES = {"exclusive-gateway", "parallel-gateway"}

COPY = {
    "vi": {
        "start_event_pass": "Mô hình có đúng một Start Event.",
        "start_event_fail": "Hãy dùng đúng một Start Event làm điểm bắt đầu process.",
        "end_event_pass": "Mô hình có ít nhất một End Event.",
        "end_event_fail": "Hãy thêm ít nhất một End Event cho kết quả cuối đường đi.",
        "activity_pass": "Process có công việc thực tế dưới dạng Task.",
        "activity_fail": "Hãy thêm User Task hoặc Service Task; event và gateway không thực hiện công việc.",
        "unique_flows_pass": "Các Sequence Flow là duy nhất và không tự nối vào chính nó.",
        "unique_flows_fail": "Xóa Sequence Flow trùng lặp hoặc flow tự nối cùng một node.",
        "boundaries_pass": "Start Event không có flow vào và End Event không có flow ra.",
        "boundaries_fail": "Start Event không được có flow vào; End Event không được có flow ra.",
        "connected_pass": "Mọi node đều có kết nối vào/ra phù hợp với vai trò.",
        "connected_fail": "Một số node đang bị cô lập hoặc thiếu Sequence Flow vào/ra.",
        "gateway_rules_pass": "Các gateway có cấu trúc nhánh và điều kiện hợp lệ trong phạm vi workshop.",
        "gateway_rules_fail": "Exclusive Gateway cần ít nhất hai nhánh có condition hoặc một default; Parallel Gateway không dùng condition.",
        "reachability_pass": "Token mô phỏng có thể đi từ Start Event tới toàn bộ mô hình và một End Event.",
        "reachability_fail": "Có node không thể đi tới từ Start Event hoặc chưa có đường tới End Event.",
        "scope": "Kiểm định blueprint BPMN một process trong một pool; không phân tích BPMN XML, không thực thi và không deploy lên Camunda 7.",
        "duplicate_nodes": "ID node phải là duy nhất.",
        "duplicate_flows": "ID Sequence Flow phải là duy nhất.",
        "unknown_references": "Sequence Flow đang tham chiếu node không tồn tại.",
    },
    "en": {
        "start_event_pass": "The model has exactly one Start Event.",
        "start_event_fail": "Use exactly one Start Event as the process entry point.",
        "end_event_pass": "The model has at least one End Event.",
        "end_event_fail": "Add at least one End Event for a final path outcome.",
        "activity_pass": "The process contains real work represented by a Task.",
        "activity_fail": "Add a User Task or Service Task; events and gateways do not perform work.",
        "unique_flows_pass": "Sequence Flows are unique and do not connect a node to itself.",
        "unique_flows_fail": "Remove duplicate Sequence Flows or a flow that connects a node to itself.",
        "boundaries_pass": "The Start Event has no incoming flow and End Events have no outgoing flow.",
        "boundaries_fail": "A Start Event cannot have incoming flow and an End Event cannot have outgoing flow.",
        "connected_pass": "Every node has incoming and outgoing connections appropriate to its role.",
        "connected_fail": "Some nodes are isolated or missing a required incoming or outgoing Sequence Flow.",
        "gateway_rules_pass": "Gateways have valid branches and conditions within the workshop scope.",
        "gateway_rules_fail": "An Exclusive Gateway needs at least two conditioned or default branches; a Parallel Gateway cannot use conditions.",
        "reachability_pass": "A simulated token can travel from the Start Event through the model to an End Event.",
        "reachability_fail": "Some nodes are unreachable from the Start Event or no End Event can be reached.",
        "scope": "Validates a single-pool BPMN process blueprint; it does not parse BPMN XML, execute a process, or deploy to Camunda 7.",
        "duplicate_nodes": "Node IDs must be unique.",
        "duplicate_flows": "Sequence Flow IDs must be unique.",
        "unknown_references": "A Sequence Flow references a node that does not exist.",
    },
}


def _duplicates(values: list[str]) -> list[str]:
    return sorted(value for value, count in Counter(values).items() if count > 1)


def _check(
    *,
    code: str,
    passed: bool,
    messages: dict[str, str],
    related_ids: list[str] | None = None,
) -> BpmnWorkshopCheck:
    return BpmnWorkshopCheck(
        code=code,
        passed=passed,
        severity="error",
        message=messages[f"{code}_{'pass' if passed else 'fail'}"],
        related_ids=related_ids or [],
    )


def _validate_identifiers(payload: BpmnWorkshopRequest) -> None:
    messages = COPY[payload.locale]
    duplicate_nodes = _duplicates([node.id for node in payload.nodes])
    if duplicate_nodes:
        raise SimulationInputError(
            messages["duplicate_nodes"],
            {"duplicate_node_ids": duplicate_nodes},
        )
    duplicate_flows = _duplicates([flow.id for flow in payload.flows])
    if duplicate_flows:
        raise SimulationInputError(
            messages["duplicate_flows"],
            {"duplicate_flow_ids": duplicate_flows},
        )
    node_ids = {node.id for node in payload.nodes}
    unknown_ids = sorted(
        {
            node_id
            for flow in payload.flows
            for node_id in (flow.source_id, flow.target_id)
            if node_id not in node_ids
        }
    )
    if unknown_ids:
        raise SimulationInputError(
            messages["unknown_references"],
            {"unknown_node_ids": unknown_ids},
        )


def _gateway_issues(
    payload: BpmnWorkshopRequest,
    incoming: dict[str, list[BpmnWorkshopFlowInput]],
    outgoing: dict[str, list[BpmnWorkshopFlowInput]],
) -> list[str]:
    issues: list[str] = []
    for node in payload.nodes:
        if node.element_type not in GATEWAY_TYPES:
            continue
        node_incoming = incoming[node.id]
        node_outgoing = outgoing[node.id]
        if node.element_type == "exclusive-gateway":
            defaults = sum(flow.is_default for flow in node_outgoing)
            has_conditions = all(
                flow.condition.strip() or flow.is_default for flow in node_outgoing
            )
            if len(node_outgoing) < 2 or defaults > 1 or not has_conditions:
                issues.append(node.id)
        else:
            is_split_or_join = len(node_outgoing) >= 2 or len(node_incoming) >= 2
            has_condition = any(
                flow.condition.strip() or flow.is_default for flow in node_outgoing
            )
            if not is_split_or_join or has_condition:
                issues.append(node.id)
    return issues


def _reachable_nodes(start_id: str, outgoing: dict[str, list[BpmnWorkshopFlowInput]]) -> set[str]:
    reached = {start_id}
    queue = deque([start_id])
    while queue:
        current = queue.popleft()
        for flow in outgoing[current]:
            if flow.target_id in reached:
                continue
            reached.add(flow.target_id)
            queue.append(flow.target_id)
    return reached


def validate_bpmn_workshop(payload: BpmnWorkshopRequest) -> BpmnWorkshopResult:
    """Validate one bounded process blueprint without parsing or executing BPMN."""
    _validate_identifiers(payload)
    messages = COPY[payload.locale]
    incoming: dict[str, list[BpmnWorkshopFlowInput]] = defaultdict(list)
    outgoing: dict[str, list[BpmnWorkshopFlowInput]] = defaultdict(list)
    for flow in payload.flows:
        outgoing[flow.source_id].append(flow)
        incoming[flow.target_id].append(flow)

    starts = [node for node in payload.nodes if node.element_type == "start-event"]
    ends = [node for node in payload.nodes if node.element_type == "end-event"]
    activities = [node for node in payload.nodes if node.element_type in ACTIVITY_TYPES]
    duplicate_edges = _duplicates(
        [f"{flow.source_id}->{flow.target_id}" for flow in payload.flows]
    )
    self_flows = [flow.id for flow in payload.flows if flow.source_id == flow.target_id]
    boundary_issues = [node.id for node in starts if incoming[node.id]] + [
        node.id for node in ends if outgoing[node.id]
    ]
    connected_issues = [
        node.id
        for node in payload.nodes
        if (node.element_type != "start-event" and not incoming[node.id])
        or (node.element_type != "end-event" and not outgoing[node.id])
    ]
    gateway_issues = _gateway_issues(payload, incoming, outgoing)

    reached: set[str] = set()
    if len(starts) == 1:
        reached = _reachable_nodes(starts[0].id, outgoing)
    unreachable = sorted(node.id for node in payload.nodes if node.id not in reached)
    reachable_end = any(node.id in reached for node in ends)
    reachability_passed = len(starts) == 1 and not unreachable and reachable_end

    checks = [
        _check(
            code="start_event",
            passed=len(starts) == 1,
            messages=messages,
            related_ids=[node.id for node in starts],
        ),
        _check(
            code="end_event",
            passed=bool(ends),
            messages=messages,
            related_ids=[node.id for node in ends],
        ),
        _check(
            code="activity",
            passed=bool(activities),
            messages=messages,
            related_ids=[node.id for node in activities],
        ),
        _check(
            code="unique_flows",
            passed=not duplicate_edges and not self_flows,
            messages=messages,
            related_ids=duplicate_edges + self_flows,
        ),
        _check(
            code="boundaries",
            passed=not boundary_issues,
            messages=messages,
            related_ids=boundary_issues,
        ),
        _check(
            code="connected",
            passed=not connected_issues,
            messages=messages,
            related_ids=connected_issues,
        ),
        _check(
            code="gateway_rules",
            passed=not gateway_issues,
            messages=messages,
            related_ids=gateway_issues,
        ),
        _check(
            code="reachability",
            passed=reachability_passed,
            messages=messages,
            related_ids=unreachable,
        ),
    ]
    passed_count = sum(check.passed for check in checks)
    return BpmnWorkshopResult(
        valid=passed_count == len(checks),
        score=round(passed_count / len(checks) * 100),
        checks=checks,
        node_count=len(payload.nodes),
        flow_count=len(payload.flows),
        supported_scope=messages["scope"],
    )
