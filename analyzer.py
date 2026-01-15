import io
from pathlib import Path


def parse_line(line):
    """Парсит строку с данными о покупке."""
    line = line.strip()
    if not line:
        return None

    parts = line.split(";")
    if len(parts) != 5:
        return None

    date, category, name, price_str, qty_str = [p.strip() for p in parts]

    try:
        price = float(price_str)
        qty = int(float(qty_str))
        if price < 0 or qty < 0:
            return None
    except Exception:
        return None

    return {
        "date": date,
        "category": category,
        "name": name,
        "price": price,
        "qty": qty
    }


def read_purchases(lines):
    """Читает и парсит список строк с покупками."""
    return [p for line in lines if (p := parse_line(line)) is not None]


def count_errors(lines):
    """Считает количество некорректных строк."""
    return sum(1 for line in lines if parse_line(line) is None)


def total_spent(purchases):
    """Вычисляет общую сумму покупок."""
    return sum(p["price"] * p["qty"] for p in purchases)


def spent_by_category(purchases):
    """Группирует расходы по категориям."""
    result = {}
    for p in purchases:
        amount = p["price"] * p["qty"]
        result[p["category"]] = result.get(p["category"], 0) + amount
    return result


def top_n_expensive(purchases, n=3):
    """Возвращает N самых дорогих покупок."""
    with_totals = [{"total": p["price"] * p["qty"], **p} for p in purchases]
    sorted_purchases = sorted(with_totals, key=lambda x: x["total"], reverse=True)
    return sorted_purchases[:n]


def write_report(purchases, errors, output_file):
    """Записывает отчет в файл."""
    output_file.write(f"Валидных строк: {len(purchases)}\n")
    output_file.write(f"Ошибок: {errors}\n\n")

    total = total_spent(purchases)
    output_file.write(f"Общая сумма: {total:.2f}\n\n")

    output_file.write("По категориям:\n")
    categories = spent_by_category(purchases)
    for cat, amount in sorted(categories.items(), key=lambda x: x[1], reverse=True):
        output_file.write(f"  - {cat}: {amount:.2f}\n")

    output_file.write("\nТоп покупок:\n")
    for i, p in enumerate(top_n_expensive(purchases, 3), 1):
        amount = p["price"] * p["qty"]
        output_file.write(f"{i}. {p['name']} | {p['category']} | {amount:.2f}\n")