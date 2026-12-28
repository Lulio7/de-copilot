"""Validation rules for the daily sales file. No database access here."""
import csv
from collections import Counter
from datetime import date
from decimal import Decimal, InvalidOperation

COLUMNS = ["order_code", "customer_id", "product_id", "quantity", "total_amount", "sold_at"]


class FileError(Exception):
    """The whole file is unusable, so the run must fail."""


def read_rows(path):
    """Read the CSV keeping every value as text."""
    with open(path, newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        if sorted(reader.fieldnames or []) != sorted(COLUMNS):
            raise FileError(f"expected columns {COLUMNS}, got {reader.fieldnames}")
        rows = list(reader)
    if not rows:
        raise FileError("file has no rows")
    return rows


def parse_row(row):
    """Convert text to real types. Raise ValueError if that is not possible."""
    if None in row or any(not (row[column] or "").strip() for column in COLUMNS):
        raise ValueError("missing or extra field")
    try:
        total = Decimal(row["total_amount"])
    except InvalidOperation as error:
        raise ValueError("total_amount is not a number") from error
    if not total.is_finite():
        raise ValueError("total_amount is not a number")
    return {
        "order_code": row["order_code"].strip(),
        "customer_id": int(row["customer_id"]),
        "product_id": int(row["product_id"]),
        "quantity": int(row["quantity"]),
        "total_amount": total,
        "sold_at": date.fromisoformat(row["sold_at"]),
    }


def check_rules(order, prices, customer_ids, today):
    """Return the first broken business rule, or None if the order is valid."""
    if order["quantity"] <= 0:
        return "non_positive_quantity"
    if order["product_id"] not in prices:
        return "unknown_product"
    if order["customer_id"] not in customer_ids:
        return "unknown_customer"
    if order["total_amount"] != order["quantity"] * prices[order["product_id"]]:
        return "inconsistent_total"
    if order["sold_at"] > today:
        return "future_date"
    return None


def validate(rows, prices, customer_ids, today):
    """Split raw rows into (valid orders, rejected rows with their reason)."""
    codes = Counter((row["order_code"] or "").strip() for row in rows)
    valid, rejected = [], []
    for row in rows:
        try:
            order = parse_row(row)
        except ValueError:
            rejected.append((row, "invalid_format"))
            continue
        if codes[order["order_code"]] > 1:
            reason = "duplicate_in_file"
        else:
            reason = check_rules(order, prices, customer_ids, today)
        if reason:
            rejected.append((row, reason))
        else:
            valid.append(order)
    return valid, rejected