"""Thin JSON routes for the optional Camunda 7 REST adapter."""

from typing import Annotated

from fastapi import APIRouter, Depends, Path

from app.core.config import Settings, get_settings
from app.integrations.camunda.client import CamundaClient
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
)

router = APIRouter(prefix="/api/camunda", tags=["optional Camunda 7"])
SettingsDependency = Annotated[Settings, Depends(get_settings)]
ExternalTaskId = Annotated[str, Path(min_length=1, max_length=128)]


def get_camunda_client(settings: SettingsDependency) -> CamundaClient:
    return CamundaClient(settings)


ClientDependency = Annotated[CamundaClient, Depends(get_camunda_client)]


@router.get("/health", response_model=CamundaHealthRead)
def camunda_health(client: ClientDependency) -> CamundaHealthRead:
    return client.health()


@router.post("/deployments", response_model=CamundaOperationRead)
def create_deployment(
    payload: DeploymentCreateRequest,
    client: ClientDependency,
) -> CamundaOperationRead:
    return client.deploy(payload)


@router.post("/process-instances", response_model=CamundaOperationRead)
def start_process(
    payload: StartProcessRequest,
    client: ClientDependency,
) -> CamundaOperationRead:
    return client.start_process(payload)


@router.post("/messages", response_model=CamundaOperationRead)
def correlate_message(
    payload: CorrelateMessageRequest,
    client: ClientDependency,
) -> CamundaOperationRead:
    return client.correlate_message(payload)


@router.post("/external-tasks/fetch-and-lock", response_model=CamundaOperationRead)
def fetch_and_lock(
    payload: FetchExternalTasksRequest,
    client: ClientDependency,
) -> CamundaOperationRead:
    return client.fetch_external_tasks(payload)


@router.post(
    "/external-tasks/{external_task_id}/complete",
    response_model=CamundaOperationRead,
)
def complete_external_task(
    external_task_id: ExternalTaskId,
    payload: ExternalTaskCompleteRequest,
    client: ClientDependency,
) -> CamundaOperationRead:
    return client.complete_external_task(external_task_id, payload)


@router.post(
    "/external-tasks/{external_task_id}/bpmn-error",
    response_model=CamundaOperationRead,
)
def report_bpmn_error(
    external_task_id: ExternalTaskId,
    payload: ExternalTaskBpmnErrorRequest,
    client: ClientDependency,
) -> CamundaOperationRead:
    return client.report_bpmn_error(external_task_id, payload)


@router.post(
    "/external-tasks/{external_task_id}/failure",
    response_model=CamundaOperationRead,
)
def report_failure(
    external_task_id: ExternalTaskId,
    payload: ExternalTaskFailureRequest,
    client: ClientDependency,
) -> CamundaOperationRead:
    return client.report_failure(external_task_id, payload)
