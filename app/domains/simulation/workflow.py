"""Fixed Smart Lab Purchase token and incident learning scenarios."""

from app.domains.simulation.schemas import (
    IncidentSimulationRequest,
    IncidentSimulationResult,
    TokenStep,
    WorkflowSimulationRequest,
    WorkflowSimulationResult,
)

SIMULATION_NOTICE = "Local Simulation Mode only: no Camunda 7 connection, deployment, or process instance was created."


def _step(
    element_id: str,
    element_type: str,
    label: str,
    state: str = "completed",
) -> TokenStep:
    return TokenStep(
        element_id=element_id,
        element_type=element_type,
        label=label,
        state=state,  # type: ignore[arg-type]
    )


def simulate_purchase(payload: WorkflowSimulationRequest) -> WorkflowSimulationResult:
    """Run a fixed, deterministic token path through the teaching process."""
    trace = [
        _step("start_request_submitted", "start_event", "Request submitted"),
        _step("user_task_manager_approval", "user_task", "Manager approval", "waiting"),
        _step("user_task_manager_approval", "user_task", "Manager approval"),
        _step("gateway_manager_decision", "exclusive_gateway", "Manager approved?"),
    ]
    if not payload.manager_approved:
        trace.extend(
            [
                _step("task_notify_rejection", "service_task", "Notify rejection"),
                _step("end_rejected", "end_event", "Request rejected", "ended"),
            ]
        )
        return _result(payload, "rejected", trace)

    if payload.amount > payload.finance_threshold:
        trace.extend(
            [
                _step(
                    "gateway_finance_required", "exclusive_gateway", "Finance required?"
                ),
                _step(
                    "user_task_finance_approval",
                    "user_task",
                    "Finance approval",
                    "waiting",
                ),
                _step("user_task_finance_approval", "user_task", "Finance approval"),
                _step(
                    "gateway_finance_decision", "exclusive_gateway", "Finance approved?"
                ),
            ]
        )
        if not payload.finance_approved:
            trace.extend(
                [
                    _step("task_notify_rejection", "service_task", "Notify rejection"),
                    _step("end_rejected", "end_event", "Request rejected", "ended"),
                ]
            )
            return _result(payload, "rejected", trace)

    trace.extend(
        [
            _step(
                "event_wait_vendor",
                "intermediate_catch_event",
                "Wait for vendor",
                "waiting",
            ),
        ]
    )
    if payload.vendor_outcome == "timeout":
        trace.extend(
            [
                _step("timer_vendor_timeout", "timer_event", "Vendor response timeout"),
                _step(
                    "task_notify_timeout", "service_task", "Notify requester of timeout"
                ),
                _step("end_timed_out", "end_event", "Request timed out", "ended"),
            ]
        )
        return _result(payload, "timed_out", trace)

    trace.extend(
        [
            _step("message_vendor_quote", "message_event", "Vendor quote received"),
            _step(
                "external_task_persist_decision", "external_task", "Persist decision"
            ),
        ]
    )
    if payload.persistence_outcome == "technical_failure":
        trace.append(
            _step(
                "incident_persist_decision",
                "incident",
                "Retries exhausted while persisting decision",
                "incident",
            )
        )
        return _result(payload, "incident", trace)
    trace.extend(
        [
            _step("task_notify_approval", "service_task", "Notify approval"),
            _step("end_approved", "end_event", "Request approved", "ended"),
        ]
    )
    return _result(payload, "approved", trace)


def _result(
    payload: WorkflowSimulationRequest,
    status: str,
    trace: list[TokenStep],
) -> WorkflowSimulationResult:
    return WorkflowSimulationResult(
        status=status,  # type: ignore[arg-type]
        trace=trace,
        variables={
            "request_id": payload.request_id,
            "amount": payload.amount,
            "manager_approved": payload.manager_approved,
            "finance_threshold": payload.finance_threshold,
            "finance_approved": payload.finance_approved,
            "vendor_outcome": payload.vendor_outcome,
            "persistence_outcome": payload.persistence_outcome,
        },
        notice=SIMULATION_NOTICE,
    )


def simulate_incident(payload: IncidentSimulationRequest) -> IncidentSimulationResult:
    """Explain business outcomes versus technical incidents and operator actions."""
    technical = payload.scenario in {"failed_job", "external_task_retries_exhausted"}
    notes = {
        "failed_job": "A failed asynchronous job can create an incident after retries are exhausted; an operator investigates the cause in Cockpit.",
        "external_task_retries_exhausted": "An external task worker reports failure and decreasing retries; zero retries can create an incident.",
        "bpmn_error": "A modeled BPMN error follows a boundary event or event-subprocess path and is normally a business path, not a technical incident.",
        "business_rejection": "A manager rejection is an expected modeled outcome and should not be presented as an engine incident.",
    }
    actions = {
        "inspect": "The simulated evidence and retry state are shown without changing them.",
        "retry": (
            "A simulated retry is scheduled; the underlying cause must still be corrected."
            if technical
            else "Retry is not appropriate for this modeled business outcome."
        ),
        "resolve": (
            "The simulated incident is marked resolved after its cause is assumed fixed."
            if technical
            else "There is no technical incident to resolve."
        ),
    }
    return IncidentSimulationResult(
        scenario=payload.scenario,
        classification="technical_incident" if technical else "business_outcome",
        creates_incident=technical,
        cockpit_visible=technical,
        action_result=actions[payload.action],
        learning_note=notes[payload.scenario],
    )
