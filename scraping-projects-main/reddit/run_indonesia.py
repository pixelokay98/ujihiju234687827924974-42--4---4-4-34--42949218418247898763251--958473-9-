#!/usr/bin/env python3
"""Jalur cepat: panen r/indonesia saja (Fase C) selagi proses utama
menyelesaikan Fase B. Marker .done bersama mencegah kerja ganda."""
import json
import harvest

subs = [json.loads(l) for l in open(harvest.SUBS_FILE, encoding="utf-8")]
rec = [s for s in subs if (s.get("display_name") or "").lower() == "indonesia"]
assert rec, "r/indonesia tidak ditemukan di hasil Fase A"
harvest.log("=== Jalur cepat r/indonesia dimulai ===")
harvest.phase_c(rec)
harvest.log("=== Jalur cepat r/indonesia selesai ===")
