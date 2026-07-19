"""Safe expression, DMN, workflow, incident, and playground tests."""

from fastapi import FastAPI

from tests.test_assessments import request


def test_bpmn_trainer_and_playground_are_explicit_simulation(test_app: FastAPI) -> None:
    elements = request(test_app, "GET", "/api/simulation/bpmn/elements")
    assert elements.status_code == 200
    assert elements.json()["mode"] == "simulation"
    assert len(elements.json()["elements"]) == 8

    page = request(test_app, "GET", "/playground")
    assert page.status_code == 200
    assert "Simulation Mode — không phải Camunda Process Engine" in page.text
    assert "Không có kết nối, deployment hay process instance thật" in page.text
    assert "Bộ luyện ký hiệu BPMN động" in page.text
    assert 'data-bpmn-workshop' in page.text
    assert 'data-workshop-validate' in page.text
    assert "BPMN Workshop: dựng blueprint quy trình" in page.text
    assert 'data-workflow-stage' in page.text
    assert 'data-workflow-step' in page.text
    assert 'data-workflow-play' in page.text
    assert 'data-workflow-pause' in page.text
    assert 'data-workflow-replay' in page.text
    assert "Diễn Pháp Đài" in page.text
    assert "/static/js/simulator.js" in page.text


def _workshop_payload() -> dict[str, object]:
    return {
        "locale": "vi",
        "nodes": [
            {"id": "start_1", "element_type": "start-event", "label": "Bắt đầu"},
            {
                "id": "review_1",
                "element_type": "user-task",
                "label": "Quản lý thẩm định",
                "lane": "manager",
            },
            {
                "id": "decision_1",
                "element_type": "exclusive-gateway",
                "label": "Được duyệt?",
            },
            {
                "id": "record_1",
                "element_type": "service-task",
                "label": "Ghi nhận kết quả",
                "lane": "system",
            },
            {
                "id": "approved_end",
                "element_type": "end-event",
                "label": "Đã duyệt",
            },
            {
                "id": "rejected_end",
                "element_type": "end-event",
                "label": "Từ chối",
            },
        ],
        "flows": [
            {"id": "flow_1", "source_id": "start_1", "target_id": "review_1"},
            {
                "id": "flow_2",
                "source_id": "review_1",
                "target_id": "decision_1",
            },
            {
                "id": "flow_3",
                "source_id": "decision_1",
                "target_id": "record_1",
                "condition": "approved == true",
            },
            {
                "id": "flow_4",
                "source_id": "record_1",
                "target_id": "approved_end",
            },
            {
                "id": "flow_5",
                "source_id": "decision_1",
                "target_id": "rejected_end",
                "condition": "approved == false",
            },
        ],
    }


def test_bpmn_workshop_validates_a_bounded_branching_blueprint(
    test_app: FastAPI,
) -> None:
    response = request(
        test_app,
        "POST",
        "/api/simulation/bpmn/workshop/validate",
        json=_workshop_payload(),
    )
    assert response.status_code == 200
    body = response.json()
    assert body["mode"] == "simulation"
    assert body["valid"] is True
    assert body["score"] == 100
    assert body["engine_instance_id"] is None
    assert all(check["passed"] for check in body["checks"])
    assert "không thực thi" in body["supported_scope"]


def test_bpmn_workshop_returns_actionable_gateway_and_reachability_checks(
    test_app: FastAPI,
) -> None:
    payload = _workshop_payload()
    payload["flows"] = [
        {"id": "flow_1", "source_id": "start_1", "target_id": "review_1"},
        {"id": "flow_2", "source_id": "review_1", "target_id": "decision_1"},
        {
            "id": "flow_3",
            "source_id": "decision_1",
            "target_id": "approved_end",
        },
    ]
    response = request(
        test_app,
        "POST",
        "/api/simulation/bpmn/workshop/validate",
        json=payload,
    )
    assert response.status_code == 200
    checks = {item["code"]: item for item in response.json()["checks"]}
    assert response.json()["valid"] is False
    assert checks["gateway_rules"]["passed"] is False
    assert checks["gateway_rules"]["related_ids"] == ["decision_1"]
    assert checks["connected"]["passed"] is False
    assert "record_1" in checks["reachability"]["related_ids"]


def test_bpmn_workshop_rejects_unknown_node_references(test_app: FastAPI) -> None:
    payload = _workshop_payload()
    flows = payload["flows"]
    assert isinstance(flows, list)
    flows[0]["source_id"] = "missing_start"
    response = request(
        test_app,
        "POST",
        "/api/simulation/bpmn/workshop/validate",
        json=payload,
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "invalid_simulation_input"
    assert response.json()["error"]["details"]["unknown_node_ids"] == [
        "missing_start"
    ]


def test_limited_juel_and_feel_conditions(test_app: FastAPI) -> None:
    juel = request(
        test_app,
        "POST",
        "/api/simulation/expressions/juel",
        json={
            "expression": "${amount > 1000 && approved == true}",
            "variables": {"amount": 1500, "approved": True},
        },
    )
    assert juel.status_code == 200
    assert juel.json()["result"] is True
    assert juel.json()["dialect"] == "limited-juel"

    feel = request(
        test_app,
        "POST",
        "/api/simulation/expressions/feel",
        json={
            "expression": 'amount > 1000 and risk = "LOW"',
            "variables": {"amount": 1500, "risk": "LOW"},
        },
    )
    assert feel.status_code == 200
    assert feel.json()["result"] is True
    assert "No contexts" in feel.json()["supported_scope"]


def test_expression_playground_rejects_code_and_unsupported_syntax(
    test_app: FastAPI,
) -> None:
    for expression in (
        "${__import__('os') == 'os'}",
        "${amount.__class__ == 'int'}",
        "${amount + 1 > 10}",
        "${missing == 1}",
    ):
        response = request(
            test_app,
            "POST",
            "/api/simulation/expressions/juel",
            json={"expression": expression, "variables": {"amount": 10}},
        )
        assert response.status_code == 422
        assert response.json()["error"]["code"] == "invalid_simulation_input"


def test_dmn_hit_policies_and_unary_tests(test_app: FastAPI) -> None:
    rules = [
        {
            "id": "auto-approve",
            "conditions": {"amount": "[0..1000]", "risk": "LOW"},
            "output": {"decision": "approve"},
        },
        {
            "id": "manager-review",
            "conditions": {"amount": "> 1000", "risk": "-"},
            "output": {"decision": "review"},
        },
    ]
    evaluated = request(
        test_app,
        "POST",
        "/api/simulation/dmn/evaluate",
        json={
            "inputs": {"amount": 1500, "risk": "LOW"},
            "rules": rules,
            "hit_policy": "FIRST",
        },
    )
    assert evaluated.status_code == 200
    assert evaluated.json()["matched_rule_ids"] == ["manager-review"]
    assert evaluated.json()["outputs"] == [{"decision": "review"}]

    conflict = request(
        test_app,
        "POST",
        "/api/simulation/dmn/evaluate",
        json={
            "inputs": {"amount": 500},
            "rules": [
                {"id": "one", "conditions": {"amount": "> 100"}, "output": {"x": 1}},
                {"id": "two", "conditions": {"amount": "> 200"}, "output": {"x": 2}},
            ],
            "hit_policy": "UNIQUE",
        },
    )
    assert conflict.status_code == 422
    assert conflict.json()["error"]["details"]["matched_rule_ids"] == ["one", "two"]


def _workflow(test_app: FastAPI, **overrides: object):
    payload: dict[str, object] = {
        "request_id": "REQ-001",
        "amount": 1500,
        "manager_approved": True,
        "finance_threshold": 1000,
        "finance_approved": True,
        "vendor_outcome": "message_received",
        "persistence_outcome": "success",
    }
    payload.update(overrides)
    return request(
        test_app, "POST", "/api/simulation/workflow/run", json=payload
    ).json()


def test_workflow_token_paths_never_claim_an_engine_instance(test_app: FastAPI) -> None:
    approved = _workflow(test_app)
    assert approved["status"] == "approved"
    assert approved["engine_instance_id"] is None
    assert "no Camunda 7 connection" in approved["notice"]
    assert approved["trace"][-1]["element_id"] == "end_approved"

    rejected = _workflow(test_app, manager_approved=False)
    assert rejected["status"] == "rejected"
    timeout = _workflow(test_app, vendor_outcome="timeout")
    assert timeout["status"] == "timed_out"
    incident = _workflow(test_app, persistence_outcome="technical_failure")
    assert incident["status"] == "incident"
    assert incident["trace"][-1]["state"] == "incident"


def test_incident_scenarios_separate_technical_and_business_paths(
    test_app: FastAPI,
) -> None:
    technical = request(
        test_app,
        "POST",
        "/api/simulation/incidents/run",
        json={"scenario": "failed_job", "action": "inspect"},
    )
    assert technical.json()["classification"] == "technical_incident"
    assert technical.json()["cockpit_visible"] is True

    business = request(
        test_app,
        "POST",
        "/api/simulation/incidents/run",
        json={"scenario": "bpmn_error", "action": "resolve"},
    )
    assert business.json()["classification"] == "business_outcome"
    assert business.json()["creates_incident"] is False
    assert (
        business.json()["action_result"] == "There is no technical incident to resolve."
    )
