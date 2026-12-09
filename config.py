# config.py: every rate, limit and date that changes a rate lives here.
from datetime import date
from decimal import Decimal

# Discount tiers: (volume must be strictly over this, discount rate).
# Checked from the highest tier down; first match wins.
DISCOUNT_TIERS = [
    (Decimal("20000"), Decimal("0.10")),
    (Decimal("5000"), Decimal("0.05")),
]

DELIVERY_PRICE_PER_KM = Decimal("1.80")

# Small load fee applies when volume is strictly under the threshold.
SMALL_LOAD_THRESHOLD = Decimal("1000")
SMALL_LOAD_FEE = Decimal("150.00")

# Excise per litre. The keys are also the list of valid fuel types.
EXCISE_PER_LITRE = {
    "GASOLINE": Decimal("0.47"),
    "DIESEL": Decimal("0.33"),
    "LPG": Decimal("0.18"),
}

# VAT. EXEMPT clients always pay 0.
VAT_CHANGE_DATE = date(2024, 1, 1)
VAT_BEFORE_CHANGE = Decimal("0.21")  # date before 2024-01-01
VAT_FROM_CHANGE = Decimal("0.23")    # date from 2024-01-01
VAT_EXEMPT = Decimal("0")
CLIENT_TYPES = {"PRIVATE", "EXEMPT"}

# Bonus 2: late payment interest.
PAYMENT_TERM_DAYS = 30
REPORT_DATE = date(2024, 7, 20)
INTEREST_CHANGE_DATE = date(2024, 7, 1)
INTEREST_BEFORE_CHANGE = Decimal("0.12")  # days before 2024-07-01
INTEREST_FROM_CHANGE = Decimal("0.09")    # days from 2024-07-01
DAYS_IN_YEAR = 365