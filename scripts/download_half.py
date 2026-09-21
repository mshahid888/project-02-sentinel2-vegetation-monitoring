"""Robust sequential downloader for one TSV half-list (url<TAB>dest per line).

Skip rules: B04/B08 complete if >200MB; SCL complete if >1MB. Otherwise
curl with resume (-C -) and retries. Safe to run two instances on disjoint lists.
"""
import os
import subprocess
import sys

tsv = sys.argv[1]
log = sys.argv[2] if len(sys.argv) > 2 else None

def complete(dest):
    if not os.path.exists(dest):
        return False
    s = os.path.getsize(dest)
    if "_SCL.tif" in dest:
        return s > 1_000_000
    return s > 200_000_000

out = open(log, "w") if log else None
def emit(msg):
    print(msg, flush=True)
    if out:
        out.write(msg + "\n"); out.flush()

for line in open(tsv):
    line = line.strip()
    if not line:
        continue
    url, dest = line.split("\t")
    if complete(dest):
        emit(f"exists: {os.path.basename(dest)}")
        continue
    r = subprocess.run(
        ["curl", "-sS", "--retry", "8", "--retry-all-errors", "--retry-delay", "5",
         "-C", "-", "-o", dest, url],
        capture_output=True, text=True, timeout=3600)
    if r.returncode != 0:
        emit(f"FAILED: {dest} :: {r.stderr[-200:]}")
    else:
        emit(f"done: {os.path.basename(dest)} {os.path.getsize(dest)/1e6:.0f}MB")
emit("half-list finished")
