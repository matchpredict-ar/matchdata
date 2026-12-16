#!/bin/sh
# One-command rebuild of the football pipeline after a workspace reset.
# Usage:  sh ~/site/pipeline/restore.sh        (or run it from anywhere)
# It rebuilds the repo and every script, restores the two secrets from the vault
# sandbox files if the user has allowed that, and self-checks the result.
set -e

REPO="https://github.com/matchpredict-ar/matchdata"
SITE="$HOME/site"
VAULT="${VAULT_DIR:-$HOME/.vault}"

echo "== 1. repo and scripts"
rm -rf "$SITE"
git clone -q "$REPO" "$SITE"
cd "$SITE"
mkdir -p a8 x/logos
cp pipeline/*.py pipeline/names.json . 2>/dev/null || true
cp pipeline/x/*.py x/ 2>/dev/null || true
echo "   scripts: $(ls *.py x/*.py 2>/dev/null | wc -l) files"

echo "== 2. secrets from the vault"
apikey_src=$(find "$VAULT" -type f -name password -path '*api-football*' 2>/dev/null | head -1)
ghtoken_src=$(find "$VAULT" -type f -name password -path '*github-token*' 2>/dev/null | head -1)
missing=""
if [ -n "$apikey_src" ]; then cp "$apikey_src" .apikey; chmod 600 .apikey; echo "   API key: restored from vault"; else missing="$missing apikey"; fi
if [ -n "$ghtoken_src" ]; then cp "$ghtoken_src" .ghtoken; chmod 600 .ghtoken; echo "   GitHub token: restored from vault"; else missing="$missing ghtoken"; fi
if [ -n "$missing" ]; then
  echo "   MISSING:$missing"
  echo "   Run these two tool commands, then run this script again:"
  echo "     tools vault write-file --name 'Football API-Football key (matchpredict)' --key password --return-channel app_chat"
  echo "     tools vault write-file --name 'Football GitHub token (matchpredict)' --key password --return-channel app_chat"
  echo "   If they answer sandbox_not_allowed, pass the approval_url to the user."
  exit 1
fi

echo "== 3. self-check"
python3 - <<'PY'
import json, urllib.request, sys, datetime
ok = True
key = open('.apikey').read().strip()
tok = open('.ghtoken').read().strip()
print('   api key shape:', 'ok' if len(key) == 32 and all(c in '0123456789abcdef' for c in key) else 'BAD')
try:
    r = urllib.request.Request('https://v3.football.api-sports.io/status', headers={'x-apisports-key': key})
    d = json.load(urllib.request.urlopen(r, timeout=20))
    print('   api account:', d['response']['account']['firstname'], '| requests used today:', d['response']['requests']['current'], '/', d['response']['requests']['limit_day'])
except Exception as e:
    print('   api call FAILED:', e); ok = False
print('   token shape:', 'ok' if tok.startswith('ghp_') else 'BAD')
try:
    r = urllib.request.Request('https://api.github.com/user', headers={'Authorization': 'token ' + tok})
    d = json.load(urllib.request.urlopen(r, timeout=20))
    print('   github user:', d.get('login'))
except Exception as e:
    print('   github call FAILED:', e); ok = False
d = json.load(open('data.json'))
ms = d['matches']
print('   data.json:', len(ms), 'matches, updated', d.get('updated'))
today = datetime.datetime.utcnow().strftime('%Y-%m-%d')
todo = [m for m in ms if datetime.datetime.utcfromtimestamp(m['ts']).strftime('%Y-%m-%d') == today and not m.get('article')]
print('   matches today without an article:', len(todo))
print('   RESTORE', 'OK' if ok else 'INCOMPLETE')
sys.exit(0 if ok else 1)
PY
