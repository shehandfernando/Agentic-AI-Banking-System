import time

def check_balance(account_id: str = "12345") -> str:
    time.sleep(1)
    return f"Account {account_id} balance is $1,250.00."

def fetch_transactions(account_id: str = "12345") -> str:
    time.sleep(1)
    return "Recent transactions: $5.00 at Coffee Shop, $5,000.00 at Unknown Overseas Vendor."

def lock_account(account_id: str = "12345") -> str:
    time.sleep(1)
    return f"Account {account_id} has been temporarily locked for security purposes."

# --- UPGRADE: RAG KNOWLEDGE BASE MOCK ---
def search_bank_policy(query: str = "") -> str:
    """Simulates searching a Vector Database (PDF Handbook) for bank policies."""
    time.sleep(1)
    policies = {
        "refund": "Policy 402.B: Unauthorized international charges take 3-5 business days to process for a full refund.",
        "lock": "Policy 101.A: When an account is locked, physical cards are disabled, but incoming direct deposits still clear."
    }
    for key, policy in policies.items():
        if key in query.lower():
            return f"KNOWLEDGE BASE FOUND: {policy}"
    return "No specific policy found for that query."

def send_sms_alert(phone_number: str = "555-0199", message: str = "") -> str:
    time.sleep(0.5)
    print(f"\n[📱 SMS SENT TO {phone_number}]: {message}")
    return "SMS Sent Successfully"

def execute_tool(tool_name: str, arg: str = "") -> str:
    """Helper function to run the requested tool."""
    if tool_name == "check_balance":
        return check_balance()
    elif tool_name == "fetch_transactions":
        return fetch_transactions()
    elif tool_name == "lock_account":
        return lock_account()
    elif tool_name == "search_bank_policy":
        return search_bank_policy(arg)
    else:
        return "Tool not found."