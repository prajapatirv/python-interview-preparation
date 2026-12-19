"""Smoke driver for the Interview Coach. Offline only: never calls /api/ai, /api/check or /api/evals/run.

  py driver.py [--url http://127.0.0.1:8100] [--shot out.png]

Exits 0 when every step passes. Needs the server already running (./start.sh).
"""
import argparse, json, os, subprocess, sys, tempfile, urllib.request

ap = argparse.ArgumentParser()
ap.add_argument("--url", default="http://127.0.0.1:8100")
ap.add_argument("--shot", default="")
a = ap.parse_args()


def call(path, body=None):
    req = urllib.request.Request(a.url + path, data=None if body is None else json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def step(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name + (" - " + str(info) if info else ""))
    if not ok:
        sys.exit(1)


st = call("/api/status")
step("status", len(st["stacks"]) >= 2, {s["id"]: s["total"] for s in st["stacks"]})
rnd = call("/api/round/java?n=1&topics=kafka")
step("round", len(rnd) == 1, rnd[0]["title"])
q = call("/api/question/" + rnd[0]["id"])
step("question", bool(q.get("title")), list(q)[:6])
hits = call("/api/questions/search?q=rebalance&scope=java&limit=3")
step("search", bool(hits), str(hits)[:120])
cmp_ = call("/api/round/compare", {"question_id": rnd[0]["id"], "answer": "Kafka is a distributed log used for event streaming and decoupling services."})
step("local compare (no AI)", isinstance(cmp_, dict), list(cmp_)[:5])
if a.shot:
    exe = next((p for p in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe") if os.path.exists(p)), None)
    step("browser found", exe is not None)
    subprocess.run([exe, "--headless=new", "--disable-gpu", "--window-size=1280,900", "--virtual-time-budget=8000",
                    "--user-data-dir=" + tempfile.mkdtemp(), "--screenshot=" + os.path.abspath(a.shot),
                    a.url + "/#/java/q/" + rnd[0]["id"]], check=True, timeout=60)
    step("screenshot", os.path.getsize(a.shot) > 5000, a.shot)
