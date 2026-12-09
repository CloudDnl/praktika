import json
import os
import re
from datetime import datetime
from decimal import Decimal

from config import CLIENT_TYPES, EXCISE_PER_LITRE
from pricing import calculate_delivery

NAME = "Danielius_Pavlovičius"  # TODO: your real name, in this format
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


def main():
    shipments = load_shipments()
    os.makedirs("output", exist_ok=True)
    errors = []
    seen_ids = set()

    with open("output/task1.csv", "w", encoding="utf-8", newline="") as f:
        f.write(NAME + "\n")
        f.write("ShipmentID,NetFuelPrice,LogisticsCost,TotalTax,GrandTotal\n")
        for rec in shipments:
            code = validate(rec, seen_ids)
            if code:
                errors.append((rec.get("id") or "", code))
                continue

            shipment_id = rec["id"]
            fuel_type = rec["type"].strip().upper()
            client = rec["client"].strip().upper()
            delivery_date = parse_date(rec["date"])
            volume = rec["volume"]
            distance = rec["distance"]
            base_price = rec["basePrice"]

            r = calculate_delivery(fuel_type, client, delivery_date,
                                   volume, distance, base_price)

            f.write(f"{shipment_id},{r['net']},{r['logistics']},"
                    f"{r['total_tax']},{r['grand_total']}\n")

    with open("output/errors.csv", "w", encoding="utf-8", newline="") as ef:
        ef.write(NAME + "\n")
        ef.write("ShipmentID,ErrorCode\n")
        for shipment_id, code in errors:
            ef.write(f"{shipment_id},{code}\n")


def validate(rec, seen_ids):

    rec_id = rec.get("id")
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
        if not isinstance(value, Decimal):      # text, bool, list, etc.
            return "INVALID_VALUE"
    if volume <= 0 or distance < 0 or base_price < 0:
        return "INVALID_VALUE"

    return None


main()
