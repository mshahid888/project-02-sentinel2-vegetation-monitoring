"""Chunked robust downloader: 20 MB HTTP Range chunks via requests.

The sandbox egress proxy kills long-lived connections (curl error 18), so each
file is fetched as a series of short independent Range requests. Resumes partial
files at the current size. Verifies each chunk length. Safe for 2 disjoint lists.
"""
import os
import sys
import time
import requests

CHUNK = 20 * 1024 * 1024

tsv = sys.argv[1]

def emit(msg):
    print(msg, flush=True)

def complete(dest):
    if not os.path.exists(dest):
        return False
    s = os.path.getsize(dest)
    return s > 1_000_000 if "_SCL.tif" in dest else s > 200_000_000

s = requests.Session()
s.trust_env = True

def remote_size(url):
    # NOTE 2026-09-21: the sandbox egress proxy intermittently stalls HEAD
    # requests entirely, so the 1-byte Range GET comes FIRST (it works even
    # when HEAD hangs). Longer timeouts: TTFB through the proxy can exceed 60 s.
    try:  # 1-byte Range GET, parse Content-Range "bytes 0-0/<total>"
        r = s.get(url, headers={"Range": "bytes=0-0"}, timeout=150, stream=True)
        cr = r.headers.get("Content-Range", "")
        if "/" in cr:
            return int(cr.rsplit("/", 1)[1])
        cl = r.headers.get("Content-Length")
        if cl and r.status_code == 200:
            return int(cl)
    except Exception:
        pass
    try:
        h = s.head(url, timeout=60, allow_redirects=True)
        cl = h.headers.get("Content-Length")
        if cl:
            return int(cl)
    except Exception:
        pass
    return 0

for line in open(tsv):
    line = line.strip()
    if not line:
        continue
    url, dest = line.split("\t")
    total = remote_size(url)
    local = os.path.getsize(dest) if os.path.exists(dest) else 0
    if not total:
        # Never download blind: without the remote size we cannot know the end
        # of the file, and appending past EOF would corrupt good files.
        emit(f"size unknown, skipping (proxy?): {os.path.basename(dest)}")
        continue
    if local == total:
        emit(f"exists: {os.path.basename(dest)}")
        continue
    if total and local > total:
        emit(f"oversize local file, truncating: {os.path.basename(dest)}")
        open(dest, "wb").close()
        local = 0
    if local > 0:
        emit(f"resuming: {os.path.basename(dest)} at {local/1e6:.0f}MB of {total/1e6:.0f}MB")
    ok = True
    with open(dest, "ab") as f:
        pos = local
        while not total or pos < total:
            end = pos + CHUNK - 1
            if total:
                end = min(end, total - 1)
            for attempt in range(12):
                try:
                    r = s.get(url, headers={"Range": f"bytes={pos}-{end}"},
                              timeout=300, stream=True)
                    if r.status_code not in (200, 206):
                        raise RuntimeError(f"HTTP {r.status_code}")
                    data = r.content
                    if r.status_code == 200:
                        # Whole-body response. When pos == 0 the file is new/empty,
                        # so writing it is correct. When pos > 0 the server ignored
                        # the Range request: NEVER append a full body to a partial
                        # file (that corrupts it into partial + full). Restart the
                        # file in write mode instead.
                        if total and len(data) != total:
                            raise RuntimeError(f"short full-body {len(data)}/{total}")
                        if pos > 0:
                            f.close()
                            with open(dest, "wb") as fw:
                                fw.write(data)
                                fw.flush()
                            emit(f"server ignored Range, restarted from scratch: "
                                 f"{os.path.basename(dest)}")
                        else:
                            f.write(data)
                            f.flush()
                        pos = len(data)
                        break  # whole body received, nothing more to fetch
                    # status 206: partial content, chunk length must match
                    if total and len(data) != end - pos + 1:
                        raise RuntimeError(f"short chunk {len(data)}")
                    f.write(data); f.flush()
                    pos += len(data)
                    break
                except Exception as e:
                    if attempt == 11:
                        emit(f"CHUNK FAILED {dest} @ {pos}: {e}")
                        ok = False
                    time.sleep(3 * (attempt + 1))
            if not ok:
                break
            if r.status_code == 200:
                break  # whole body received; loop guard is redundant now
    if ok:
        emit(f"done: {os.path.basename(dest)} {os.path.getsize(dest)/1e6:.0f}MB")
    else:
        emit(f"INCOMPLETE: {dest}")
emit("chunked list finished")
