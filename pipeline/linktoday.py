"""Record and check article links for one day's matches.

Usage:
  python3 linktoday.py 2026-12-12          # write the post URL onto every match of that date (idempotent)
  python3 linktoday.py 2026-12-12 --check  # verify only; exit 1 and print FAIL lines if any match has no URL

The join is the fixture id carried in the post itself (data-fid on the match-data div), never team names.
Legacy posts published before data-fid existed fall back to an exact title match.
"""
import json, sys, urllib.request, datetime, re

FEED = 'https://tawaqoat-koora.blogspot.com/feeds/posts/default?alt=json&max-results=40'

def feed_entries():
    d = json.load(urllib.request.urlopen(FEED, timeout=30))
    out = []
    for e in d['feed']['entry']:
        html = e.get('content', {}).get('$t', '')
        url = [l['href'] for l in e['link'] if l['rel'] == 'alternate'][0]
        fid = None
        m = re.search(r'data-fid=[\\"\']?(\d+)', html)
        if m:
            fid = m.group(1)
        out.append({'fid': fid, 'url': url, 'title': e['title']['$t']})
    return out

def main():
    if len(sys.argv) < 2:
        print('usage: linktoday.py YYYY-MM-DD [--check]')
        sys.exit(2)
    day = sys.argv[1]
    check_only = '--check' in sys.argv
    d = json.load(open('data.json'))
    ents = feed_entries()
    by_fid = {e['fid']: e for e in ents if e['fid']}
    urls = {e['url'] for e in ents}
    todays = [m for m in d['matches']
              if datetime.datetime.utcfromtimestamp(m['ts']).strftime('%Y-%m-%d') == day]
    missing, fixed = [], []
    for m in todays:
        e = by_fid.get(m['id'])
        if e is None:  # legacy fallback: exact title containing both Arabic names
            for cand in ents:
                if m['home']['n'] in cand['title'] and m['away']['n'] in cand['title']:
                    e = cand
                    break
        if e is None:
            if m.get('article') and m['article'] in urls:
                print('note', m['id'], m['home']['n'], '- post has no data-fid (published before 12 Dec), URL present in feed:', m['article'])
                continue
            missing.append((m['id'], m['home']['n'], m['away']['n'], 'no post found for this fixture'))
            continue
        if m.get('article') != e['url']:
            if check_only:
                missing.append((m['id'], m['home']['n'], m['away']['n'], 'data.json has %r, post is %s' % (m.get('article'), e['url'])))
            else:
                m['article'] = e['url']
                fixed.append((m['id'], e['url']))
    if not check_only:
        if fixed:
            d['updated'] = datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')
            json.dump(d, open('data.json', 'w'), ensure_ascii=False, separators=(',', ':'))
        for fid, url in fixed:
            print('linked', fid, url)
        if not fixed:
            print('nothing to link for', day)
    linked = sum(1 for m in todays if m.get('article'))
    print('%s: %d/%d matches carry an article URL' % (day, linked, len(todays)))
    if missing:
        for fid, hn, an, why in missing:
            print('FAIL', fid, hn, 'x', an, '-', why)
        print('CLOSEOUT FAILED: %d match(es) on %s have no article URL' % (len(missing), day))
        sys.exit(1)
    print('closeout OK for', day)

main()
