import json
import os
from brain import analyze
from voice import speak

samples = json.load(open("samples.json", encoding="utf-8"))
s = samples[0]  # the fake lottery scam

r = analyze(s["text"])
full = r["reading_urdu"] + " ... " + r["reason_urdu"]

path = speak(full)
print("Saved:", path)
os.startfile(path)  # plays it with your default audio app (Windows)