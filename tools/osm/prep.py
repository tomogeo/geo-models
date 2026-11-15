import json, re, math
out = json.load(open("proj.json", encoding="utf-8"))
nm = lambda p: p["t"].get("name", "")
def dedupe(L, r):
    L = sorted(L, key=lambda p: p["type"] == "node")  # 有畫範圍的優先
    keep = []
    for p in L:
        if all(math.hypot(p["x"] - q["x"], p["y"] - q["y"]) > r for q in keep): keep.append(p)
    return keep
sm = [p for p in out["sm"] if p["inn"]]
hm = [p for p in out["hm"] if p["inn"]]
hm_drop = [nm(p) for p in hm if re.match(r"ch[ợo]\b", nm(p), re.I)]
hm = [p for p in hm if not re.match(r"ch[ợo]\b", nm(p), re.I)]
med_all = [p for p in out["med"] if p["inn"]]
isbv = lambda p: re.search(r"b[ệe]nh vi[ệe]n|hospital", nm(p) + " " + p["t"].get("name:en", ""), re.I) and not re.search(r"ph[òo]ng kh[áa]m|clinic|th[úu] y|th[ẩa]m m[ỹy]", nm(p), re.I)
wiki = lambda p: "wikidata" in p["t"] or "wikipedia" in p["t"]
med = [p for p in med_all if isbv(p) and wiki(p)]
print("wiki but not counted:", [nm(p) for p in med_all if wiki(p) and not isbv(p)])
print("mall dropped:", hm_drop)
R = {}
for k, L, r in (("sm", sm, 0.05), ("hm", hm, 0.15), ("med", med, 0.1)):
    D = dedupe(L, r); R[k] = sorted([[round(p["x"], 2), round(p["y"], 2)] for p in D])
    c = (39.3, 43.75)
    near = sum(math.hypot(x - c[0], y - c[1]) <= 10 for x, y in R[k])
    print(k, "raw", len(L), "dedup", len(D), "within10km", near, f"{near/len(D):.0%}")
s = json.dumps(R, separators=(",", ":"))
open("real.json", "w").write(s); print(len(s), "bytes")
