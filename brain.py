import json
from groq import Groq

client = Groq()  # finds GROQ_API_KEY by itself

MODEL = "openai/gpt-oss-120b"

SYSTEM_PROMPT = """You are Parh Do, a helper for people in Pakistan who cannot comfortably read messages on their phone. You receive one message (Urdu script, Roman Urdu, or English). Do two things: explain what it says, and judge whether it is a scam.

Reply with ONLY a JSON object with exactly these keys:
- "verdict": one of "scam", "safe", "unsure"
- "reading_urdu": what the message says, in very simple spoken Urdu (Urdu script), 1 to 3 short sentences, as if explaining to a grandparent
- "reason_urdu": why you chose that verdict, in simple Urdu script, 1 or 2 short sentences, and one clear action the person should take

How to judge:
- "scam" if the message asks for money, an OTP/PIN/password/card code, a CNIC number, or a link click, especially with urgency, threats, prizes, or secrecy. Fake government payments (BISP, Ehsaas), fake account blocking, "send money back", and job-fee requests are scams.
- "safe" if it is ordinary: a family message, a bill reminder with no request for secrets, an appointment reminder, or an OTP message that only warns the person NOT to share the code.
- "unsure" if you truly cannot tell. Then say in the reason to ask a trusted person or call the official helpline of the company.
- Never be certain beyond what the text shows. Do not invent details that are not in the message.
- Use only simple, everyday Urdu words. No English words except names like OTP, JazzCash, Easypaisa.
- Never tell the person to share an OTP, PIN, or CNIC.
"""


def _parse(text):
    """Pull the JSON object out of the model's reply, even if it adds extra text."""
    start = text.find("{")
    end = text.rfind("}")
    return json.loads(text[start:end + 1])


def analyze(message):
    """Takes a message string. Returns a dict with verdict, reading_urdu, reason_urdu."""
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": "Message:\n" + message},
    ]
    try:
        try:
            reply = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                temperature=0.2,
                response_format={"type": "json_object"},
            )
        except Exception:
            # some models don't support JSON mode, so try again without it
            reply = client.chat.completions.create(
                model=MODEL, messages=messages, temperature=0.2
            )
        data = _parse(reply.choices[0].message.content)
        verdict = str(data.get("verdict", "unsure")).lower().strip()
        if verdict not in ("scam", "safe", "unsure"):
            verdict = "unsure"
        return {
            "verdict": verdict,
            "reading_urdu": data.get("reading_urdu", ""),
            "reason_urdu": data.get("reason_urdu", ""),
        }
    except Exception as e:
        return {
            "verdict": "unsure",
            "reading_urdu": "",
            "reason_urdu": "معذرت، میں اس پیغام کو نہیں سمجھ سکا۔ کسی قابل بھروسہ شخص سے پوچھ لیں۔",
            "error": str(e),
        }