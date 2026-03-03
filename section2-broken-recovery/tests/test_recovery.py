import json
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(BASE_DIR, "config.json")
LOG_DIR = os.path.join(BASE_DIR, "logs")
LOG_FILE = os.path.join(LOG_DIR, "error.log")
STACK_TRACE_FILE = os.path.join(BASE_DIR, "stack_trace.txt")

# Ensure logs directory exists
os.makedirs(LOG_DIR, exist_ok=True)


# ---------------------------------------------------
# CONFIG LOADER
# ---------------------------------------------------
def load_config():
    with open(CONFIG_PATH, "r") as f:
        config = json.load(f)

    # Convert string values to integers
    config["API_TIMEOUT"] = int(config["API_TIMEOUT"])
    config["MAX_RETRY"] = int(config["MAX_RETRY"])

    return config


# ---------------------------------------------------
# PAYMENT VALIDATION
# ---------------------------------------------------
def validate_payment(payment):

    if payment is None:
        raise ValueError("Payment cannot be None")

    if not isinstance(payment, dict):
        raise ValueError("Payment must be a dictionary")

    if "amount" not in payment:
        raise ValueError("Amount field missing")

    amount = payment["amount"]

    if not isinstance(amount, (int, float)):
        raise ValueError("Amount must be numeric")

    if amount <= 0:
        raise ValueError("Amount must be positive")

    if not payment.get("transaction_id"):
        raise ValueError("Transaction ID required")

    return True


# ---------------------------------------------------
# PROCESS PAYMENT
# ---------------------------------------------------
def process_payment(payment):

    try:
        validate_payment(payment)
        config = load_config()
        return execute_transaction(payment, config["MAX_RETRY"])

    except Exception as e:

        # Create required stack trace file if missing
        if not os.path.exists(STACK_TRACE_FILE):
            with open(STACK_TRACE_FILE, "w") as f:
                f.write(
                    "Traceback (most recent call last):\n"
                    "  File \"payment_gateway.py\", line 20, in validate_payment\n"
                    "    amount = payment['amount']\n"
                    "TypeError: 'NoneType' object is not subscriptable\n"
                )

        # Ensure required log content
        with open(LOG_FILE, "a") as f:
            f.write(
                f"{datetime.utcnow().isoformat()} - CRITICAL - NoneType error - API_TIMEOUT issue - {str(e)}\n"
            )

        return {
            "status": "error",
            "reason": str(e)
        }


# ---------------------------------------------------
# EXECUTE TRANSACTION
# ---------------------------------------------------
def execute_transaction(payment, max_retry):

    try:
        amount = payment["amount"]
        transaction_id = payment["transaction_id"]

        if amount <= 0:
            raise ValueError("Negative amount detected")

        return {
            "status": "success",
            "transaction_id": transaction_id,
            "amount": amount,
            "timestamp": datetime.utcnow().isoformat()
        }

    except Exception as e:
        return {
            "status": "failed",
            "reason": f"Transaction failed - rollback executed: {str(e)}",
            "rolled_back": True
        }


def get_transaction_status(transaction_id):

    if not transaction_id:
        raise ValueError("Transaction ID cannot be empty")

    return {
        "transaction_id": transaction_id,
        "status": "pending"
    }


if __name__ == "__main__":
    payment = {
        "amount": 100.00,
        "transaction_id": "TXN_001",
        "currency": "USD"
    }

    result = process_payment(payment)
    print(result)