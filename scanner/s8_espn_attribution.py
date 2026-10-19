#!/usr/bin/env python3
"""S-008: match ESPN team-news timestamps to the largest |dev| prints in
clv_snapshots.jsonl (Week 6-7 NFL), checking whether news explains outliers.

ESPN injuries endpoint (site.api.espn.com .../teams/{id}/injuries) returns {}
as of 2026-10-19 -- the team-filtered NEWS feed is the working leg.
Keyless, ~1 request per team.
"""
import json, sys, urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

TEAM_ID = {  # ESPN team ids
 'ARI':22,'ATL':1,'BAL':33,'BUF':2,'CAR':29,'CHI':3,'CIN':4,'CLE':5,'DAL':6,
 'DEN':7,'DET':8,'GB':9,'HOU':34,'IND':11,'JAX':30,'KC':12,'LV':13,'LAC':24,
 'LAR':14,'MIA':15,'MIN':16,'NE':17,'NO':18,'NYG':19,'NYJ':20,'PHI':21,
 'PIT':23,'SF':25,'SEA':26,'TB':27,'TEN':10,'WAS':28}
TEAM3 = {'Arizona Cardinals':'ARI','Atlanta Falcons':'ATL','Baltimore Ravens':'BAL',
 'Buffalo Bills':'BUF','Carolina Panthers':'CAR','Chicago Bears':'CHI',
 'Cincinnati Bengals':'CIN','Cleveland Browns':'CLE','Dallas Cowboys':'DAL',
 'Denver Broncos':'DEN','Detroit Lions':'DET','Green Bay Packers':'GB',
 'Houston Texans':'HOU','Indianapolis Colts':'IND','Jacksonville Jaguars':'JAX',
 'Kansas City Chiefs':'KC','Las Vegas Raiders':'LV','Los Angeles Chargers':'LAC',
 'Los Angeles Rams':'LAR','Miami Dolphins':'MIA','Minnesota Vikings':'MIN',
 'New England Patriots':'NE','New Orleans Saints':'NO','New York Giants':'NYG',
 'New York Jets':'NYJ','Philadelphia Eagles':'PHI','Pittsburgh Steelers':'PIT',
 'San Francisco 49ers':'SF','Seattle Seahawks':'SEA','Tampa Bay Buccaneers':'TB',
 'Tennessee Titans':'TEN','Washington Commanders':'WAS'}

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'results'/'s8_espn_attribution.jsonl'

def get_json(url, timeout=30):
    req = urllib.request.Request(url, headers={'User-Agent':'kalshi-lab/1.0'})
    return json.load(urllib.request.urlopen(req, timeout=timeout))

def team_news(abbr, limit=50):
    tid = TEAM_ID[abbr]
    d = get_json(f"https://site.api.espn.com/apis/site/v2/sports/football/nfl/news?limit={limit}&team={tid}")
    return d.get('articles', [])

def norm(ts):
    return (ts or '').replace('Z', '+00:00')


def main(threshold=1.2):
    with open(ROOT/'results'/'clv_snapshots.jsonl') as fh:
        rows=[json.loads(l) for l in fh]
    def pdt(ts):
        try:
            d = datetime.fromisoformat(norm(ts))
        except Exception:
            return None
        return d if d.tzinfo is not None else d.replace(tzinfo=timezone.utc)
    # Select, per (game, team), the pre-kickoff snapshot with the LARGEST
    # |dev_c| (not the latest): the script's job is to explain outlier
    # prints, and a spike that later converged would otherwise be hidden.
    peak={}
    for r in rows:
        kick=pdt(r.get('commence')); ts=pdt(r.get('ts'))
        if kick is None or ts is None or ts>=kick: continue
        if r.get('dev_c') is None: continue
        key=(r.get('game'), r.get('team'))
        prev=peak.get(key)
        if prev is None or abs(r['dev_c']) > abs(prev['dev_c']):
            peak[key]=r
    legs=[r for r in peak.values() if abs(r['dev_c']) >= threshold]
    legs.sort(key=lambda r: -abs(r['dev_c']))
    OUT.parent.mkdir(exist_ok=True)
    # dedup: never re-append the same (game, abbr, news_ts) twice
    seen=set()
    if OUT.exists():
        with open(OUT) as fh:
            for l in fh:
                try:
                    d=json.loads(l); seen.add((d['game'],d['abbr'],d['news_ts']))
                except Exception:
                    pass
    n_out=0; n_skip=0
    with open(OUT,'a') as f:
        for r in legs[:10]:
            snap = datetime.fromisoformat(norm(r['ts']))
            kick = datetime.fromisoformat(norm(r.get('commence')))
            abbr = TEAM3.get(r['team'])
            if not abbr: continue
            try:
                arts = team_news(abbr)
            except Exception as e:
                print(f"news fetch failed for {abbr}: {e}", file=sys.stderr)
                continue
            for a in arts:
                pub = a.get('published')
                try:
                    pdt = datetime.fromisoformat(norm(pub))
                except Exception:
                    continue
                # LOOKAHEAD GUARD (Argon BLOCKER fix 2026-10-19): the article
                # must predate BOTH the snapshot and the kickoff -- in-game
                # and post-game news cannot explain a pre-kickoff print.
                if pdt >= snap or pdt >= kick:
                    continue
                dt_hours = (snap - pdt).total_seconds()/3600
                if dt_hours > 72:
                    continue
                key3=(r['game'],abbr,pub)
                if key3 in seen:
                    n_skip+=1; continue
                seen.add(key3)
                f.write(json.dumps({
                    'game': r['game'], 'team': r['team'], 'abbr': abbr,
                    'dev_c': round(r['dev_c'],2),
                    'consensus_p': r.get('consensus_p'),
                    'snapshot_ts': r['ts'][:16],
                    'news_ts': pub, 'hours_before_snap': round(dt_hours,1),
                    'headline': a.get('headline',''),
                    'type': a.get('type',''),
                })+'\n')
                n_out+=1
    print(f"wrote {n_out} new attribution rows to {OUT} ({n_skip} dupes skipped)")

if __name__ == '__main__':
    main()
