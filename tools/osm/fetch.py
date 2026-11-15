import sys, urllib.request, urllib.parse
q = open(sys.argv[1], encoding="utf-8").read()
url = sys.argv[3] if len(sys.argv) > 3 else "https://overpass-api.de/api/interpreter"
req = urllib.request.Request(url, data=urllib.parse.urlencode({"data": q}).encode(), headers={"User-Agent": "geo-classroom-model/1.0"})
with urllib.request.urlopen(req, timeout=150) as r:
    b = r.read()
open(sys.argv[2], "wb").write(b)
print(r.status, len(b))
