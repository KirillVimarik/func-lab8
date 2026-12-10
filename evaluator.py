"""Чисті функції над Expr через match/case: обчислення, constant folding, статистика."""

from __future__ import annotations

from collections.abc import Mapping
from types import MappingProxyType
from typing import Final, assert_never

from model import Add, Div, Expr, Mul, Num, Number, Op, Sub, Var

EMPTY_ENV: Final[Mapping[str, Number]] = MappingProxyType({})


class EvalError(ValueError):
    """Помилка обчислення виразу."""


class DivisionByZeroError(EvalError):
    pass


class UnboundVariableError(EvalError):
    pass


def apply_op(op: Op, a: Number, b: Number) -> Number:
    """Застосовує оператор-літерал до двох чисел."""
    match op:
        case "+":
            return a + b
        case "-":
            return a - b
        case "*":
            return a * b
        case "/":
            if b == 0:
                raise DivisionByZeroError(f"division by zero: {a} / {b}")
            return a // b if isinstance(a, int) and isinstance(b, int) and a % b == 0 else a / b


def eval_expr(e: Expr, env: Mapping[str, Number] = EMPTY_ENV) -> Number:
    """Обчислює вираз; ділення націло дає int, інакше float."""
    match e:
        case Num(value=v):
            return v
        case Var(name=name):
            if name not in env:
                raise UnboundVariableError(f"unbound variable: {name!r}")
            return env[name]
        case (
            Add(left=a, right=b)
            | Sub(left=a, right=b)
            | Mul(left=a, right=b)
            | Div(left=a, right=b)
        ):
            return apply_op(e.op, eval_expr(a, env), eval_expr(b, env))
        case _:
            assert_never(e)


def fold_constants(e: Expr) -> Expr:
    """Згортає константні підвирази й прості тотожності; повертає НОВЕ дерево.

    (2 + 3) * x  ->  5 * x;   x * 1 -> x;   x + 0 -> x;   x * 0 -> 0;   0 / x -> 0 не робимо
    (x може бути 0). Ділення на нуль у константах лишається як є, щоб помилку побачив eval.
    """
    match e:
        case Num() | Var():
            return e
        case Add(left=a, right=b):
            return _fold_binary(Add(fold_constants(a), fold_constants(b)))
        case Sub(left=a, right=b):
            return _fold_binary(Sub(fold_constants(a), fold_constants(b)))
        case Mul(left=a, right=b):
            return _fold_binary(Mul(fold_constants(a), fold_constants(b)))
        case Div(left=a, right=b):
            return _fold_binary(Div(fold_constants(a), fold_constants(b)))
        case _:
            assert_never(e)


def _fold_binary(e: Add | Sub | Mul | Div) -> Expr:
    match e:
        case Div(right=Num(value=0)):
            return e
        case (
            Add(left=Num(value=a), right=Num(value=b))
            | Sub(left=Num(value=a), right=Num(value=b))
            | Mul(left=Num(value=a), right=Num(value=b))
            | Div(left=Num(value=a), right=Num(value=b))
        ):
            return Num(apply_op(e.op, a, b))
        case Add(left=Num(value=0), right=x) | Add(left=x, right=Num(value=0)):
            return x
        case Sub(left=x, right=Num(value=0)):
            return x
        case Mul(left=Num(value=1), right=x) | Mul(left=x, right=Num(value=1)):
            return x
        case Mul(left=Num(value=0)) | Mul(right=Num(value=0)):
            return Num(0)
        case Div(left=x, right=Num(value=1)):
            return x
        case _:
            return e


def count_nodes(e: Expr) -> int:
    match e:
        case Num() | Var():
            return 1
        case (
            Add(left=a, right=b)
            | Sub(left=a, right=b)
            | Mul(left=a, right=b)
            | Div(left=a, right=b)
        ):
            return 1 + count_nodes(a) + count_nodes(b)
        case _:
            assert_never(e)


def depth(e: Expr) -> int:
    match e:
        case Num() | Var():
            return 1
        case (
            Add(left=a, right=b)
            | Sub(left=a, right=b)
            | Mul(left=a, right=b)
            | Div(left=a, right=b)
        ):
            return 1 + max(depth(a), depth(b))
        case _:
            assert_never(e)


def variables(e: Expr) -> frozenset[str]:
    match e:
        case Num():
            return frozenset()
        case Var(name=name):
            return frozenset({name})
        case (
            Add(left=a, right=b)
            | Sub(left=a, right=b)
            | Mul(left=a, right=b)
            | Div(left=a, right=b)
        ):
            return variables(a) | variables(b)
        case _:
            assert_never(e)
