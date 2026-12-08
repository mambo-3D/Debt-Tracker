# Import Decimal for accurate financial calculations.
from decimal import Decimal, InvalidOperation


# Define the smallest supported currency unit.
CENT = Decimal("0.01")


# Convert a money amount into integer minor units.
def to_minor_units(amount):

    try:

        # Convert the supplied value into Decimal.
        value = Decimal(str(amount))

    except InvalidOperation:

        # Reject values that cannot represent money.
        raise ValueError("Enter a valid monetary amount.")

    # Reject infinity and NaN.
    if not value.is_finite():
        raise ValueError("Amount must be a finite number.")

    # Reject zero and negative amounts.
    if value <= 0:
        raise ValueError("Amount must be greater than zero.")

    # Limit amounts to two decimal places.
    normalized = value.quantize(CENT)

    # Reject values with more than two meaningful decimals.
    if normalized != value:
        raise ValueError("Maximum precision is two decimal places.")

    # Convert KES into integer cents.
    return int(normalized * 100)


# Convert integer minor units back into Decimal.
def from_minor_units(amount_minor):

    # Divide by 100 to restore the currency amount.
    return Decimal(amount_minor) / 100
