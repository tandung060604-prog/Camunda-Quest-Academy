"""Deterministic decision-table matching for a documented FEEL unary-test subset."""

import ast
import re

from app.domains.simulation.errors import SimulationInputError
from app.domains.simulation.schemas import (
    DmnEvaluationRequest,
    DmnEvaluationResult,
    Scalar,
)

RANGE_PATTERN = re.compile(r"^(\[|\()\s*(.+?)\s*\.\.\s*(.+?)\s*(\]|\))$")
COMPARISON_PATTERN = re.compile(r"^(<=|>=|<|>)\s*(.+)$")


def _literal(source: str) -> Scalar:
    value = source.strip()
    lowered = value.lower()
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    if lowered == "null":
        return None
    if re.fullmatch(r"-?\d+", value):
        return int(value)
    if re.fullmatch(r"-?\d+\.\d+", value):
        return float(value)
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
        try:
            parsed = ast.literal_eval(value)
        except (SyntaxError, ValueError) as error:
            raise SimulationInputError("A DMN string literal is invalid.") from error
        if isinstance(parsed, str):
            return parsed
    return value


def _ordered(value: Scalar, operator: str, expected: Scalar) -> bool:
    numeric = (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and isinstance(expected, (int, float))
        and not isinstance(expected, bool)
    )
    strings = isinstance(value, str) and isinstance(expected, str)
    if not numeric and not strings:
        raise SimulationInputError(
            "DMN ordered comparisons require matching number or string types."
        )
    if operator == ">":
        return value > expected  # type: ignore[operator]
    if operator == ">=":
        return value >= expected  # type: ignore[operator]
    if operator == "<":
        return value < expected  # type: ignore[operator]
    return value <= expected  # type: ignore[operator]


def matches_unary_test(test: Scalar, value: Scalar) -> bool:
    """Match exact values, comparisons, ranges, comma OR, and wildcard."""
    if not isinstance(test, str):
        return value == test
    candidate = test.strip()
    if candidate == "-":
        return True
    if "," in candidate:
        return any(
            matches_unary_test(part.strip(), value) for part in candidate.split(",")
        )
    comparison = COMPARISON_PATTERN.fullmatch(candidate)
    if comparison:
        return _ordered(value, comparison.group(1), _literal(comparison.group(2)))
    range_match = RANGE_PATTERN.fullmatch(candidate)
    if range_match:
        lower = _literal(range_match.group(2))
        upper = _literal(range_match.group(3))
        lower_operator = ">=" if range_match.group(1) == "[" else ">"
        upper_operator = "<=" if range_match.group(4) == "]" else "<"
        return _ordered(value, lower_operator, lower) and _ordered(
            value, upper_operator, upper
        )
    return value == _literal(candidate)


def evaluate_decision_table(payload: DmnEvaluationRequest) -> DmnEvaluationResult:
    """Evaluate ordered rules with FIRST, UNIQUE, or COLLECT hit policy."""
    matched = []
    for rule in payload.rules:
        unknown = set(rule.conditions) - set(payload.inputs)
        if unknown:
            raise SimulationInputError(
                "A DMN rule references an input that was not supplied.",
                {"rule_id": rule.id, "inputs": sorted(unknown)},
            )
        if all(
            matches_unary_test(condition, payload.inputs[name])
            for name, condition in rule.conditions.items()
        ):
            matched.append(rule)
            if payload.hit_policy == "FIRST":
                break
    if payload.hit_policy == "UNIQUE" and len(matched) > 1:
        raise SimulationInputError(
            "UNIQUE hit policy matched more than one rule.",
            {"matched_rule_ids": [rule.id for rule in matched]},
        )
    return DmnEvaluationResult(
        hit_policy=payload.hit_policy,
        matched_rule_ids=[rule.id for rule in matched],
        outputs=[rule.output for rule in matched],
        supported_scope=(
            "Exact values, < <= > >= comparisons, comma OR, interval ranges, "
            "wildcard '-', and FIRST/UNIQUE/COLLECT only. This is not a full DMN engine."
        ),
    )
