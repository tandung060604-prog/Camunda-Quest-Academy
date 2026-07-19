"""Small, bounded Camunda 7 REST client using only the Python standard library."""

import json
import re
from base64 import b64encode
from dataclasses import dataclass
from http.client import HTTPResponse
from typing import Protocol
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from uuid import uuid4
from xml.etree import ElementTree

from app.core.config import Settings
from app.core.errors import AppError
from app.integrations.camunda.errors import (
    SETUP_DOCUMENTATION,
    CamundaConfigurationError,
    CamundaConnectionError,
    CamundaDisabledError,
    CamundaResponseError,
    CamundaUpstreamError,
    InvalidCamundaResourceError,
)
from app.integrations.camunda.schemas import (
    CamundaHealthRead,
    CamundaOperationRead,
    CorrelateMessageRequest,
    DeploymentCreateRequest,
    ExternalTaskBpmnErrorRequest,
    ExternalTaskCompleteRequest,
    ExternalTaskFailureRequest,
    FetchExternalTasksRequest,
    StartProcessRequest,
    Variables,
)

MAX_RESPONSE_BYTES = 2_000_000
MAX_DEPLOYMENT_BYTES = 1_000_000
_PROCESS_KEY = re.compile(r"^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$")
_UNSAFE_XML = re.compile(rb"<!\s*(?:DOCTYPE|ENTITY)\b", re.IGNORECASE)


@dataclass(frozen=True, slots=True)
class HttpResult:
    status_code: int
    body: bytes


class TransportFailure(Exception):
    """Credential-safe marker for a network failure."""


class CamundaTransport(Protocol):
    def request(
        self,
        *,
        method: str,
        url: str,
        headers: dict[str, str],
        body: bytes | None,
        timeout: float,
    ) -> HttpResult: ...


class _NoRedirectHandler(HTTPRedirectHandler):
    def redirect_request(  # type: ignore[override]
        self,
        req: Request,
        fp: HTTPResponse,
        code: int,
        msg: str,
        headers: object,
        newurl: str,
    ) -> None:
        return None


class StdlibCamundaTransport:
    """urllib transport that never follows an upstream redirect."""

    def __init__(self) -> None:
        self.opener = build_opener(_NoRedirectHandler())

    def request(
        self,
        *,
        method: str,
        url: str,
        headers: dict[str, str],
        body: bytes | None,
        timeout: float,
    ) -> HttpResult:
        request = Request(url, data=body, headers=headers, method=method)  # noqa: S310
        try:
            with self.opener.open(request, timeout=timeout) as response:  # noqa: S310
                return HttpResult(
                    status_code=response.status,
                    body=_bounded_read(response),
                )
        except HTTPError as error:
            return HttpResult(status_code=error.code, body=_bounded_read(error))
        except (OSError, TimeoutError, URLError) as error:
            raise TransportFailure from error


def _bounded_read(response: object) -> bytes:
    read = getattr(response, "read", None)
    if not callable(read):
        raise TransportFailure
    body = bytes(read(MAX_RESPONSE_BYTES + 1))
    if len(body) > MAX_RESPONSE_BYTES:
        raise TransportFailure
    return body


def _variable_payload(variables: Variables) -> dict[str, object]:
    payload: dict[str, object] = {}
    for name, variable in variables.items():
        item: dict[str, object] = {"value": variable.value}
        if variable.type is not None:
            item["type"] = variable.type
        if variable.value_info is not None:
            item["valueInfo"] = {
                "transient": variable.value_info.transient,
            }
        payload[name] = item
    return payload


def _multipart_deployment(request: DeploymentCreateRequest) -> tuple[bytes, str]:
    boundary = f"----CamundaQuest{uuid4().hex}"
    line = b"\r\n"
    parts: list[bytes] = []

    def add_text(name: str, value: str) -> None:
        parts.extend(
            [
                f"--{boundary}".encode(),
                f'Content-Disposition: form-data; name="{name}"'.encode(),
                b"",
                value.encode("utf-8"),
            ]
        )

    add_text("deployment-name", request.deployment_name)
    add_text(
        "enable-duplicate-filtering",
        str(request.enable_duplicate_filtering).lower(),
    )
    add_text("deploy-changed-only", str(request.deploy_changed_only).lower())
    parts.extend(
        [
            f"--{boundary}".encode(),
            (
                'Content-Disposition: form-data; name="data"; '
                f'filename="{request.resource_name}"'
            ).encode(),
            b"Content-Type: application/xml",
            b"",
            request.bpmn_xml.encode("utf-8"),
            f"--{boundary}--".encode(),
            b"",
        ]
    )
    return line.join(parts), f"multipart/form-data; boundary={boundary}"


def _validate_bpmn(request: DeploymentCreateRequest) -> None:
    if "\r" in request.deployment_name or "\n" in request.deployment_name:
        raise InvalidCamundaResourceError("deployment name contains a line break")
    encoded = request.bpmn_xml.encode("utf-8")
    if len(encoded) > MAX_DEPLOYMENT_BYTES:
        raise InvalidCamundaResourceError("resource exceeds the 1,000,000-byte limit")
    if _UNSAFE_XML.search(encoded):
        raise InvalidCamundaResourceError(
            "DOCTYPE and ENTITY declarations are forbidden"
        )
    try:
        root = ElementTree.fromstring(encoded)
    except ElementTree.ParseError as error:
        raise InvalidCamundaResourceError("resource is not well-formed XML") from error
    if root.tag.rsplit("}", 1)[-1] != "definitions":
        raise InvalidCamundaResourceError("root element must be BPMN definitions")
    process_ids = [
        element.attrib.get("id", "")
        for element in root.iter()
        if element.tag.rsplit("}", 1)[-1] == "process"
    ]
    if not process_ids:
        raise InvalidCamundaResourceError("resource must define at least one process")
    if len(process_ids) > 20:
        raise InvalidCamundaResourceError("resource defines more than 20 processes")
    if any(not _PROCESS_KEY.fullmatch(process_id) for process_id in process_ids):
        raise InvalidCamundaResourceError(
            "process IDs must be unique kebab-case definition keys"
        )
    if len(process_ids) != len(set(process_ids)):
        raise InvalidCamundaResourceError("process IDs must be unique")


class CamundaClient:
    def __init__(
        self,
        settings: Settings,
        transport: CamundaTransport | None = None,
    ) -> None:
        self.settings = settings
        self.transport = transport or StdlibCamundaTransport()

    def health(self) -> CamundaHealthRead:
        if not self.settings.camunda_7_enabled:
            return CamundaHealthRead(
                status="disabled",
                message=(
                    "Live Camunda 7 is disabled. Simulation remains available; "
                    "no connection was made and no deployment occurred."
                ),
                connection_made=False,
                setup_documentation=SETUP_DOCUMENTATION,
            )
        try:
            response = self._request_json("GET", "engine", expected={200})
            if not isinstance(response, list) or any(
                not isinstance(item, dict) or not isinstance(item.get("name"), str)
                for item in response
            ):
                raise CamundaResponseError
            return CamundaHealthRead(
                status="connected",
                engine_names=[str(item["name"]) for item in response],
                message="Connected to the configured Camunda 7 REST endpoint.",
                connection_made=True,
                setup_documentation=SETUP_DOCUMENTATION,
            )
        except AppError as error:
            return CamundaHealthRead(
                status="error",
                message=error.message,
                connection_made=not isinstance(
                    error,
                    (CamundaConfigurationError, CamundaConnectionError),
                ),
                setup_documentation=SETUP_DOCUMENTATION,
            )

    def deploy(self, request: DeploymentCreateRequest) -> CamundaOperationRead:
        self._ensure_enabled()
        _validate_bpmn(request)
        body, content_type = _multipart_deployment(request)
        response = self._request_json(
            "POST",
            "deployment/create",
            expected={200},
            body=body,
            content_type=content_type,
        )
        return self._operation("deployment", response)

    def start_process(self, request: StartProcessRequest) -> CamundaOperationRead:
        payload: dict[str, object] = {"variables": _variable_payload(request.variables)}
        if request.business_key is not None:
            payload["businessKey"] = request.business_key
        key = quote(request.process_definition_key, safe="")
        response = self._request_json(
            "POST",
            f"process-definition/key/{key}/start",
            expected={200},
            payload=payload,
        )
        return self._operation("process_start", response)

    def correlate_message(
        self, request: CorrelateMessageRequest
    ) -> CamundaOperationRead:
        payload: dict[str, object] = {
            "messageName": request.message_name,
            "all": request.correlate_all,
            "resultEnabled": True,
            "correlationKeys": _variable_payload(request.correlation_variables),
            "processVariables": _variable_payload(request.process_variables),
        }
        if request.business_key is not None:
            payload["businessKey"] = request.business_key
        if request.process_instance_id is not None:
            payload["processInstanceId"] = request.process_instance_id
        response = self._request_json(
            "POST", "message", expected={200}, payload=payload
        )
        return self._operation("message_correlation", response)

    def fetch_external_tasks(
        self, request: FetchExternalTasksRequest
    ) -> CamundaOperationRead:
        payload: dict[str, object] = {
            "workerId": request.worker_id,
            "maxTasks": request.max_tasks,
            "usePriority": request.use_priority,
            "topics": [
                {
                    "topicName": topic.topic_name,
                    "lockDuration": topic.lock_duration,
                    "variables": topic.variables,
                }
                for topic in request.topics
            ],
        }
        response = self._request_json(
            "POST", "external-task/fetchAndLock", expected={200}, payload=payload
        )
        return self._operation("external_task_fetch", response)

    def complete_external_task(
        self, external_task_id: str, request: ExternalTaskCompleteRequest
    ) -> CamundaOperationRead:
        payload: dict[str, object] = {
            "workerId": request.worker_id,
            "variables": _variable_payload(request.variables),
            "localVariables": _variable_payload(request.local_variables),
        }
        response = self._external_task_request(external_task_id, "complete", payload)
        return self._operation("external_task_complete", response)

    def report_bpmn_error(
        self, external_task_id: str, request: ExternalTaskBpmnErrorRequest
    ) -> CamundaOperationRead:
        payload: dict[str, object] = {
            "workerId": request.worker_id,
            "errorCode": request.error_code,
            "variables": _variable_payload(request.variables),
        }
        if request.error_message is not None:
            payload["errorMessage"] = request.error_message
        response = self._external_task_request(external_task_id, "bpmnError", payload)
        return self._operation("external_task_bpmn_error", response)

    def report_failure(
        self, external_task_id: str, request: ExternalTaskFailureRequest
    ) -> CamundaOperationRead:
        payload: dict[str, object] = {
            "workerId": request.worker_id,
            "errorMessage": request.error_message,
            "retries": request.retries,
            "retryTimeout": request.retry_timeout,
            "variables": _variable_payload(request.variables),
            "localVariables": _variable_payload(request.local_variables),
        }
        if request.error_details is not None:
            payload["errorDetails"] = request.error_details
        response = self._external_task_request(external_task_id, "failure", payload)
        return self._operation("external_task_failure", response)

    def _external_task_request(
        self, external_task_id: str, action: str, payload: dict[str, object]
    ) -> object:
        if not external_task_id or len(external_task_id) > 128:
            raise CamundaConfigurationError("external task ID is invalid")
        task_id = quote(external_task_id, safe="")
        return self._request_json(
            "POST",
            f"external-task/{task_id}/{action}",
            expected={204},
            payload=payload,
        )

    def _operation(self, operation: str, data: object) -> CamundaOperationRead:
        return CamundaOperationRead(operation=operation, data=data)  # type: ignore[arg-type]

    def _ensure_enabled(self) -> None:
        if not self.settings.camunda_7_enabled:
            raise CamundaDisabledError

    def _base_url(self) -> str:
        self._ensure_enabled()
        value = self.settings.camunda_7_rest_url
        parsed = urlsplit(value)
        if (
            parsed.scheme not in {"http", "https"}
            or not parsed.hostname
            or parsed.username is not None
            or parsed.password is not None
            or parsed.query
            or parsed.fragment
        ):
            raise CamundaConfigurationError(
                "REST URL must be an http(s) base URL without credentials, query, or fragment"
            )
        if self.settings.camunda_7_auth_mode not in {"none", "basic"}:
            raise CamundaConfigurationError("auth mode must be none or basic")
        if self.settings.camunda_7_auth_mode == "basic" and (
            not self.settings.camunda_7_username or not self.settings.camunda_7_password
        ):
            raise CamundaConfigurationError(
                "basic auth requires both username and password"
            )
        return value.rstrip("/")

    def _headers(self, content_type: str | None) -> dict[str, str]:
        headers = {"Accept": "application/json"}
        if content_type is not None:
            headers["Content-Type"] = content_type
        if self.settings.camunda_7_auth_mode == "basic":
            credential = (
                f"{self.settings.camunda_7_username}:{self.settings.camunda_7_password}"
            ).encode("utf-8")
            headers["Authorization"] = f"Basic {b64encode(credential).decode('ascii')}"
        return headers

    def _request_json(
        self,
        method: str,
        path: str,
        *,
        expected: set[int],
        payload: dict[str, object] | None = None,
        body: bytes | None = None,
        content_type: str | None = None,
    ) -> object:
        base_url = self._base_url()
        if payload is not None:
            body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
            content_type = "application/json"
        try:
            response = self.transport.request(
                method=method,
                url=f"{base_url}/{path}",
                headers=self._headers(content_type),
                body=body,
                timeout=self.settings.camunda_7_timeout_seconds,
            )
        except TransportFailure as error:
            raise CamundaConnectionError from error
        if response.status_code not in expected:
            raise CamundaUpstreamError(response.status_code)
        if not response.body:
            return None
        try:
            return json.loads(response.body)
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise CamundaResponseError from error
