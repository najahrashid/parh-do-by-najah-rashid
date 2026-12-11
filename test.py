from groq import Groq

client = Groq()  # finds GROQ_API_KEY by itself

reply = client.chat.completions.create(
    model="openai/gpt-oss-120b",
    messages=[
        {"role": "user", "content": "Write one short sentence in simple Urdu warning someone never to share their OTP."}
    ],
)
print(reply.choices[0].message.content)