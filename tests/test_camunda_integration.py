"""Disabled-by-default and transport-mapped Camunda 7 adapter tests."""

import json
from dataclasses import replace
from typing import TypedDict

from fastapi import FastAPI

from app.api.routes.camunda import get_camunda_client
from app.core.config import get_settings
from app.integrations.camunda.client import (
    CamundaClient,
    HttpResult,
    TransportFailure,
)
from tests.test_assessments import request


class RecordedCall(TypedDict):
    method: str
    url: str
    headers: dict[str, str]
    body: bytes | None
    timeout: float


class RecordingTransport:
    def __init__(self, *responses: HttpResult | Exception) -> None:
        self.responses = list(responses)
        self.calls: list[RecordedCall] = []

    def request(
        self,
        *,
        method: str,
        url: str,
        headers: dict[str, str],
        body: bytes | None,
        timeout: float,
    ) -> HttpResult:
        self.calls.append(
            {
                "method": method,
                "url": url,
                "headers": headers,
                "body": body,
                "timeout": timeout,
            }
        )
        response = self.responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return response


def _json_result(status: int, payload: object) -> HttpResult:
    return HttpResult(status, json.dumps(payload).encode())


def _client(
    test_app: FastAPI,
    transport: RecordingTransport,
    *,
    enabled: bool = True,
    auth_mode: str = "none",
    username: str = "",
    password: str = "",
) -> CamundaClient:
    settings = replace(
        get_settings(),
        camunda_7_enabled=enabled,
        camunda_7_rest_url="http://localhost:8080/engine-rest",
        camunda_7_auth_mode=auth_mode,
        camunda_7_username=username,
        camunda_7_password=password,
        camunda_7_timeout_seconds=2.5,
    )
    client = CamundaClient(settings, transport)
    test_app.dependency_overrides[get_camunda_client] = lambda: client
    return client


def test_disabled_health_is_explicit_and_live_mutation_is_blocked(
    test_app: FastAPI,
) -> None:
    transport = RecordingTransport()
    _client(test_app, transport, enabled=False)

    health = request(test_app, "GET", "/api/camunda/health")
    assert health.status_code == 200
    assert health.json()["status"] == "disabled"
    assert health.json()["connection_made"] is False
    assert health.json()["simulation_available"] is True
    assert health.json()["setup_documentation"] == "docs/operations/LOCAL_SETUP.md"
    assert "no deployment occurred" in health.json()["message"]

    blocked = request(
        test_app,
        "POST",
        "/api/camunda/process-instances",
        json={"process_definition_key": "purchase-approval"},
    )
    assert blocked.status_code == 503
    assert blocked.json()["error"]["code"] == "camunda_disabled"
    assert transport.calls == []


def test_health_uses_configured_url_and_basic_auth_without_exposing_secret(
    test_app: FastAPI,
) -> None:
    secret = "integration-password"
    transport = RecordingTransport(_json_result(200, [{"name": "default"}]))
    _client(
        test_app,
        transport,
        auth_mode="basic",
        username="academy",
        password=secret,
    )

    response = request(test_app, "GET", "/api/camunda/health")
    assert response.status_code == 200
    assert response.json()["status"] == "connected"
    assert response.json()["engine_names"] == ["default"]
    assert secret not in response.text
    call = transport.calls[0]
    assert call["url"] == "http://localhost:8080/engine-rest/engine"
    assert call["headers"]["Authorization"].startswith("Basic ")
    assert call["timeout"] == 2.5


def test_deployment_validates_bpmn_and_builds_bounded_multipart(
    test_app: FastAPI,
) -> None:
    transport = RecordingTransport(
        _json_result(
            200,
            {
                "id": "deployment-1",
                "name": "academy-deployment",
                "deployedProcessDefinitions": {},
            },
        )
    )
    _client(test_app, transport)
    bpmn_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<definitions xmlns="http://www.omg.org/spec/BPMN/20100524/MODEL">'
        '<process id="purchase-approval" isExecutable="true" />'
        "</definitions>"
    )
    response = request(
        test_app,
        "POST",
        "/api/camunda/deployments",
        json={
            "deployment_name": "academy-deployment",
            "resource_name": "purchase-approval.bpmn",
            "bpmn_xml": bpmn_xml,
        },
    )
    assert response.status_code == 200
    assert response.json()["operation"] == "deployment"
    call = transport.calls[0]
    assert call["url"].endswith("/deployment/create")
    assert call["headers"]["Content-Type"].startswith("multipart/form-data;")
    assert call["body"] is not None
    assert b'name="deployment-name"' in call["body"]
    assert b'filename="purchase-approval.bpmn"' in call["body"]
    assert b'<process id="purchase-approval"' in call["body"]

    unsafe = request(
        test_app,
        "POST",
        "/api/camunda/deployments",
        json={
            "deployment_name": "unsafe",
            "resource_name": "unsafe.bpmn",
            "bpmn_xml": (
                '<!DOCTYPE definitions [<!ENTITY xxe SYSTEM "file:///secret">]>'
                '<definitions xmlns="http://www.omg.org/spec/BPMN/20100524/MODEL">'
                '<process id="unsafe-process" /></definitions>'
            ),
        },
    )
    assert unsafe.status_code == 422
    assert unsafe.json()["error"]["code"] == "invalid_camunda_resource"
    assert len(transport.calls) == 1


def test_live_operations_map_to_camunda_7_rest_payloads(test_app: FastAPI) -> None:
    transport = RecordingTransport(
        _json_result(
            200,
            {
                "id": "instance-1",
                "definitionId": "purchase-approval:1:definition",
            },
        ),
        _json_result(200, [{"resultType": "Execution"}]),
        _json_result(200, [{"id": "task-1", "topicName": "persist-request"}]),
        HttpResult(204, b""),
        HttpResult(204, b""),
        HttpResult(204, b""),
    )
    _client(test_app, transport)
    variable = {"amount": {"value": 1250, "type": "Integer"}}

    started = request(
        test_app,
        "POST",
        "/api/camunda/process-instances",
        json={
            "process_definition_key": "purchase-approval",
            "business_key": "REQ-001",
            "variables": variable,
        },
    )
    assert started.json()["data"]["id"] == "instance-1"

    correlated = request(
        test_app,
        "POST",
        "/api/camunda/messages",
        json={
            "message_name": "vendor-response",
            "business_key": "REQ-001",
            "process_variables": {"received": {"value": True, "type": "Boolean"}},
        },
    )
    assert correlated.json()["operation"] == "message_correlation"

    fetched = request(
        test_app,
        "POST",
        "/api/camunda/external-tasks/fetch-and-lock",
        json={
            "worker_id": "academy_worker",
            "max_tasks": 2,
            "topics": [
                {
                    "topic_name": "persist-request",
                    "lock_duration": 10_000,
                    "variables": ["amount"],
                }
            ],
        },
    )
    assert fetched.json()["data"][0]["id"] == "task-1"

    base = "/api/camunda/external-tasks/task-1"
    complete = request(
        test_app,
        "POST",
        f"{base}/complete",
        json={"worker_id": "academy_worker", "variables": variable},
    )
    assert complete.json()["status"] == "completed"
    bpmn_error = request(
        test_app,
        "POST",
        f"{base}/bpmn-error",
        json={
            "worker_id": "academy_worker",
            "error_code": "purchase-rejected",
        },
    )
    assert bpmn_error.json()["operation"] == "external_task_bpmn_error"
    failure = request(
        test_app,
        "POST",
        f"{base}/failure",
        json={
            "worker_id": "academy_worker",
            "error_message": "temporary persistence failure",
            "retries": 2,
            "retry_timeout": 30_000,
        },
    )
    assert failure.json()["operation"] == "external_task_failure"

    assert [call["url"].rsplit("/engine-rest/", 1)[1] for call in transport.calls] == [
        "process-definition/key/purchase-approval/start",
        "message",
        "external-task/fetchAndLock",
        "external-task/task-1/complete",
        "external-task/task-1/bpmnError",
        "external-task/task-1/failure",
    ]
    start_payload = json.loads(transport.calls[0]["body"] or b"{}")
    assert start_payload["businessKey"] == "REQ-001"
    assert start_payload["variables"]["amount"] == {
        "value": 1250,
        "type": "Integer",
    }


def test_upstream_and_connection_failures_are_safe_and_never_fake_success(
    test_app: FastAPI,
) -> None:
    secret = "do-not-leak-this"
    upstream = RecordingTransport(HttpResult(500, f'{{"message":"{secret}"}}'.encode()))
    _client(test_app, upstream, auth_mode="basic", username="user", password=secret)
    rejected = request(
        test_app,
        "POST",
        "/api/camunda/process-instances",
        json={"process_definition_key": "purchase-approval"},
    )
    assert rejected.status_code == 502
    assert rejected.json()["error"]["code"] == "camunda_upstream_error"
    assert rejected.json()["error"]["details"]["upstream_status"] == 500
    assert secret not in rejected.text

    failed = RecordingTransport(TransportFailure())
    _client(test_app, failed)
    health = request(test_app, "GET", "/api/camunda/health")
    assert health.status_code == 200
    assert health.json()["status"] == "error"
    assert health.json()["connection_made"] is False
    assert "Connected" not in health.json()["message"]


def test_object_variables_and_extra_fields_are_rejected_before_transport(
    test_app: FastAPI,
) -> None:
    transport = RecordingTransport()
    _client(test_app, transport)
    response = request(
        test_app,
        "POST",
        "/api/camunda/process-instances",
        json={
            "process_definition_key": "purchase-approval",
            "variables": {
                "payload": {
                    "value": "serialized-java-object",
                    "type": "Object",
                }
            },
            "unexpected": True,
        },
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "request_validation_error"
    assert transport.calls == []
