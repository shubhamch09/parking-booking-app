import razorpay
from app.core.config import settings

client = razorpay.Client(auth=(settings.razorpay_key, settings.razorpay_secret))

def create_order(amount: float, currency: str = "INR"):
    """
    Create a Razorpay order for the given amount.
    Amount should be in rupees.
    """
    data = {
        "amount": int(amount * 100),  # Amount in paisa
        "currency": currency,
        "payment_capture": 1
    }
    order = client.order.create(data=data)
    return order

def verify_payment(razorpay_order_id: str, razorpay_payment_id: str, razorpay_signature: str) -> bool:
    """
    Verify the payment signature.
    """
    params_dict = {
        'razorpay_order_id': razorpay_order_id,
        'razorpay_payment_id': razorpay_payment_id,
        'razorpay_signature': razorpay_signature
    }
    try:
        client.utility.verify_payment_signature(params_dict)
        return True
    except:
        return False
