#!/usr/bin/env python3
"""Generate ENDPOINTS.md from the parsed Creator Hub domain docs inventory,
with auth status classified from live probes + documented patterns."""
import json

inv = json.load(open("/tmp/inventory.json"))

PUBLIC_POSTS = {
    ("users", "/v1/users"), ("users", "/v1/usernames/users"),
    ("presence", "/v1/presence/users"),
}
# GET routes verified auth-walled live (401/403 without session)
WALLED = {
    ("friends", "/v1/users/{targetUserId}/followers"),
    ("friends", "/v1/users/{targetUserId}/followings"),
    ("friends", "/v1/users/{userId}/friends"),
    ("friends", "/v1/metadata"),
    ("badges", "/v1/users/{userId}/badges"),
    ("games", "/v1/games/multiget-place-details"),
    ("premiumfeatures", "/v1/users/{userId}/validate-membership"),
    ("trades", "/v1/trades/metadata"),
    ("trades", "/v1/users/{userId}/can-trade-with"),
    ("followings", "/v2/users/{userId}/universes"),
    ("notifications", "/v2/stream-notifications/unread-count"),
    ("economy", "/v1/user/currency"),
}
SELF_SERVICES = {  # every route is about the authenticated account
    "accountsettings", "twostepverification", "notifications",
    "privatemessages", "contacts", "itemconfiguration", "publish",
    "engagementpayouts", "gameinternationalization", "translationroles",
    "ads",
}
PUBLIC_SERVICES = {  # read surface is public by design
    "thumbnails", "clientsettings", "locale", "assetdelivery",
}
SELF_PATH_HINTS = ("authenticated", "/my/", "/v1/user/", "/v2/user/",
                   "/v1/users/me", "user/currency", "user/groups/pending")
SESI_OVERRIDE = {  # per description resmi: tentang user yang login
    ("games", "/v1/games/{universeId}/favorites"),
}

def auth_status(svc, r):
    m, p = r["method"], r["path"]
    if svc == "auth":
        return "Endpoint kredensial" if m != "GET" else "Publik (pra-login)"
    if (svc, p) in WALLED:
        return "Sesi (terverifikasi 401/403)"
    if (svc, p) in SESI_OVERRIDE:
        return "Sesi"
    if m != "GET":
        if (svc, p) in PUBLIC_POSTS:
            return "Publik"
        return "Sesi + CSRF"
    # GET below
    if svc in SELF_SERVICES:
        return "Sesi"
    if svc in PUBLIC_SERVICES:
        return "Publik"
    if any(h in p for h in SELF_PATH_HINTS):
        return "Sesi"
    if svc == "accountinformation":
        return "Publik" if "/users/" in p else "Sesi"
    if svc == "avatar":
        return "Sesi" if p in ("/v1/avatar", "/v2/avatar/avatar", "/v4/avatar") else "Publik"
    if svc == "badges":
        return "Sesi (terverifikasi 401)" if "/users/" in p and "badges" in p else "Publik"
    if svc == "friends":
        return "Publik"  # counts verified public; list routes handled via WALLED
    if svc == "groups":
        for h in ("audit-log", "join-requests", "/bans", "/settings", "payouts",
                  "blocked-keywords", "membership", "configuration"):
            if h in p:
                return "Sesi/izin grup"
        return "Publik"
    if svc == "develop":
        if p in ("/v1/universes/{universeId}", "/v1/universes/{universeId}/places"):
            return "Publik (terverifikasi)"
        if "/groups/{groupId}/universes" in p:
            return "Sesi/izin (terverifikasi 403)"
        return "Sesi"
    if svc == "trades":
        return "Sesi"
    if svc == "premiumfeatures":
        return "Sesi"
    if svc == "followings":
        return "Sesi"
    if svc == "economy":
        return "Sesi"
    return "Publik"

ORDER = ["users", "friends", "presence", "avatar", "thumbnails", "groups",
         "games", "badges", "catalog", "inventory", "economy", "marketplace",
         "develop", "accountinformation", "accountsettings", "auth",
         "twostepverification", "friends2", "followings", "notifications",
         "privatemessages", "trades", "premiumfeatures", "contacts",
         "itemconfiguration", "assetdelivery", "publish", "ads",
         "engagementpayouts", "locale", "clientsettings",
         "gameinternationalization", "translationroles"]

out = []
total = sum(v["count"] for v in inv.values())
out.append("# Roblox Web API — Peta Endpoint (dari dokumentasi referensi resmi per-domain)")
out.append("")
out.append("Dipetakan 2026-12-04 dari dokumentasi referensi resmi Roblox di Creator Hub")
out.append("(`https://create.roblox.com/docs/cloud/reference/domains/<service>.md`,")
out.append("satu berkas Markdown per domain API, diterbitkan Roblox sebagai rujukan")
out.append("*legacy web API*). Roblox **tidak punya satu API/spec tunggal**: permukaannya")
out.append("adalah puluhan service mandiri di subdomain `*.roblox.com`, masing-masing")
out.append("dengan versi dan modelnya sendiri.")
out.append("")
out.append(f"Total **{total} route terdokumentasi** dalam **{len(inv)} service** yang")
out.append("dokumentasi rujukannya diterbitkan resmi (daftar di bawah). Kolom Auth:")
out.append("**Publik** = menjawab tanpa kredensial apa pun (sebagian terverifikasi live,")
out.append("lihat `data/samples/`); **Sesi** = wajib cookie `.ROBLOSECURITY`;")
out.append("**Sesi + CSRF** = tulis: sesi + header `X-CSRF-TOKEN` (lihat README);")
out.append("**Endpoint kredensial** = endpoint login/signup itu sendiri (tidak dieksekusi).")
out.append("Route bertanda ★ = status auth-nya **terverifikasi live** dalam audit ini dan")
out.append("berbeda dari kesan awal dokumentasi.")
out.append("")
out.append("## Aturan umum")
out.append("")
out.append("- ID entitas berupa integer 64-bit (bukan UUID seperti MangaDex).")
out.append("- Paginasi daftar: `limit` + `cursor` (`previousPageCursor`/`nextPageCursor`),")
out.append("  sebagian service lama memakai `limit` + `sortOrder` (`Asc`/`Desc`) saja.")
out.append("- Error baku: `{\"errors\":[{\"code\":0,\"message\":\"...\"}]}`; error auth")
out.append("  memakai `code 9002` (\"Authentication token is missing\").")
out.append("- POST publik yang terverifikasi tanpa sesi: `POST users/v1/users`,")
out.append("  `POST users/v1/usernames/users`, `POST presence/v1/presence/users`.")
out.append("- Semua POST/PATCH/DELETE lain pada dasarnya pola CSRF: panggilan pertama")
out.append("  tanpa token dijawab `403 XSRF token invalid` disertai header")
out.append("  `x-csrf-token`; ulangi dengan header `X-CSRF-TOKEN` (untuk aksi akun,")
out.append("  tetap bersama cookie sesi). Terverifikasi pada `catalog` (lihat README).")
out.append("- Sebagian service tidak menerbitkan dokumentasi rujukan sama sekali")
out.append("  (chat, marketplace, discovery, search, textfilter, voice, billing,")
out.append("  economycreator, gamejoin, gamepersistence, groupsmoderation, metrics,")
out.append("  midas, points, translations, abtesting, cdnproviders, discussions, api")
out.append("  legacy) — dibahas di bagian akhir dari hasil probe live saja.")
out.append("")

for svc in ORDER:
    if svc not in inv:
        continue
    info = inv[svc]
    gets = sum(1 for r in info["routes"] if r["method"] == "GET")
    out.append(f"## {info['name']} — `{svc}` ({info['count']} route, {gets} GET)")
    out.append("")
    out.append(f"Basis: `{info['base'] or 'https://' + svc + '.roblox.com'}`")
    out.append("")
    for r in info["routes"]:
        st = auth_status(svc, r)
        star = " ★" if (svc, r["path"]) in WALLED or (svc == "develop" and "terverifikasi" in st) else ""
        desc = r["desc"] if r["desc"] else "(tanpa deskripsi di docs)"
        out.append(f"### `{r['method']} {r['path']}`")
        out.append(f"{desc} Auth: {st}.{star}" if not st.endswith(".") else f"{desc} Auth: {st}{star}")
        out.append("")

out.append("## Service tanpa dokumentasi rujukan resmi (hasil probe live)")
out.append("")
out.append("### `chat` — chat.roblox.com")
out.append("Dokumentasi rujukan tidak diterbitkan; service menjawab `503`")
out.append("(`code 9007`, \"Service Instances Unavailable\") pada probe")
out.append("`POST /v2/get-user-conversations` dari lingkungan ini. Seluruh route chat")
out.append("dikenal bersifat sesi (percakapan milik akun). Sample: `chat_conversations_probe`.")
out.append("")
out.append("### `marketplace` — marketplace.roblox.com")
out.append("Dokumentasi rujukan tidak diterbitkan. Route yang dikenal publik:")
out.append("`GET /v1/productinfo?assetId=` (info produk untuk pembelian). Host ini")
out.append("**tidak terjangkau sama sekali** dari lingkungan eksekusi ini (koneksi")
out.append("gagal total berulang kali, curl exit 52), jadi tidak ada sample.")
out.append("Sample upaya: `marketplace_product_info` (berisi catatan kegagalan transport).")
out.append("")
out.append("### `search` — search.roblox.com (legacy, tanpa versi)")
out.append("`GET /catalog/json?Keyword=&PageNumber=` — pencarian katalog gaya lama,")
out.append("publik dan masih hidup (terverifikasi 200). Sample: `search_catalog_json_legacy`.")
out.append("")
out.append("### `economy` (route tak terdokumentasi yang terverifikasi)")
out.append("`GET /v2/assets/{assetId}/details` di economy.roblox.com tidak ada di")
out.append("dokumentasi rujukan v1, tetapi publik dan hidup (200). Sample:")
out.append("`economy_asset_details`. Sebaliknya `GET /v1/groups/{groupId}/currency`")
out.append("(juga tak terdokumentasi) menjawab 403. Sample: `economy_group_currency`.")
out.append("")
out.append("### `games` (route legacy tak terdokumentasi yang terverifikasi)")
out.append("`GET /v1/games/votes?universeIds=` tidak lagi tercantum di dokumentasi")
out.append("rujukan, tetapi masih menjawab 200 publik. Sample: `games_votes_legacy`.")
out.append("")
out.append("### Service lain yang terverifikasi ada tetapi tanpa docs/probe API")
out.append("`discovery`, `economycreator`, `textfilter` (root tidak menjawab dari")
out.append("lingkungan ini), serta `voice`, `billing`, `gamejoin`, `gamepersistence`,")
out.append("`groupsmoderation`, `metrics`, `midas`, `points`, `translations`,")
out.append("`abtesting`, `cdnproviders`, `discussions` (terdaftar di daftar web API")
out.append("komunitas/Fandom; `/docs` dan berkas rujukan domainnya 404). Tidak ada")
out.append("route yang didokumentasikan untuk mereka di berkas ini.")
out.append("")

with open("/home/hatch/workspace/roblox-scraper/ENDPOINTS.md", "w") as f:
    f.write("\n".join(out))
print("ENDPOINTS.md written, total documented routes:", total)
