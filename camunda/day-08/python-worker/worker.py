"""Minimal Camunda 7 External Task Worker for Day 08."""

from __future__ import annotations

import json
import logging
import os
import time
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


CAMUNDA_REST_URL = os.getenv(
    "CAMUNDA_REST_URL",
    "http://localhost:8080/engine-rest",
).rstrip("/")

WORKER_ID = os.getenv(
    "CAMUNDA_WORKER_ID",
    "day-08-python-worker",
)

HTTP_TIMEOUT_SECONDS = 15
LOCK_DURATION_MS = 60_000
RETRY_TIMEOUT_MS = 15_000
POLL_DELAY_SECONDS = 2


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

LOGGER = logging.getLogger(WORKER_ID)


class CamundaRequestError(RuntimeError):
    """Raised when a Camunda REST request fails."""


def request_json(
    method: str,
    path: str,
    payload: dict[str, Any] | None = None,
) -> Any:
    """Send an HTTP JSON request to Camunda and parse its response."""

    url = f"{CAMUNDA_REST_URL}/{path.lstrip('/')}"
    body = None

    headers = {
        "Accept": "application/json",
    }

    if payload is not None:
        body = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"

    request = Request(
        url=url,
        data=body,
        headers=headers,
        method=method.upper(),
    )

    try:
        with urlopen(request, timeout=HTTP_TIMEOUT_SECONDS) as response:
            raw_body = response.read()

            if not raw_body:
                return None

            return json.loads(raw_body.decode("utf-8"))

    except HTTPError as exc:
        details = exc.read().decode("utf-8", errors="replace")
        raise CamundaRequestError(
            f"Camunda returned HTTP {exc.code}: {details}"
        ) from exc

    except URLError as exc:
        raise CamundaRequestError(
            f"Cannot connect to Camunda: {exc.reason}"
        ) from exc

    except json.JSONDecodeError as exc:
        raise CamundaRequestError(
            "Camunda returned invalid JSON."
        ) from exc


def get_variable(
    variables: dict[str, Any],
    name: str,
    default: Any = None,
) -> Any:
    """Read a value from a Camunda typed-variable dictionary."""

    variable = variables.get(name)

    if not isinstance(variable, dict):
        return default

    return variable.get("value", default)


def to_typed_variables(values: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Convert plain Python values into Camunda typed variables."""

    typed: dict[str, dict[str, Any]] = {}

    for name, value in values.items():
        if isinstance(value, bool):
            variable_type = "Boolean"
        elif isinstance(value, int):
            variable_type = "Long"
        elif isinstance(value, float):
            variable_type = "Double"
        else:
            variable_type = "String"

        typed[name] = {
            "value": value,
            "type": variable_type,
        }

    return typed


def fetch_and_lock() -> list[dict[str, Any]]:
    """Fetch available Day 08 external tasks."""

    payload = {
        "workerId": WORKER_ID,
        "maxTasks": 2,
        "usePriority": True,
        "topics": [
            {
                "topicName": "validate-document",
                "lockDuration": LOCK_DURATION_MS,
                "variables": [
                    "documentId",
                    "documentType",
                ],
            },
            {
                "topicName": "process-document",
                "lockDuration": LOCK_DURATION_MS,
                "variables": [
                    "documentId",
                    "documentType",
                    "isValid",
                ],
            },
        ],
    }

    tasks = request_json(
        "POST",
        "/external-task/fetchAndLock",
        payload,
    )

    return tasks if isinstance(tasks, list) else []


def handle_validate(variables: dict[str, Any]) -> dict[str, Any]:
    """Validate the simulated document input."""

    document_id = get_variable(variables, "documentId")
    document_type = get_variable(variables, "documentType")

    if document_id == "DOC-FAIL":
        raise RuntimeError("Simulated technical validation failure")

    is_valid = (
        isinstance(document_id, str)
        and document_id.startswith("DOC-")
        and document_type == "TEST_ID"
    )

    return {
        "isValid": is_valid,
    }


def handle_process(variables: dict[str, Any]) -> dict[str, Any]:
    """Simulate document processing after successful validation."""

    document_id = get_variable(variables, "documentId")

    if document_id == "DOC-FAIL":
        raise RuntimeError("Simulated technical processing failure")

    return {
        "processingStatus": "PROCESSED",
    }


def complete_task(
    task_id: str,
    output_variables: dict[str, Any],
) -> None:
    """Complete a locked External Task."""

    payload = {
        "workerId": WORKER_ID,
        "variables": to_typed_variables(output_variables),
    }

    request_json(
        "POST",
        f"/external-task/{task_id}/complete",
        payload,
    )


def fail_task(
    task: dict[str, Any],
    error: Exception,
) -> None:
    """Report a controlled technical failure to Camunda."""

    task_id = str(task["id"])
    current_retries = task.get("retries")

    if not isinstance(current_retries, int):
        current_retries = 3

    next_retries = max(current_retries - 1, 0)

    payload = {
        "workerId": WORKER_ID,
        "errorMessage": str(error)[:500],
        "errorDetails": (
            "Day 08 controlled worker failure. "
            "No personal document data included."
        ),
        "retries": next_retries,
        "retryTimeout": RETRY_TIMEOUT_MS,
    }

    request_json(
        "POST",
        f"/external-task/{task_id}/failure",
        payload,
    )

    LOGGER.warning(
        "Task failed | taskId=%s | retries=%s | error=%s",
        task_id,
        next_retries,
        error,
    )


def dispatch_task(task: dict[str, Any]) -> None:
    """Dispatch an External Task to its topic handler."""

    task_id = str(task.get("id", ""))
    topic_name = str(task.get("topicName", ""))
    variables = task.get("variables", {})

    if not task_id:
        raise ValueError("External Task does not contain an id.")

    if not isinstance(variables, dict):
        variables = {}

    LOGGER.info(
        "Processing task | taskId=%s | topic=%s",
        task_id,
        topic_name,
    )

    try:
        if topic_name == "validate-document":
            output = handle_validate(variables)

        elif topic_name == "process-document":
            output = handle_process(variables)

        else:
            raise ValueError(f"Unsupported topic: {topic_name}")

        complete_task(task_id, output)

        LOGGER.info(
            "Completed task | taskId=%s | topic=%s | output=%s",
            task_id,
            topic_name,
            output,
        )

    except Exception as exc:
        fail_task(task, exc)


def run_once() -> int:
    """Run one fetch-and-process cycle."""

    tasks = fetch_and_lock()

    if not tasks:
        LOGGER.debug("No External Task available.")
        return 0

    LOGGER.info("Fetched %d External Task(s).", len(tasks))

    for task in tasks:
        dispatch_task(task)

    return len(tasks)


def run_loop() -> None:
    """Continuously poll Camunda until Ctrl+C is pressed."""

    LOGGER.info(
        "Worker started | workerId=%s | Camunda=%s",
        WORKER_ID,
        CAMUNDA_REST_URL,
    )

    try:
        while True:
            try:
                task_count = run_once()

                if task_count == 0:
                    time.sleep(POLL_DELAY_SECONDS)

            except CamundaRequestError as exc:
                LOGGER.error("%s", exc)
                time.sleep(POLL_DELAY_SECONDS)

    except KeyboardInterrupt:
        LOGGER.info("Worker stopped gracefully by user.")


if __name__ == "__main__":
    run_loop()
