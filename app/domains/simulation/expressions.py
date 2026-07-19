"""Small recursive-descent boolean evaluator; never calls Python eval or exec."""

import ast
import math
import re
from dataclasses import dataclass
from typing import Literal

from app.domains.simulation.errors import SimulationInputError
from app.domains.simulation.schemas import Scalar

Dialect = Literal["juel", "feel"]

TOKEN_PATTERN = re.compile(
    r"\s*(?:"
    r"(?P<number>\d+(?:\.\d+)?)|"
    r"(?P<string>\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*')|"
    r"(?P<operator>&&|\|\||==|!=|>=|<=|>|<|=|!|\(|\))|"
    r"(?P<identifier>[A-Za-z_][A-Za-z0-9_]*)"
    r")"
)


@dataclass(frozen=True, slots=True)
class Token:
    kind: str
    value: str


def _tokenize(expression: str, dialect: Dialect) -> list[Token]:
    position = 0
    tokens: list[Token] = []
    while position < len(expression):
        match = TOKEN_PATTERN.match(expression, position)
        if match is None:
            raise SimulationInputError(
                "The expression contains an unsupported token.",
                {
                    "position": position,
                    "supported": "comparisons, boolean operators, literals, variables",
                },
            )
        kind = match.lastgroup
        if kind is None:
            raise SimulationInputError("The expression could not be tokenized.")
        value = match.group(kind)
        if dialect == "feel" and kind == "identifier" and value in {"and", "or", "not"}:
            kind = "operator"
        tokens.append(Token(kind, value))
        position = match.end()
        if len(tokens) > 100:
            raise SimulationInputError("The expression contains too many tokens.")
    return tokens


class BooleanExpressionParser:
    def __init__(
        self, tokens: list[Token], variables: dict[str, Scalar], dialect: Dialect
    ) -> None:
        self.tokens = tokens
        self.variables = variables
        self.dialect = dialect
        self.position = 0

    def parse(self) -> bool:
        result = self._or_expression()
        if self.position != len(self.tokens):
            raise SimulationInputError(
                "Unexpected trailing expression content.",
                {"token": self.tokens[self.position].value},
            )
        if not isinstance(result, bool):
            raise SimulationInputError(
                "A condition expression must return true or false."
            )
        return result

    def _or_expression(self) -> Scalar:
        left = self._and_expression()
        operator = "||" if self.dialect == "juel" else "or"
        while self._accept(operator):
            right = self._and_expression()
            left = bool(left) or bool(right)
        return left

    def _and_expression(self) -> Scalar:
        left = self._not_expression()
        operator = "&&" if self.dialect == "juel" else "and"
        while self._accept(operator):
            right = self._not_expression()
            left = bool(left) and bool(right)
        return left

    def _not_expression(self) -> Scalar:
        operator = "!" if self.dialect == "juel" else "not"
        if self._accept(operator):
            return not bool(self._not_expression())
        return self._comparison()

    def _comparison(self) -> Scalar:
        left = self._primary()
        token = self._peek()
        supported = {"==", "!=", ">", ">=", "<", "<="}
        if self.dialect == "feel":
            supported = {"=", "!=", ">", ">=", "<", "<="}
        if token is None or token.kind != "operator" or token.value not in supported:
            return left
        self.position += 1
        right = self._primary()
        return _compare(left, token.value, right)

    def _primary(self) -> Scalar:
        if self._accept("("):
            value = self._or_expression()
            if not self._accept(")"):
                raise SimulationInputError("A closing parenthesis is required.")
            return value
        token = self._peek()
        if token is None:
            raise SimulationInputError("The expression ended before a value was found.")
        self.position += 1
        if token.kind == "number":
            return float(token.value) if "." in token.value else int(token.value)
        if token.kind == "string":
            try:
                value = ast.literal_eval(token.value)
            except (SyntaxError, ValueError) as error:
                raise SimulationInputError("The string literal is invalid.") from error
            if not isinstance(value, str):
                raise SimulationInputError("Only string literals are supported here.")
            return value
        if token.kind == "identifier":
            literal = {"true": True, "false": False, "null": None}
            if token.value in literal:
                return literal[token.value]
            if token.value not in self.variables:
                raise SimulationInputError(
                    "The expression references an unknown variable.",
                    {"variable": token.value},
                )
            return self.variables[token.value]
        raise SimulationInputError(
            "A literal, variable, or grouped condition was expected.",
            {"token": token.value},
        )

    def _peek(self) -> Token | None:
        return self.tokens[self.position] if self.position < len(self.tokens) else None

    def _accept(self, value: str) -> bool:
        token = self._peek()
        if token is not None and token.value == value:
            self.position += 1
            return True
        return False


def _compare(left: Scalar, operator: str, right: Scalar) -> bool:
    if operator in {"=", "=="}:
        return left == right
    if operator == "!=":
        return left != right
    numeric = (
        isinstance(left, (int, float))
        and not isinstance(left, bool)
        and isinstance(right, (int, float))
        and not isinstance(right, bool)
    )
    same_strings = isinstance(left, str) and isinstance(right, str)
    if not numeric and not same_strings:
        raise SimulationInputError(
            "Ordered comparisons require two numbers or two strings."
        )
    if operator == ">":
        return left > right  # type: ignore[operator]
    if operator == ">=":
        return left >= right  # type: ignore[operator]
    if operator == "<":
        return left < right  # type: ignore[operator]
    return left <= right  # type: ignore[operator]


def evaluate_expression(
    expression: str, variables: dict[str, Scalar], dialect: Dialect
) -> bool:
    """Evaluate the documented boolean subset after validating scalar inputs."""
    candidate = expression.strip()
    if dialect == "juel" and candidate[:2] in {"${", "#{"}:
        if not candidate.endswith("}"):
            raise SimulationInputError("A JUEL-style wrapper must end with '}'.")
        candidate = candidate[2:-1].strip()
    if not candidate:
        raise SimulationInputError("The expression cannot be empty.")
    for name, value in variables.items():
        if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name) is None:
            raise SimulationInputError(
                "Variable names must be simple identifiers.", {"variable": name}
            )
        if isinstance(value, float) and not math.isfinite(value):
            raise SimulationInputError(
                "Numeric variables must be finite.", {"variable": name}
            )
    return BooleanExpressionParser(
        _tokenize(candidate, dialect), variables, dialect
    ).parse()
