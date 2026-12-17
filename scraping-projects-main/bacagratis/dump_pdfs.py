#!/usr/bin/env python3
"""
Dump isi buku (PDF) bacagratis.com lewat edge function proxy-pdf.

GET https://api.bacagratis.com/functions/v1/proxy-pdf?id=<ebook_id>
dengan header apikey + Authorization: Bearer <publishable key> — persis
seperti frontend. Terbukti publik untuk ebook free (HTTP 200 application/pdf).

Resume-safe: file yang sudah ada dan berukuran >0 dilewati. Hasil dicatat
di data/pdf_manifest.jsonl (satu baris per ebook: status, ukuran, tipe).
Berhenti total bila kena HTTP 429.

Butuh data/ebooks.jsonl dari dump_metadata.py terlebih dahulu.
"""
import json, os, sys, time, urllib.request, urllib.error

API = "https://api.bacagratis.com/functions/v1/proxy-pdf"
KEY = "sb_publishable_ezK0-R8nHeF9n59-6Ap3uw_MI2qFBOv"
ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data")
PDFS = os.path.join(DATA, "pdfs")
HEADERS = {
    "apikey": KEY,
    "Authorization": f"Bearer {KEY}",
    "User-Agent": "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36",
}
DELAY = 0.7

def load_manifest():
    done = {}
    p = os.path.join(DATA, "pdf_manifest.jsonl")
    if os.path.exists(p):
        for line in open(p, encoding="utf-8"):
            line = line.strip()
            if line:
                r = json.loads(line); done[r["id"]] = r
    return done

def main():
    os.makedirs(PDFS, exist_ok=True)
    ebooks = [json.loads(l) for l in open(os.path.join(DATA, "ebooks.jsonl"), encoding="utf-8") if l.strip()]
    done = load_manifest()
    man = open(os.path.join(DATA, "pdf_manifest.jsonl"), "a", encoding="utf-8")
    ok = skip = fail = 0
    for i, eb in enumerate(ebooks, 1):
        eid, slug = eb["id"], eb["slug"]
        dest = os.path.join(PDFS, f"{slug}.pdf")
        prev = done.get(eid)
        if prev and prev.get("status") == 200 and os.path.exists(dest) and os.path.getsize(dest) == prev.get("size"):
            skip += 1; continue
        req = urllib.request.Request(f"{API}?id={eid}", headers=HEADERS)
        raw = st = ct = None
        for attempt in range(1, 6):
            try:
                with urllib.request.urlopen(req, timeout=300) as r:
                    raw = r.read(); st = r.status; ct = r.headers.get("Content-Type")
                break
            except urllib.error.HTTPError as e:
                if e.code == 429:
                    print("RATE LIMITED (429) — BERHENTI.", flush=True); man.close(); sys.exit(2)
                raw = e.read(); st = e.code; ct = e.headers.get("Content-Type") if e.headers else None
                break
            except (urllib.error.URLError, ConnectionError, TimeoutError) as e:
                # Endpoint proxy-pdf sering menutup koneksi tiba-tiba
                # (RemoteDisconnected); ini BUKAN rate-limit — coba lagi
                # dengan jeda naik, jangan matikan proses.
                wait = 5 * attempt
                print(f"[{i}/{len(ebooks)}] {slug}: koneksi putus ({e}), coba lagi {attempt}/5 setelah {wait} dtk", flush=True)
                time.sleep(wait)
        if raw is None:
            rec = {"id": eid, "slug": slug, "status": 0, "content_type": None,
                   "size": 0, "error": "koneksi putus 5x"}
            man.write(json.dumps(rec, ensure_ascii=False) + "\n"); man.flush()
            fail += 1
            print(f"[{i}/{len(ebooks)}] {slug}: gagal setelah 5x coba, lanjut ke ebook berikutnya", flush=True)
            time.sleep(DELAY); continue
        if st != 200:
            rec = {"id": eid, "slug": slug, "status": st, "content_type": ct,
                   "size": 0, "error": raw[:200].decode("utf-8", "replace")}
            man.write(json.dumps(rec, ensure_ascii=False) + "\n"); man.flush()
            fail += 1
            print(f"[{i}/{len(ebooks)}] {slug}: HTTP {st} (gagal)", flush=True)
            time.sleep(DELAY); continue
        with open(dest, "wb") as fh: fh.write(raw)
        rec = {"id": eid, "slug": slug, "status": st, "content_type": ct, "size": len(raw)}
        man.write(json.dumps(rec, ensure_ascii=False) + "\n"); man.flush()
        ok += 1
        print(f"[{i}/{len(ebooks)}] {slug}: {len(raw)} byte", flush=True)
        time.sleep(DELAY)
    man.close()
    print(f"SELESAI: ok={ok} skip={skip} gagal={fail}", flush=True)

if __name__ == "__main__":
    main()
