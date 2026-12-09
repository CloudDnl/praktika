from decimal import Decimal, ROUND_HALF_UP
from config import (
    DISCOUNT_TIERS, DELIVERY_PRICE_PER_KM, SMALL_LOAD_THRESHOLD,
    SMALL_LOAD_FEE, EXCISE_PER_LITRE, VAT_CHANGE_DATE,
    VAT_BEFORE_CHANGE, VAT_FROM_CHANGE, VAT_EXEMPT,
)


def round2(x):
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def get_discount_rate(volume):
    for threshold, rate in DISCOUNT_TIERS:
        if volume > threshold:
            return rate
    return Decimal("0")


def get_vat_rate(client, delivery_date, vat_override=None):
    if client == "EXEMPT":
        return VAT_EXEMPT
    if vat_override is not None:
        return vat_override
    if delivery_date < VAT_CHANGE_DATE:
        return VAT_BEFORE_CHANGE
    return VAT_FROM_CHANGE



def calculate_delivery(fuel_type, client, delivery_date, volume, distance,
                       base_price, vat_override=None,
                       gasoline_excise_override=None):

    discount_rate = get_discount_rate(volume)
    net = round2(volume * base_price * (1 - discount_rate))

    logistics = round2(distance * DELIVERY_PRICE_PER_KM) #TODO
    if volume < SMALL_LOAD_THRESHOLD:
        logistics = logistics + SMALL_LOAD_FEE
    
    excise_rate = EXCISE_PER_LITRE[fuel_type]
    if fuel_type == "GASOLINE" and gasoline_excise_override is not None:
        excise_rate = gasoline_excise_override
    excise = round2(volume * excise_rate)

    vat_rate = get_vat_rate(client, delivery_date, vat_override)
    vat = round2((net + logistics + excise) * vat_rate)

    total_tax = excise + vat
    grand_total = net + logistics + total_tax

    return {
        "net": net,
        "logistics": logistics,
        "excise": excise,
        "vat": vat,
        "total_tax": total_tax,
        "grand_total": grand_total,
    }



