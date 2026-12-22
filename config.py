"""GreenBasket application configuration."""
from decimal import Decimal

TAX_RATE = Decimal("0.05")
MEMBERSHIP_DISCOUNTS = {"none": Decimal("0"), "silver": Decimal("0.03"), "gold": Decimal("0.07"), "platinum": Decimal("0.10")}
EXPIRY_WARNING_DAYS = 14
DATA_DIR = "data"
