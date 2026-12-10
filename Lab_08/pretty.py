"""Текстове представлення Expr: повні дужки та мінімальні дужки за пріоритетом."""

from __future__ import annotations

from typing import Final, Protocol, assert_never

from model import Add, BinaryNode, Div, Expr, Mul, Num, Op, Sub, Var

PRECEDENCE: Final[dict[Op, int]] = {"+": 1, "-": 1, "*": 2, "/": 2}


class Renderable(Protocol):
    """Структурний контракт для всього, що вміє перетворитися на текст."""

    def render(self) -> str: ...


def render(e: Expr) -> str:
    """Повні дужки навколо кожної бінарної операції: ((2 + 3) * 4)."""
    match e:
        case Num(value=v):
            return str(v)
        case Var(name=name):
            return name
        case (
            Add(left=a, right=b)
            | Sub(left=a, right=b)
            | Mul(left=a, right=b)
            | Div(left=a, right=b)
        ):
            return f"({render(a)} {e.op} {render(b)})"
        case _:
            assert_never(e)


def pretty(e: Expr) -> str:
    """Мінімум дужок з урахуванням пріоритету та лівої асоціативності: (2 + 3) * 4."""
    match e:
        case Num(value=v):
            return f"({v})" if v < 0 else str(v)
        case Var(name=name):
            return name
        case Add() | Sub() | Mul() | Div():
            return _pretty_binary(e)
        case _:
            assert_never(e)


def _pretty_binary(node: BinaryNode) -> str:
    prec = PRECEDENCE[node.op]
    left = _wrap(node.left, prec, right_side=False)
    right = _wrap(node.right, prec, right_side=True)
    return f"{left} {node.op} {right}"


def _wrap(child: Expr, parent_prec: int, *, right_side: bool) -> str:
    match child:
        case Add() | Sub() | Mul() | Div():
            child_prec = PRECEDENCE[child.op]
            # праворуч від - та / рівний пріоритет теж потребує дужок: a - (b - c)
            needs = child_prec < parent_prec or (right_side and child_prec == parent_prec)
            text = _pretty_binary(child)
            return f"({text})" if needs else text
        case _:
            return pretty(child)


class Pretty:
    """Обгортка, що задовольняє Protocol Renderable."""

    __slots__ = ("expr",)

    def __init__(self, expr: Expr) -> None:
        self.expr = expr

    def render(self) -> str:
        return pretty(self.expr)


def show(item: Renderable) -> str:
    """Приймає будь-що з методом render() — структурна типізація."""
    return item.render()
