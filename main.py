import json
import os
import re
from datetime import datetime
from decimal import Decimal, InvalidOperation

from config import CLIENT_TYPES, EXCISE_PER_LITRE
from pricing import calculate_delivery

NAME = "Danielius_Pavlovičius"
REQUIRED_FIELDS = ("id", "type", "client", "date", "volume", "distance", "basePrice")


def load_shipments():
    with open("shipments.json", encoding="utf-8") as f:
        return json.load(f, parse_float=Decimal, parse_int=Decimal)


def parse_date(text):
    if not isinstance(text, str):
        return None

    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
        fmt = "%Y-%m-%d"
    elif re.fullmatch(r"\d{2}/\d{2}/\d{4}", text):
        fmt = "%d/%m/%Y"
    else:
        return None

    try:
        return datetime.strptime(text, fmt).date()
    except ValueError:
        return None


def ask_number(prompt):
    while True:
        try:
            text = input(prompt)
        except EOFError:
            return None

        try:
            value = Decimal(text.strip())
        except InvalidOperation:
            print("Error: not a number, try again.")
            continue

        if not value.is_finite() or value < 0:
            print("Error: must be a number of 0 or more, try again.")
            continue

        return value


def validate(rec, seen_ids):
    if not isinstance(rec, dict):
        return "MISSING_FIELD"

    rec_id = rec.get("id")
    if rec_id is not None and not isinstance(rec_id, str):
        return "MISSING_FIELD"
    if rec_id is not None:
        if rec_id in seen_ids:
            return "DUPLICATE_ID"
        seen_ids.add(rec_id)

    for field in REQUIRED_FIELDS:
        if rec.get(field) is None:
            return "MISSING_FIELD"

    fuel_type = rec["type"]
    if not isinstance(fuel_type, str) or fuel_type.strip().upper() not in EXCISE_PER_LITRE:
        return "UNKNOWN_TYPE"

    client = rec["client"]
    if not isinstance(client, str) or client.strip().upper() not in CLIENT_TYPES:
        return "UNKNOWN_CLIENT"

    if parse_date(rec["date"]) is None:
        return "INVALID_DATE"

    volume, distance, base_price = rec["volume"], rec["distance"], rec["basePrice"]
    for value in (volume, distance, base_price):
        if not isinstance(value, Decimal):
            return "INVALID_VALUE"
    if volume <= 0 or distance < 0 or base_price < 0:
        return "INVALID_VALUE"

    return None


def split_records(shipments):
    seen_ids = set()
    records = []
    errors = []
    for rec in shipments:
        code = validate(rec, seen_ids)
        if code:
            rec_id = rec.get("id") if isinstance(rec, dict) else None
            errors.append((rec_id if isinstance(rec_id, str) else "", code))
            continue
        records.append({
            "id": rec["id"],
            "fuel_type": rec["type"].strip().upper(),
            "client": rec["client"].strip().upper(),
            "date": parse_date(rec["date"]),
            "volume": rec["volume"],
            "distance": rec["distance"],
            "base_price": rec["basePrice"],
        })
    return records, errors


def write_errors(errors):
    with open("output/errors.csv", "w", encoding="utf-8", newline="") as f:
        f.write(NAME + "\n")
        f.write("ShipmentID,ErrorCode\n")
        for shipment_id, code in errors:
            f.write(f"{shipment_id},{code}\n")


def write_prices(path, records, vat_override=None, gasoline_excise_override=None):
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(NAME + "\n")
        f.write("ShipmentID,NetFuelPrice,LogisticsCost,TotalTax,GrandTotal\n")
        for rec in records:
            r = calculate_delivery(rec["fuel_type"], rec["client"], rec["date"],
                                   rec["volume"], rec["distance"], rec["base_price"],
                                   vat_override=vat_override,
                                   gasoline_excise_override=gasoline_excise_override)
            f.write(f"{rec['id']},{r['net']},{r['logistics']},"
                    f"{r['total_tax']},{r['grand_total']}\n")


def main():
    shipments = load_shipments()
    os.makedirs("output", exist_ok=True)

    records, errors = split_records(shipments)
    write_errors(errors)
    write_prices("output/task1.csv", records)

    vat_percent = ask_number("Enter custom VAT rate for Private clients (%): ")
    if vat_percent is None:
        return
    excise = ask_number("Enter custom Excise rate for Gasoline: ")
    if excise is None:
        return

    write_prices("output/task2.csv", records,
                 vat_override=vat_percent / 100,
                 gasoline_excise_override=excise)


if __name__ == "__main__":
    main()