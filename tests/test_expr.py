"""Тести ЛР8: обчислення, рендер, constant folding, помилки, незмінність вузлів."""

from __future__ import annotations

import dataclasses

import pytest

from evaluator import (
    DivisionByZeroError,
    EvalError,
    UnboundVariableError,
    apply_op,
    count_nodes,
    depth,
    eval_expr,
    fold_constants,
    variables,
)
from model import Add, Div, Expr, Mul, Num, Sub, Var, make_binary
from pretty import Pretty, pretty, render, show

NESTED: Expr = Sub(Mul(Add(Num(2), Num(3)), Num(4)), Div(Num(10), Num(4)))  # (2+3)*4 - 10/4

# ---------- кожен варіант вузла ----------


@pytest.mark.parametrize(
    ("expr", "expected"),
    [
        (Num(5), 5),
        (Add(Num(2), Num(3)), 5),
        (Sub(Num(2), Num(3)), -1),
        (Mul(Num(2), Num(3)), 6),
        (Div(Num(6), Num(3)), 2),
        (Div(Num(7), Num(2)), 3.5),
    ],
)
def test_eval_each_node(expr: Expr, expected: float) -> None:
    assert eval_expr(expr) == expected


def test_exact_division_stays_int() -> None:
    assert isinstance(eval_expr(Div(Num(6), Num(3))), int)
    assert isinstance(eval_expr(Div(Num(7), Num(2))), float)


# ---------- вкладені структури ----------


def test_eval_nested() -> None:
    assert eval_expr(Mul(Add(Num(2), Num(3)), Num(4))) == 20
    assert eval_expr(NESTED) == 17.5


def test_render_and_pretty() -> None:
    assert render(Mul(Add(Num(2), Num(3)), Num(4))) == "((2 + 3) * 4)"
    assert pretty(NESTED) == "(2 + 3) * 4 - 10 / 4"
    assert pretty(Sub(Num(10), Sub(Num(4), Num(1)))) == "10 - (4 - 1)"
    assert pretty(Sub(Sub(Num(10), Num(4)), Num(1))) == "10 - 4 - 1"
    assert pretty(Add(Num(-2), Var("x"))) == "(-2) + x"


def test_protocol_renderable() -> None:
    assert show(Pretty(NESTED)) == pretty(NESTED)


def test_count_nodes_and_depth() -> None:
    assert count_nodes(Num(1)) == 1 and depth(Num(1)) == 1
    assert count_nodes(NESTED) == 9
    assert depth(NESTED) == 4


def test_deep_left_chain() -> None:
    e: Expr = Num(0)
    for i in range(1, 101):
        e = Add(e, Num(i))
    assert eval_expr(e) == 5050 and depth(e) == 101


# ---------- змінні та constant folding ----------


def test_variables_and_env() -> None:
    e = Mul(Var("x"), Add(Var("y"), Num(1)))
    assert variables(e) == frozenset({"x", "y"})
    assert eval_expr(e, {"x": 3, "y": 4}) == 15


def test_unbound_variable() -> None:
    with pytest.raises(UnboundVariableError):
        eval_expr(Var("z"))


def test_fold_constants() -> None:
    assert fold_constants(NESTED) == Num(17.5)
    assert fold_constants(Mul(Add(Num(2), Num(3)), Var("x"))) == Mul(Num(5), Var("x"))
    assert fold_constants(Add(Var("x"), Num(0))) == Var("x")
    assert fold_constants(Mul(Num(1), Var("x"))) == Var("x")
    assert fold_constants(Mul(Var("x"), Sub(Num(3), Num(3)))) == Num(0)
    assert fold_constants(Div(Var("x"), Num(1))) == Var("x")
    assert fold_constants(Sub(Var("x"), Num(0))) == Var("x")


def test_fold_keeps_meaning() -> None:
    e = Add(Mul(Var("x"), Add(Num(1), Num(1))), Sub(Num(10), Num(4)))
    folded = fold_constants(e)
    assert folded == Add(Mul(Var("x"), Num(2)), Num(6))
    for x in range(-3, 4):
        assert eval_expr(folded, {"x": x}) == eval_expr(e, {"x": x})


# ---------- помилки та граничні випадки ----------


def test_division_by_zero() -> None:
    with pytest.raises(DivisionByZeroError):
        eval_expr(Div(Num(1), Num(0)))
    with pytest.raises(EvalError):
        eval_expr(Div(Num(1), Sub(Num(2), Num(2))))


def test_fold_does_not_hide_division_by_zero() -> None:
    e = Div(Num(1), Sub(Num(2), Num(2)))
    folded = fold_constants(e)
    assert folded == Div(Num(1), Num(0))
    with pytest.raises(DivisionByZeroError):
        eval_expr(folded)


def test_apply_op_literals() -> None:
    assert [apply_op(op, 6, 3) for op in ("+", "-", "*", "/")] == [9, 3, 18, 2]


def test_make_binary() -> None:
    assert make_binary("+", Num(1), Num(2)) == Add(Num(1), Num(2))
    assert make_binary("/", Num(1), Num(2)) == Div(Num(1), Num(2))
    assert make_binary("-", Num(1), Num(2)).op == "-"


# ---------- незмінність ----------


def test_nodes_are_frozen_and_hashable() -> None:
    node = Add(Num(1), Num(2))
    with pytest.raises(dataclasses.FrozenInstanceError):
        node.left = Num(5)  # type: ignore[misc]
    assert len({Add(Num(1), Num(2)), Add(Num(1), Num(2))}) == 1


def test_fold_returns_new_tree_without_touching_input() -> None:
    e = Mul(Add(Num(2), Num(3)), Var("x"))
    snapshot = render(e)
    fold_constants(e)
    assert render(e) == snapshot
