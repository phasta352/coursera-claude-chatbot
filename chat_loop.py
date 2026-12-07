import anthropic

MODEL = "claude-sonnet-5-5"  # Change the model in one place only.
END_MARKER = "[[END]]"

client = anthropic.Anthropic()  # Reads ANTHROPIC_API_KEY from the environment.

SYSTEM_PROMPT = (
    "You are Kestrel Help, an assistant for merchants who use the Kestrel store dashboard. "
    "Answer in three sentences or fewer, in plain language. "
    f"When your answer is complete, write {END_MARKER}."
)

def send(history):
    """Send the full history and return Claude's response."""
    if not history or history[-1]["role"] != "user":
        raise ValueError("The history must end with a user message.")
    return client.messages.create(
        model=MODEL,
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=history,
        stop_sequences=[END_MARKER],
    )

def reply_text(response):
    """Join the text blocks in a response into one string."""
    return "".join(block.text for block in response.content if block.type == "text")


def chat(questions):
    history = []
    for question in questions:
        history.append({"role": "user", "content": question})
        response = send(history)
        answer = reply_text(response).strip()
        history.append({"role": "assistant", "content": answer})
        print(f"You: {question}")
        print(f"Kestrel Help: {answer}")
        print(f"  (stop_reason: {response.stop_reason}, stop_sequence: {response.stop_sequence})")
    return history

turns = [
"How do I create a discount code?",

"Can it expire on its own?",

"Which feature were we just talking about?"]

final_history = chat(turns)
print(f"Messages in history: {len(final_history)}")