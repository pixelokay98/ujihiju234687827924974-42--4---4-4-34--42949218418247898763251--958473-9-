#!/bin/bash
KEY=$(grep -o '"INNERTUBE_API_KEY":"[^"]*"' /tmp/ytm_home.html | head -1 | cut -d'"' -f4)
VER=$(grep -o '"INNERTUBE_CLIENT_VERSION":"[^"]*"' /tmp/ytm_home.html | head -1 | cut -d'"' -f4)
echo "client version: $VER"
cat > /tmp/ytm_body.json <<'EOF'
{"context":{"client":{"clientName":"WEB_REMIX","clientVersion":"VERPLACEHOLDER","hl":"en","gl":"ID"}},"query":"Taylor Swift Love Story"}
EOF
sed -i "s/VERPLACEHOLDER/$VER/" /tmp/ytm_body.json
curl -s -m 60 -X POST "https://music.youtube.com/youtubei/v1/search?key=$KEY&prettyPrint=false" \
  -H "Content-Type: application/json" \
  -H "User-Agent: Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36" \
  -H "Origin: https://music.youtube.com" -H "Referer: https://music.youtube.com/" \
  --data @/tmp/ytm_body.json -o /home/hatch/workspace/ytmusic-scraper/data/probe_search_raw.json -w "HTTP %{http_code}, %{size_download} bytes\n"
head -c 300 /home/hatch/workspace/ytmusic-scraper/data/probe_search_raw.json
