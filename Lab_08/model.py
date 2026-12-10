"""ADT ЛР8, варіант 1: арифметичні вирази розширеного типу.

Expr = Num | Var | Add | Sub | Mul | Div   (Var — розширення для змінних і constant folding)
Усі вузли незмінні: @dataclass(frozen=True, slots=True).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, Protocol, TypeAlias

Number: TypeAlias = int | float
Op: TypeAlias = Literal["+", "-", "*", "/"]


@dataclass(frozen=True, slots=True)
class Num:
    value: Number


@dataclass(frozen=True, slots=True)
class Var:
    name: str


@dataclass(frozen=True, slots=True)
class Add:
    left: Expr
    right: Expr

    @property
    def op(self) -> Op:
        return "+"


@dataclass(frozen=True, slots=True)
class Sub:
    left: Expr
    right: Expr

    @property
    def op(self) -> Op:
        return "-"


@dataclass(frozen=True, slots=True)
class Mul:
    left: Expr
    right: Expr

    @property
    def op(self) -> Op:
        return "*"


@dataclass(frozen=True, slots=True)
class Div:
    left: Expr
    right: Expr

    @property
    def op(self) -> Op:
        return "/"


Expr: TypeAlias = Num | Var | Add | Sub | Mul | Div
Binary: TypeAlias = Add | Sub | Mul | Div


class BinaryNode(Protocol):
    """Структурний контракт: будь-який бінарний вузол має op, left і right."""

    @property
    def op(self) -> Op: ...

    @property
    def left(self) -> Expr: ...

    @property
    def right(self) -> Expr: ...


def make_binary(op: Op, left: Expr, right: Expr) -> Binary:
    """Фабрика вузла за літералом оператора (Literal звужує допустимі значення)."""
    match op:
        case "+":
            return Add(left, right)
        case "-":
            return Sub(left, right)
        case "*":
            return Mul(left, right)
        case "/":
            return Div(left, right)
