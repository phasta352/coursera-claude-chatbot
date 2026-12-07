# payments_mock.py
# Mock payment system for the activity "Add a Payment Verification Tool"
# (SC 1, Module 2: Build Responsive API Requests).
#
# Every record in this file is synthetic. Cairnway Outfitters, the orders,
# the billing names, and the card digits are fictional.
#
# In a real app, verify_payment() would call your payment service. Here, it
# reads from a small dictionary. You don't need to change this file.
#
# Notice that each record holds more than Claude needs: an amount, the last
# four digits of a card, and a billing name. Only the order ID and status
# may reach Claude.


class PaymentLookupError(Exception):
    """Raised when the payment system has no record for an order ID."""


_PAYMENT_RECORDS = {
    "CW-30001": {
        "order_id": "CW-30001",
        "status": "paid",
        "amount": 249.00,
        "currency": "USD",
        "card_last4": "4417",
        "billing_name": "Priya Raman",
    },
    "CW-30002": {
        "order_id": "CW-30002",
        "status": "pending",
        "amount": 89.50,
        "currency": "USD",
        "card_last4": "9032",
        "billing_name": "Tomás Reyes",
    },
}


def verify_payment(order_id):
    """Return the full payment record for one order.

    Raises PaymentLookupError if the payment system has no record for the ID.
    """
    record = _PAYMENT_RECORDS.get(order_id)
    if record is None:
        raise PaymentLookupError(f"No payment record for order {order_id}")
    return dict(record)  # Return a copy so callers can't change the stored record.
