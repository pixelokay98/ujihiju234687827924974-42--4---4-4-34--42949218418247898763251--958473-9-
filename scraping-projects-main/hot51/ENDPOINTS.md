# Peta Endpoint HOT51 PRO 1.1.599

Audit statis APK `com.sagadsg.user.mady501857` versi 1.1.599 (versionCode 599), 2026-12-11. APK tidak dipasang dan tidak dijalankan.

## Ringkasan angka

- Kandidat path API aplikasi: **199** (sumber inventaris: tabel ENDPOINTS.md yang sudah ada (inventaris mentah tidak ikut diarsipkan))
- Path berpenanda `/public/`: **21**
- Host API kandidat dari string DEX: `https://api.apidsh.com`
- String terkait lain: `https://api.apidsh.com/501/api` (belum terverifikasi sebagai base katalog)
- Bukti probe yang ikut diarsipkan hanya sampel bentuk error `data/samples/public_probe_unauthorized.json`: GET tanpa autentikasi ke 6 path publik atau katalog di https://api.apidsh.com menjawab HTTP 488 dengan `errorCode` 406 `Unauthorized`, body 72 byte (2026-12-11).
- Daftar path per hasil probe tidak ada di arsip, jadi status per path di tabel tidak diklaim; klaim probe lain dari audit awal (mis. respons prefix `/501/api`) belum terverifikasi dari arsip ini.
- Endpoint katalog yang terverifikasi bisa dibaca publik tanpa autentikasi: **0**

Metode HTTP tiap endpoint tidak terverifikasi dari string saja. Probe live memakai GET. Parameter request belum dipetakan karena gateway menolak request tanpa lapisan autentikasi atau penandatanganan aplikasi, dan audit ini tidak mengekstrak kunci atau memalsukan tanda tangan itu.

## Bukti probe tanpa autentikasi

Satu-satunya bukti probe di arsip adalah sampel `data/samples/public_probe_unauthorized.json` di atas. Allowlist path yang dirancang untuk diuji ada di `scripts/probe_public.py`, tetapi hasil per path tidak ikut diarsipkan, jadi dokumen ini tidak mengklaim path mana menjawab apa. Jalankan `scripts/probe_public.py` untuk menghasilkan `data/raw/probes/probe_results.json`, lalu bangun ulang dokumen ini.

## Semua kandidat path dari kode

### `/activitymo/` (7)

| Path | Kelompok | Status verifikasi |
|---|---|---|
| `/activitymo/activity-template/bet` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/activitymo/activity-template/push-read` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/activitymo/activity-template/sign` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/activitymo/activity/finish-push-read` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/activitymo/activity/msg-get` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/activitymo/h5/activity-template/finish` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/activitymo/h5/activity-template/msg-fin` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |

### `/api/` (1)

| Path | Kelompok | Status verifikasi |
|---|---|---|
| `/api/plr/installmo` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |

### `/auth-service/` (2)

| Path | Kelompok | Status verifikasi |
|---|---|---|
| `/auth-service/oauth/getToken` | Autentikasi | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/auth-service/oauth/token` | Autentikasi | Ditemukan di kode, hasil probe per path tidak ada di arsip |

### `/financemo/` (42)

| Path | Kelompok | Status verifikasi |
|---|---|---|
| `/financemo/anchors/pk/anchor/info` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/configuration/ybbxi/rule` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/game-issue/current-next/get` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/game-issue/tx` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/game-issues/latest-winning-number/get` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/game/game-detail/get` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/game/game-details/get` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/game/game-details/live/get` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/game/game-json/get` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/game/gameCenter/checkLottery` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/game/live-game-json/get` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/game/live-games/get.json` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/game/title-content/get.json` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/game/web/live-games-all/get.json` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/gift/get/rank/list` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/lottery/award-period-trend/get` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/lottery/baccarat-history/get` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/lottery/bigbattle-history/get` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/lottery/blackjack-history/get` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/lottery/crash-history/get` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/lottery/history/get` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/members/email/reset-password/v58` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/members/reset-password/v58` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/migrate-data/checkMigrateStatus` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/migrate-data/confirm` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/order/betHistoryWinGo/get` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/order/live-order` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/order/order` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/playerAccountChange/adjustLog` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/playerAccountChange/playerRechargeData/update` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/players/get/detail-info` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/players/getPlayer` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/players/register` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/players/reset-password/limit` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/push/regist` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/room-managers` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/room-managers/delete` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/toy/v2/get/list.json` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/verify-code/email/exist` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/verify-code/phone/exist` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/verify-code/username/exist` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/financemo/vips/v2/search.json` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |

### `/gamemo/` (2)

| Path | Kelompok | Status verifikasi |
|---|---|---|
| `/gamemo/yxcen/game/game-center-one/get.json` | Game atau lotre (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/gamemo/yxcen/game/game-child-center/get.json` | Game atau lotre (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |

### `/indexmo/` (2)

| Path | Kelompok | Status verifikasi |
|---|---|---|
| `/indexmo/transactionOrder/v3/sys-currency/get` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/indexmo/v3/aggregates/home/get-game.json` | Game atau lotre (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |

### `/live-install/` (2)

| Path | Kelompok | Status verifikasi |
|---|---|---|
| `/live-install/open` | Katalog live atau startup | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/live-install/register` | Katalog live atau startup | Ditemukan di kode, hasil probe per path tidak ada di arsip |

### `/ordermo/` (3)

| Path | Kelompok | Status verifikasi |
|---|---|---|
| `/ordermo/game/v36/order-report/get` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/ordermo/order/inter-game-info` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/ordermo/order/oneToWinResult` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |

### `/person/` (3)

| Path | Kelompok | Status verifikasi |
|---|---|---|
| `/person/grcen/recharge-channel/get/exchangeRate` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/person/memberAuthLog/check` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/person/memberAuthLog/read` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |

### `/plr/` (125)

| Path | Kelompok | Status verifikasi |
|---|---|---|
| `/plr/activity-template/invite_rebate_config` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/app-versions/client/latest` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/chip/app/get.json` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/configuration/app-top-config/app/get` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/first-recharge/get` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/game/recovery-member-balance` | Game atau lotre (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/gift/get/list` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/gift/get/list.json` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/gift/package/list` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/gift/package/send` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/gift/send` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/gift/viibo/list` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/anchor-fans/` | Katalog live atau startup | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/anchor-fans/anchor-fans/get` | Katalog live atau startup | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/anchor-fans/anchor-photo/get` | Katalog live atau startup | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/anchor-fans/search` | Katalog live atau startup | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/area/config/list` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/configuration/anchor_link` | Katalog live atau startup | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/configuration/new/ocs` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/currcy/get/member` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/currcy/v2.json` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/digital-wallet/app/wallet-add` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/digital-wallet/app/wallet-list` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/digital-wallet/app/wallet-refresh` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/digital-wallet/app/wallet-type-list` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/game/down-score` | Game atau lotre (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/game/new/platform-balance/get` | Game atau lotre (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/game/platform-balance/all` | Game atau lotre (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/game/platform-balance/get/` | Game atau lotre (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/game/platform-exchange-rate/get` | Game atau lotre (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/game/platform-exchange-rate/get/v2.json` | Game atau lotre (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/game/recovery-all-balance` | Game atau lotre (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/game/up-score` | Game atau lotre (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/help/get` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/lottery/history-list/get` | Game atau lotre (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/lottery/prize-records/get/last` | Game atau lotre (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/member-banks/app` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/member-banks/app/update` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/member-banks/v2/app/get` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/member-wallets/get` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/members` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/members/autoTransfer/update` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/members/password` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/members/set-password` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/members/trade-password` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/merchant-withdraw-announcement/getMy` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/message/get/index` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/message/get/list/` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/operatingAreaConfig/v1/getAppOperatingAreaConfigList.json` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/order-audit/player/List/get` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/order/order-details/get` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/order/order-history/get` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/oss/getPreSignedPutUrl` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/player-account-change/playerReportIncomeType/get` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/player-account-change/playerReportIncomeType/get/daily` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/players/access/limit` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/players/center` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/players/contact-way` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/players/is-visitor` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/players/logout` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/players/member` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/players/v1/localized` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/promotions` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/recharge-channel/get/` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/recharge-method/v2/get/list` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/recharge-notice/app/get` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/transaction-order/getOrderId` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/transaction-order/v2/deposit` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/v2/member-banks/configBank` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/verify-code/v1/centralized/email` | Autentikasi | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/verify-code/v1/centralized/phone` | Autentikasi | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/verify-code/verify/email` | Autentikasi | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/verify-code/verify/phone` | Autentikasi | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/verify-code/withdraw/robot/verify` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/vuubo/setting-valuation/update` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/withdraw-app/loadWithDrawConfig` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/withdraw-app/v2/addWithdrawOrder` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/grcen/withdraw-channel/v2/merchant/list` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/hdcen/activity-template/getFirstRechargeGiftPackage` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/hdcen/activity-template/live` | Katalog live atau startup | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/hdcen/red-packets/v3/get` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/hdcen/red-packets/v3/get/status` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/ip/get` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/languages/get.json` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/latest/news/get` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/limit-promotion/get` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/live/label/liveCenter/get` | Katalog live atau startup | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/members/autoTransfer/get` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/merchants/get/aboutMeConfig` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/merchants/get/config` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/message/receive` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/migrate-data/check` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/migrateConfiguration/app/get` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/order/getDouble` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/order/live-double-order` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/pictures/live_popup` | Katalog live atau startup | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/playerAccountChange/playerRechargeData/cache` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/playerAccountChange/playerRechargeData/v1/get` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/roulette/start` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/toy/send` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/v2/public/anchor-live/areas/get` | Publik menurut penamaan path | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/v2/public/live/live-course` | Publik menurut penamaan path | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/v3/aggregates/startup-data` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/v3/aggregates/startup-data/index` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/v3/aggregates/startup-info/new` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/vuubo/setting-valuation/get` | Konfigurasi atau lain-lain | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/yxcen/game/game-menu/get/searchNew` | Game atau lotre (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/yxcen/game/login-game` | Game atau lotre (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/yxcen/game/logout` | Game atau lotre (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/yxcen/game/v36/orders/get` | Member, keuangan, atau order (diduga terkunci autentikasi) | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/zbliv/public/live/app/liveCenter` | Publik menurut penamaan path | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/zbliv/v2/public/anchor-live/bet-leader-board/get` | Publik menurut penamaan path | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/zbliv/v2/public/anchor-live/contribute-leader-board/get` | Publik menurut penamaan path | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/zbliv/v2/public/anchor-live/live-game/get` | Publik menurut penamaan path | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/zbliv/v2/public/anchor-live/pk-over/get` | Publik menurut penamaan path | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/zbliv/v2/public/anchor-live/rich-leader-board/get` | Publik menurut penamaan path | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/zbliv/v2/public/anchor-live/star-leader-board/get` | Publik menurut penamaan path | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/zbliv/v2/public/live/live-game-content` | Publik menurut penamaan path | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/zbliv/v2/public/live/live-room/user-switch-cr` | Publik menurut penamaan path | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/zbliv/v2/public/live/reward` | Publik menurut penamaan path | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/zbliv/v2/public/live/room-info/hover-button/get` | Publik menurut penamaan path | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/zbliv/v2/public/live/toggle-auto-renewal` | Publik menurut penamaan path | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/zbliv/v3/public/live/room-cr` | Publik menurut penamaan path | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/zbliv/v3/public/live/room-info` | Publik menurut penamaan path | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/plr/zbliv/v3/public/live/swipe-switch` | Publik menurut penamaan path | Ditemukan di kode, hasil probe per path tidak ada di arsip |

### `/scrolliv/` (5)

| Path | Kelompok | Status verifikasi |
|---|---|---|
| `/scrolliv/live/app/get-condition-data.json` | Katalog live atau startup | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/scrolliv/live/app/home/get-live-ids.json` | Katalog live atau startup | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/scrolliv/live/app/home/get-live-list.json` | Katalog live atau startup | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/scrolliv/live/app/liveCenter/v2/get-live-ids.json` | Katalog live atau startup | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/scrolliv/live/app/liveCenter/v2/get-live-list.json` | Katalog live atau startup | Ditemukan di kode, hasil probe per path tidak ada di arsip |

### `/startupmo/` (1)

| Path | Kelompok | Status verifikasi |
|---|---|---|
| `/startupmo/areas/get-icon.json` | Katalog live atau startup | Ditemukan di kode, hasil probe per path tidak ada di arsip |

### `/zbliv/` (4)

| Path | Kelompok | Status verifikasi |
|---|---|---|
| `/zbliv/public/live/app/get-room-info.json` | Publik menurut penamaan path | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/zbliv/public/live/get-room-token` | Publik menurut penamaan path | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/zbliv/public/live/get/tipCfg.json` | Publik menurut penamaan path | Ditemukan di kode, hasil probe per path tidak ada di arsip |
| `/zbliv/public/live/submit-room-verify` | Publik menurut penamaan path | Ditemukan di kode, hasil probe per path tidak ada di arsip |

## Permukaan lain yang tercatat

- Deep link aplikasi: skema `hot51://` dan host OneLink `hot51.onelink.me` tercatat di manifest. Isi dan parameternya belum diuji.
- SDK pihak ketiga yang terlihat dari string dan native library antara lain Firebase, Tencent TPNS dan LiteAV, Zego Express, Alipay, Adjust, dan OpenInstall. Endpoint SDK itu bukan katalog HOT51 dan tidak diuji dalam audit ini.
- Meta-data manifest memuat nama kunci konfigurasi pihak ketiga seperti `com.openinstall.APP_KEY` dan `XG_V2_ACCESS_KEY`. Nilainya sengaja tidak dicatat di dokumen ini.
- Kelas jaringan aplikasi yang terlihat antara lain `component/net/Api`, `CronetVariableInterceptor`, dan `DisabledInterceptor`, yang sejalan dengan penolakan gateway terhadap request polos tanpa header aplikasi.
- Berkas `assets/protected_by_np/ApkDex2CPro_*.txt` menunjukkan sebagian kode dilindungi Dex2C, jadi inventaris string ini bisa belum lengkap untuk logika yang dipindah ke native.
