import json, sys, re, collections
src = open(sys.argv[1], encoding="utf-8").read().splitlines()[250]
H = json.loads(src[src.index("{"):src.rindex("}")+1])
lon0, lat0, ox, oy, kx, ky = H["origin"]  # ox, oy：網格位移（公里），用檔內地標核對過
grid, cell = H["grid"], H["cell"]
print("grid chars:", collections.Counter("".join(grid)).most_common(30))
print("dist sample:", {k: (v if k != "d" else "...") for k, v in H["dists"][0].items()})
def inside(x, y):
    i, j = int(x / cell), int(y / cell)
    return 0 <= j < len(grid) and 0 <= i < len(grid[0]) and grid[j][i] != "."
els = json.load(open("hcmc_osm_2026-11-15.json", encoding="utf-8"))["elements"]
out = collections.defaultdict(list)
for e in els:
    t = e.get("tags", {})
    lat = e.get("lat") or e.get("center", {}).get("lat"); lon = e.get("lon") or e.get("center", {}).get("lon")
    if lat is None: continue
    x, y = (lon - lon0) * kx - ox, (lat0 - lat) * ky - oy
    cat = "sm" if t.get("shop") == "supermarket" else "hm" if t.get("shop") == "mall" else "med" if t.get("amenity") == "hospital" else None
    if not cat: continue
    out[cat].append(dict(x=round(x, 2), y=round(y, 2), inn=inside(x, y), t=t, type=e["type"]))
for c, L in out.items():
    print(c, "total", len(L), "inside", sum(p["inn"] for p in L), "named", sum(1 for p in L if p["inn"] and "name" in p["t"]))
med = [p for p in out["med"] if p["inn"]]
print("med beds:", sum("beds" in p["t"] for p in med), "| type way/rel:", sum(p["type"] != "node" for p in med))
print("med key freq:", collections.Counter(k for p in med for k in p["t"]).most_common(25))
bv = [p for p in med if re.search(r"b[ệe]nh vi[ệe]n|hospital", p["t"].get("name", "") + " " + p["t"].get("name:en", ""), re.I)]
clinic = [p for p in bv if re.search(r"ph[òo]ng kh[áa]m|clinic|nha khoa|th[úu] y|th[ẩa]m m[ỹy]|tr[ạa]m y t[ếe]", p["t"].get("name", ""), re.I)]
print("name has BV/hospital:", len(bv), "of which clinic-like:", len(clinic))
for p in sorted(med, key=lambda p: -int(re.sub(r"\D", "", p["t"].get("beds", "0")) or 0))[:45]:
    if "beds" in p["t"]: print("  beds", p["t"]["beds"], "|", p["t"].get("name", "?"), "|", p["type"])
json.dump(out, open("proj.json", "w", encoding="utf-8"), ensure_ascii=False)
