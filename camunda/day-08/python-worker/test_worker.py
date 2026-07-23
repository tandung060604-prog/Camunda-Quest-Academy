"""Unit tests for the Day 08 Camunda External Task worker."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest.mock import patch


CURRENT_DIRECTORY = Path(__file__).resolve().parent
sys.path.insert(0, str(CURRENT_DIRECTORY))

import worker  # noqa: E402


def typed_variables(**values: object) -> dict[str, dict[str, object]]:
    """Create Camunda-style typed variables for tests."""

    return {
        name: {
            "value": value,
            "type": "String",
        }
        for name, value in values.items()
    }


class HandlerTests(unittest.TestCase):
    """Test the worker business logic without Camunda."""

    def test_valid_document_returns_true(self) -> None:
        variables = typed_variables(
            documentId="DOC-D08-001",
            documentType="TEST_ID",
        )

        result = worker.handle_validate(variables)

        self.assertEqual(result, {"isValid": True})

    def test_missing_document_id_returns_false(self) -> None:
        variables = typed_variables(
            documentType="TEST_ID",
        )

        result = worker.handle_validate(variables)

        self.assertEqual(result, {"isValid": False})

    def test_wrong_document_type_returns_false(self) -> None:
        variables = typed_variables(
            documentId="DOC-D08-002",
            documentType="UNKNOWN",
        )

        result = worker.handle_validate(variables)

        self.assertEqual(result, {"isValid": False})

    def test_invalid_document_prefix_returns_false(self) -> None:
        variables = typed_variables(
            documentId="INVALID-001",
            documentType="TEST_ID",
        )

        result = worker.handle_validate(variables)

        self.assertEqual(result, {"isValid": False})

    def test_doc_fail_raises_controlled_error(self) -> None:
        variables = typed_variables(
            documentId="DOC-FAIL",
            documentType="TEST_ID",
        )

        with self.assertRaisesRegex(
            RuntimeError,
            "Simulated technical validation failure",
        ):
            worker.handle_validate(variables)

    def test_process_handler_returns_processed(self) -> None:
        variables = typed_variables(
            documentId="DOC-D08-003",
        )

        result = worker.handle_process(variables)

        self.assertEqual(
            result,
            {"processingStatus": "PROCESSED"},
        )

    def test_typed_variable_conversion(self) -> None:
        result = worker.to_typed_variables(
            {
                "isValid": True,
                "processingStatus": "PROCESSED",
                "attempt": 1,
                "confidence": 0.95,
            }
        )

        self.assertEqual(result["isValid"]["type"], "Boolean")
        self.assertEqual(result["processingStatus"]["type"], "String")
        self.assertEqual(result["attempt"]["type"], "Long")
        self.assertEqual(result["confidence"]["type"], "Double")


class DispatchTests(unittest.TestCase):
    """Test topic dispatch and complete/failure behavior."""

    @patch.object(worker, "fail_task")
    @patch.object(worker, "complete_task")
    def test_successful_validate_dispatch_completes_task(
        self,
        complete_task_mock,
        fail_task_mock,
    ) -> None:
        task = {
            "id": "task-valid-001",
            "topicName": "validate-document",
            "retries": 3,
            "variables": typed_variables(
                documentId="DOC-D08-004",
                documentType="TEST_ID",
            ),
        }

        worker.dispatch_task(task)

        complete_task_mock.assert_called_once_with(
            "task-valid-001",
            {"isValid": True},
        )
        fail_task_mock.assert_not_called()

    @patch.object(worker, "fail_task")
    @patch.object(worker, "complete_task")
    def test_forced_error_reports_failure(
        self,
        complete_task_mock,
        fail_task_mock,
    ) -> None:
        task = {
            "id": "task-fail-001",
            "topicName": "validate-document",
            "retries": 3,
            "variables": typed_variables(
                documentId="DOC-FAIL",
                documentType="TEST_ID",
            ),
        }

        worker.dispatch_task(task)

        complete_task_mock.assert_not_called()
        fail_task_mock.assert_called_once()

        called_error = fail_task_mock.call_args.args[1]
        self.assertIsInstance(called_error, RuntimeError)

    @patch.object(worker, "fail_task")
    @patch.object(worker, "complete_task")
    def test_unknown_topic_is_not_completed(
        self,
        complete_task_mock,
        fail_task_mock,
    ) -> None:
        task = {
            "id": "task-unknown-001",
            "topicName": "unknown-topic",
            "retries": 3,
            "variables": {},
        }

        worker.dispatch_task(task)

        complete_task_mock.assert_not_called()
        fail_task_mock.assert_called_once()

        called_error = fail_task_mock.call_args.args[1]
        self.assertIsInstance(called_error, ValueError)


class LoopTests(unittest.TestCase):
    """Test one polling cycle without real HTTP requests."""

    @patch.object(worker, "dispatch_task")
    @patch.object(worker, "fetch_and_lock")
    def test_run_once_dispatches_every_task(
        self,
        fetch_mock,
        dispatch_mock,
    ) -> None:
        tasks = [
            {"id": "task-1"},
            {"id": "task-2"},
        ]
        fetch_mock.return_value = tasks

        count = worker.run_once()

        self.assertEqual(count, 2)
        self.assertEqual(dispatch_mock.call_count, 2)


if __name__ == "__main__":
    unittest.main()
