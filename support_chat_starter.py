# support_chat_starter.py
# Starter script for the activity "Build a Support Chatbot Conversation"
# (SC 1, Module 1: Build Responsive API Requests).
#
# Kestrel Commerce, Cairnway Outfitters, the order, and the customer script
# are fictional and synthetic. This content reflects the Claude API and
# Anthropic SDK (Python) as of September 2026.
#
# The script runs as it is, but the chatbot forgets each turn as soon as it
# answers. Complete Tasks 1, 2, and 3 to fix it.

import json
from pathlib import Path

import anthropic

MODEL = "claude-sonnet-5-5"  # Change the model in one place only.
END_MARKER = "[[END]]"  # Claude should stop generating here.

client = anthropic.Anthropic()  # Reads ANTHROPIC_API_KEY from the environment.

SYSTEM_PROMPT = "You are to act as a persona, called Cairnway Support. " \
"Your job is to assist customers with their order inquireies. " \
"Answer is 80 words of less, and keep the conversation polite."


def ask_claude(history):
    """Send the conversation to Claude and return the response."""
    return client.messages.create(
        model=MODEL,
        max_tokens=300,
        system=SYSTEM_PROMPT,
        messages=history,
        stop_sequences=[END_MARKER],
    )


def reply_text(response):
    """Join the text blocks in a response into one string."""
    return "".join(block.text for block in response.content if block.type == "text")


def main():
    script_path = Path(__file__).with_name("customer_script.json")
    customer_turns = json.loads(script_path.read_text(encoding="utf-8"))["turns"]
    history=[]
    for turn in customer_turns:
        history.append({"role": "user", "content": turn})
        response = ask_claude(history)
        text = reply_text(response)
        history.append({"role": "assistant", "content": text})
        print(f"Customer: {turn}")
        print(f"Cairnway Support: {text}")
        print(f"(stop_reason: {response.stop_reason}, stop_sequence: {response.stop_sequence})")
        print()
    return history

if __name__ == "__main__":
    main()
