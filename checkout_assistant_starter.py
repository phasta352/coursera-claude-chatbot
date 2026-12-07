# checkout_assistant_solution.py
# Completed solution for the activity "Add a Payment Verification Tool"
# (SC 1, Module 2: Build Responsive API Requests).
#
# Kestrel Commerce, Cairnway Outfitters, and the test orders are fictional,
# and every record in payments_mock.py is synthetic. This content reflects
# the Claude API and Anthropic SDK (Python) as of September 2026.
#
# Each run makes a small number of paid API calls on your account.

import json
import sys
from pathlib import Path

import anthropic

# Also look one folder up when run from solution/.
sys.path.append(str(Path(__file__).resolve().parent.parent))
from payments_mock import PaymentLookupError, verify_payment  # noqa: E402

MODEL = "claude-sonnet-5-5"  # Change the model in one place only.
MAX_ITERATIONS = 5  # The most loop passes allowed for one order.

client = anthropic.Anthropic()  # Reads ANTHROPIC_API_KEY from the environment.

# The system prompt is ready. It tells Claude when to call the tool and the
# exact JSON shape its final reply must use.
SYSTEM_PROMPT = """You are the checkout assistant for Cairnway Outfitters, an outdoor-gear store.
Before you decide on any order, call the verify_payment tool to check its payment status.
Never guess a payment status.

Decide as follows:
- If the status is "paid", the decision is "approve".
- If the status is "pending", the decision is "hold".
- If the status is "declined", the decision is "reject".
- If the tool returns an error, or the status is anything else, set payment_status to "unknown" and the decision to "manual_review".

Your final reply must be only a JSON object with exactly these three keys:
{"order_id": "<the order ID>", "payment_status": "<status>", "decision": "<decision>"}
Don't add any other text."""


# Task 1: describe the tool so Claude knows what it does and when to use it.
TOOLS = [
    {
        "name": "verify_payment",
        "description": (
            "Check the payment status of one Cairnway Outfitters order in the payment system. "
            "Use it before you decide whether to approve, hold, or review an order."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {
                    "type": "string",
                    "description": "The order ID, such as CW-30001",
                }
            },
            "required": ["order_id"],
        },
    }
]


def run_tool(name, tool_input):
    """Task 3: run one tool call and return (content string, is_error flag)."""
    if name != "verify_payment":
        return json.dumps({"error": f"Unknown tool: {name}"}), True
    try:
        record = verify_payment(tool_input["order_id"])
    except PaymentLookupError as exc:
        return json.dumps({"error": str(exc)}), True
    # Send only what Claude needs. Card and billing details stay in your system.
    return json.dumps({"order_id": record["order_id"], "status": record["status"]}), False


def check_order(order_id):
    """Task 2: run the tool-use loop for one order and return the final reply."""
    messages = [
        {"role": "user", "content": f"Check order {order_id} and decide whether to approve it."}
    ]
    for _ in range(MAX_ITERATIONS):
        response = client.messages.create(
            model=MODEL,
            max_tokens=300,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
        )
        if response.stop_reason != "tool_use":
            return "".join(block.text for block in response.content if block.type == "text")
        # Keep Claude's whole reply, including its tool_use blocks.
        messages.append({"role": "assistant", "content": response.content})
        results = []
        for block in response.content:
            if block.type == "tool_use":
                content, is_error = run_tool(block.name, block.input)
                results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,  # Must match the request it answers.
                        "content": content,
                        "is_error": is_error,
                    }
                )
        # Every result goes back together, in one user message.
        messages.append({"role": "user", "content": results})
    raise RuntimeError(f"No final answer for {order_id} after {MAX_ITERATIONS} iterations.")


def parse_verdict(text):
    """Parse Claude's final reply as JSON. Code fences around the JSON are removed first."""
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`").strip()
        if cleaned.lower().startswith("json"):
            cleaned = cleaned[4:].strip()
    return json.loads(cleaned)


def load_orders():
    """Read the three test order IDs from test_orders.json."""
    path = Path(__file__).with_name("test_orders.json")
    if not path.exists():  # Also look one folder up when run from solution/.
        path = Path(__file__).resolve().parent.parent / "test_orders.json"
    return json.loads(path.read_text(encoding="utf-8"))["orders"]


def main():
    for order_id in load_orders():
        verdict = parse_verdict(check_order(order_id))
        # Print only the verdict. No amount, card, or billing details are printed.
        print(json.dumps(verdict))


if __name__ == "__main__":
    main()
