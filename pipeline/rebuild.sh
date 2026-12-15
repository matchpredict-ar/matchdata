#!/bin/sh
# Rebuild ~/site after a workspace reset. Run from the workspace box: sh rebuild.sh
# Needs: the two vault logins (API-Football, GitHub) for the secret files, and the
# Drive scripts folder for the scripts the repo does not carry.
set -e
cd ~ && rm -rf site
git clone -q https://github.com/matchpredict-ar/matchdata site
cd site
mkdir -p a8 x/logos
cp pipeline/*.py pipeline/names.json .
echo "Now fetch from Drive folder 1LJIhG14nxg_Er_uQKFYZUDVrQ6TmBbzr: makepicks.py, vs3.py, vs2.py, mkjs.py, widget.js, the newest gen_aN.py, RECOVERY.md"
echo "Then restore .apikey and .ghtoken through the vault (never printed), and check them:"
echo "  python3 -c \"import json,urllib.request;K=open('.apikey').read().strip();print(json.load(urllib.request.urlopen(urllib.request.Request('https://v3.football.api-sports.io/status',headers={'x-apisports-key':K})))['response']['requests'])\""
echo "  python3 publish.py data.json   # must print: published"
