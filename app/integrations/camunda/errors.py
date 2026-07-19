"""Stable, credential-safe Camunda 7 integration errors."""

from app.core.errors import AppError

SETUP_DOCUMENTATION = "docs/operations/LOCAL_SETUP.md"


class CamundaDisabledError(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="camunda_disabled",
            message="Live Camunda 7 integration is disabled.",
            status_code=503,
            details={
                "connection_made": False,
                "simulation_available": True,
                "setup_documentation": SETUP_DOCUMENTATION,
            },
        )


class CamundaConfigurationError(AppError):
    def __init__(self, reason: str) -> None:
        super().__init__(
            code="camunda_configuration_error",
            message="Live Camunda 7 configuration is invalid.",
            status_code=503,
            details={
                "reason": reason,
                "connection_made": False,
                "simulation_available": True,
                "setup_documentation": SETUP_DOCUMENTATION,
            },
        )


class CamundaConnectionError(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="camunda_connection_error",
            message="The configured Camunda 7 REST endpoint could not be reached.",
            status_code=502,
            details={"simulation_available": True},
        )


class CamundaUpstreamError(AppError):
    def __init__(self, upstream_status: int) -> None:
        super().__init__(
            code="camunda_upstream_error",
            message="Camunda 7 REST rejected the live operation.",
            status_code=502,
            details={"upstream_status": upstream_status},
        )


class CamundaResponseError(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="camunda_response_error",
            message="Camunda 7 REST returned an unsupported response.",
            status_code=502,
        )


class InvalidCamundaResourceError(AppError):
    def __init__(self, reason: str) -> None:
        super().__init__(
            code="invalid_camunda_resource",
            message="The BPMN deployment resource is invalid.",
            status_code=422,
            details={"reason": reason},
        )
