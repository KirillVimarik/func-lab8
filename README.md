# Лабораторна робота №8. Алгебраїчні типи даних «по-Python'івськи»

**Варіант 1 — Арифметичні вирази розширеного типу**

- **Вузли ADT:** `Num`, `Add`, `Sub`, `Mul`, `Div`, а також `Var` як розширення для змінних.
- **Що робимо:** обчислюємо арифметичне дерево і виводимо його як текст (pretty-print).
- **Додатково:** `Literal["+", "-", "*", "/"]`, перевірка ділення на нуль, constant folding.

## Модель (`model.py`)

```python
Number: TypeAlias = int | float
Op: TypeAlias = Literal["+", "-", "*", "/"]

@dataclass(frozen=True, slots=True)
class Add:
    left: Expr
    right: Expr
    @property
    def op(self) -> Op: return "+"
...
Expr: TypeAlias = Num | Var | Add | Sub | Mul | Div
```

- **Незмінність:** усі вузли — `@dataclass(frozen=True, slots=True)`, тож незмінні та хешовані.
- **`Literal`:** `Op` обмежує оператори до чотирьох значень; `make_binary(op, l, r)` будує вузол за літералом.
- **`Protocol`:**
  - `BinaryNode` (`op`, `left`, `right`) — структурний контракт для бінарних вузлів у `pretty.py`;
  - `Renderable` (`render() -> str`) — для `show(item)`.

## Операції (чисті функції, `match/case`, без ланцюгів `isinstance`)

| Функція | Файл | Опис |
|---|---|---|
| `eval_expr(e, env)` | evaluator.py | обчислення; ділення націло → `int`, інакше → `float` |
| `fold_constants(e)` | evaluator.py | згортання констант і тотожностей (`x+0`, `x*1`, `x*0`, `x/1`), повертає **нове** дерево |
| `count_nodes`, `depth`, `variables` | evaluator.py | статистика дерева |
| `render(e)` | pretty.py | повні дужки: `(((2 + 3) * 4) - (10 / 4))` |
| `pretty(e)` | pretty.py | мінімум дужок за пріоритетом: `(2 + 3) * 4 - 10 / 4` |

У кожному `match` гілка `case _: assert_never(e)` дає mypy перевірити, що оброблено всі варіанти `Expr`. Якщо додати новий вузол і забути його обробити, `mypy --strict` покаже помилку.

## Помилки

- `DivisionByZeroError` — ділення на нуль, у тому числі на вираз, що дорівнює нулю: `1 / (2 - 2)`. `fold_constants` не ховає цю помилку, а лишає `Div(Num(1), Num(0))` для `eval`.
- `UnboundVariableError` — змінна відсутня в `env`.
- Обидві помилки успадковуються від `EvalError(ValueError)`.

## Приклад (`python main.py`)

```
render: (((2 + 3) * 4) - (10 / 4))
pretty: (2 + 3) * 4 - 10 / 4
(2 + 3) * 4 - 10 / 4 = 17.5
вузлів: 9, висота: 4
constant folding: (2 + 3) * (x + 0) -> 5 * x
make_binary('-', ...): 10 - (4 - 1) = 7
помилка: division by zero: 1 / 0
```

## Структура

```
lab8/
├── main.py          # демонстраційний запуск
├── model.py         # ADT, TypeAlias, Literal, Protocol
├── evaluator.py     # eval_expr, fold_constants, статистика
├── pretty.py        # render / pretty / Renderable
├── tests/test_expr.py
├── mypy.ini         # strict = True
├── requirements.txt, pyproject.toml, .gitignore
└── README.md
```

## Запуск (Python ≥ 3.11)

```powershell
pip install -r requirements.txt
python main.py
python -m pytest -q
python -m mypy --strict .
python -m ruff check .
python -m black --check .
```
