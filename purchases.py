import pytest
from io import StringIO
from purchase_analyzer import (
    parse_line,
    read_purchases,
    count_errors,
    total_spent,
    spent_by_category,
    top_n_expensive,
    write_report
)

valid_content = """2025-09-01;food;Milk 2.5%;1.20;2
2025-09-01;food;Bread;0.85;1
2025-09-02;transport;Bus ticket;1.50;4
"""

mixed_content = """2025-09-01;food;Milk 2.5%;1.20;2
bad line without delimiters
2025-09-01;food;Bread;0.85;1
2025-09-11;food;Apple pie;two;1
2025-09-12;home;Towel set;10.00;1;extra
2025-09-02;transport;Bus ticket;1.50;4
"""


def test_parse_line_valid():
    """Тест парсинга корректной строки."""
    line = "2025-09-01;food;Milk;1.20;2\n"
    p = parse_line(line)
    assert p["date"] == "2025-09-01"
    assert p["category"] == "food"
    assert p["name"] == "Milk"
    assert p["price"] == 1.20
    assert p["qty"] == 2


def test_total_spent():
    """Тест подсчёта общей суммы."""
    purchases = [
        {"price": 1.50, "qty": 4},
        {"price": 12.0, "qty": 1},
    ]
    assert total_spent(purchases) == 18.0


def test_spent_by_category():
    """Тест группировки по категориям."""
    purchases = [
        {"category": "transport", "price": 1.50, "qty": 4},
        {"category": "transport", "price": 12.0, "qty": 1},
        {"category": "tech", "price": 100.0, "qty": 1},
    ]
    by_cat = spent_by_category(purchases)
    assert by_cat["transport"] == 18.0
    assert by_cat["tech"] == 100.0
    assert set(by_cat.keys()) == {"transport", "tech"}


def test_top_n_expensive():
    """Тест топ-N дорогих покупок."""
    purchases = [
        {"name": "a", "price": 10.0, "qty": 1},
        {"name": "b", "price": 5.0, "qty": 10},
        {"name": "c", "price": 20.0, "qty": 2},
    ]
    top2 = top_n_expensive(purchases, n=2)
    assert len(top2) == 2
    assert top2[0]["name"] == "b"
    assert top2[1]["name"] == "c"


def test_write_report(tmp_path):
    """Тест создания отчёта."""
    path = tmp_path / "p.txt"
    path.write_text(valid_content)

    with open(path, encoding="utf-8") as f:
        purchases = read_purchases(f)
        errors = count_errors(f)

    out_path = tmp_path / "report.txt"
    with open(out_path, "w", encoding="utf-8") as out:
        write_report(purchases, errors, out)

    assert out_path.exists()
    txt = out_path.read_text()
    assert "Валидных строк: 3" in txt
    assert "Ошибок: 0" in txt
    assert "Общая сумма:" in txt


def test_count_errors():
    """Тест подсчёта ошибок."""
    data = """2024-01-01;food;apple;10;2
плохая строка
2024-01-02;tech;mouse;100;1
"""
    f = StringIO(data)
    assert count_errors(f) == 1


def test_read_purchases_skips_bad_lines():
    """Тест пропуска некорректных строк."""
    data = """2024-01-01;food;apple;10;2
плохая строка
2024-01-02;tech;mouse;100;1
"""
    f = StringIO(data)
    purchases = read_purchases(f)
    assert len(purchases) == 2
    assert purchases[0]["name"] == "apple"
    assert purchases[1]["name"] == "mouse"