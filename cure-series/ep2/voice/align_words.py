"""Script spelling for the Whisper word timings: align words.json to the narration text (difflib), keep timings."""
import json, re, difflib
lines = json.load(open("lines.json")); W = json.load(open("words.json"))
script = [w for l in lines for w in l["text"].split()]
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
a = [norm(w["w"]) for w in W]; b = [norm(w) for w in script]
out = []
for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
    if op == "equal":
        for k in range(i2 - i1): out.append({**W[i1 + k], "w": script[j1 + k]})
    elif j2 > j1 and i2 > i1:  # spread the script words over the heard span
        s, e = W[i1]["s"], W[i2 - 1]["e"]; n = j2 - j1
        for k in range(n): out.append({"w": script[j1 + k], "s": round(s + (e - s) * k / n, 3), "e": round(s + (e - s) * (k + 1) / n, 3), "i": W[i1]["i"]})
    elif j2 > j1:  # unheard script words: squeeze after the previous word
        p = out[-1]["e"] if out else 0
        for k in range(j2 - j1): out.append({"w": script[j1 + k], "s": round(p + 0.1 * k, 3), "e": round(p + 0.1 * (k + 1), 3), "i": -1})
json.dump(out, open("words_cap.json", "w"), indent=0)
print(len(W), "heard ->", len(out), "script words;", " ".join(w["w"] for w in out[:30]))
