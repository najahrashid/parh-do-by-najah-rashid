import json
from brain import analyze

samples = json.load(open("samples.json", encoding="utf-8"))

# first 3 scams and first 3 safe messages
picks = [s for s in samples if s["expected"] == "scam"][:3] + \
        [s for s in samples if s["expected"] == "safe"][:3]

for s in picks:
    result = analyze(s["text"])
    mark = "OK " if result["verdict"] == s["expected"] else "XX "
    print(mark, s["id"], "expected:", s["expected"], "| got:", result["verdict"])
    print("   reading:", result["reading_urdu"])
    print("   reason: ", result["reason_urdu"])
    if "error" in result:
        print("   ERROR:", result["error"])
    print()