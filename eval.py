import json
import time

from brain import analyze

samples = json.load(open("samples.json", encoding="utf-8"))
rows = []

for s in samples:
    start = time.time()
    r = analyze(s["text"])
    secs = round(time.time() - start, 1)
    ok = r["verdict"] == s["expected"]
    rows.append({
        "id": s["id"], "lang": s["lang"], "expected": s["expected"],
        "got": r["verdict"], "correct": ok, "seconds": secs,
        "error": r.get("error", ""),
        "reading_urdu": r["reading_urdu"], "reason_urdu": r["reason_urdu"],
    })
    print(("OK " if ok else "XX "), s["id"], s["lang"], "| expected:", s["expected"],
          "| got:", r["verdict"], "|", secs, "s")
    time.sleep(1)  # be gentle with the free tier

scams = [x for x in rows if x["expected"] == "scam"]
safes = [x for x in rows if x["expected"] == "safe"]
errors = [x for x in rows if x["error"]]

print()
print("RESULTS (20 made-up messages)")
print("Overall correct:   ", sum(x["correct"] for x in rows), "/ 20")
print("Scams caught:      ", sum(x["correct"] for x in scams), "/ 10")
print("Safe passed:       ", sum(x["correct"] for x in safes), "/ 10")
print("Said 'unsure':     ", sum(x["got"] == "unsure" for x in rows))
print("Failed AI calls:   ", len(errors))
print("Average seconds:   ", round(sum(x["seconds"] for x in rows) / len(rows), 1))
print("Wrong answers:     ", [x["id"] for x in rows if not x["correct"]])

json.dump(rows, open("eval_results.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("Saved details to eval_results.json")