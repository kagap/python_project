"""Download one URL to a file with a plain client name (python dl.py URL OUT). Prints the status and the size; on an error prints the start of the answer."""
import sys
import urllib.request

url, out = sys.argv[1], sys.argv[2]
req = urllib.request.Request(url, headers={"User-Agent": "pbigen-research/1.0"})
try:
    with urllib.request.urlopen(req, timeout=300) as r:
        b = r.read()
    open(out, "wb").write(b)
    print("ok", r.status, len(b), r.headers.get("Content-Type"))
except Exception as e:
    body = b""
    try:
        body = e.read()[:300]
    except Exception:
        pass
    print("ERR", e, body)
