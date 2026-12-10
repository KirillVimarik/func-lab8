"""Точка входу лабораторної роботи №8, варіант 1: арифметичні вирази як ADT."""

from __future__ import annotations

from evaluator import (
    DivisionByZeroError,
    count_nodes,
    depth,
    eval_expr,
    fold_constants,
    variables,
)
from model import Add, Div, Mul, Num, Sub, Var, make_binary
from pretty import Pretty, render, show


def main() -> None:
    # (2 + 3) * 4 - 10 / 4
    ast = Sub(Mul(Add(Num(2), Num(3)), Num(4)), Div(Num(10), Num(4)))
    print("render:", render(ast))
    print("pretty:", pretty_text := show(Pretty(ast)))
    print(f"{pretty_text} = {eval_expr(ast)}")
    print(f"вузлів: {count_nodes(ast)}, висота: {depth(ast)}")

    with_vars = Mul(Add(Num(2), Num(3)), Add(Var("x"), Num(0)))
    folded = fold_constants(with_vars)
    print("\nconstant folding:", show(Pretty(with_vars)), "->", show(Pretty(folded)))
    print("змінні:", sorted(variables(folded)), " при x=7:", eval_expr(folded, {"x": 7}))

    built = make_binary("-", Num(10), make_binary("-", Num(4), Num(1)))
    print("\nmake_binary('-', ...):", show(Pretty(built)), "=", eval_expr(built))

    try:
        eval_expr(Div(Num(1), Sub(Num(2), Num(2))))
    except DivisionByZeroError as exc:
        print("помилка:", exc)


if __name__ == "__main__":
    main()
