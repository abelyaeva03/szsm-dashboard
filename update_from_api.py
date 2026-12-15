#!/usr/bin/env python3
"""Daily update of data/*.json from Direct API output files (staged from Alla's Mac).
Usage: python3 update_from_api.py /mnt/user-data/uploads/szsm-report
Does: copy weekly sets, refresh Direct rows in daily_all, write meta.json, run build.py.
Leads for NEW days come from the API (qual=0); older rows keep sheet/Calltouch leads.
"""
import json, os, shutil, subprocess, sys, datetime

src = sys.argv[1] if len(sys.argv) > 1 else '/mnt/user-data/uploads/szsm-report'
root = os.path.dirname(os.path.abspath(__file__))
D = lambda n: os.path.join(root, 'data', n)

MAP = {'out_camp_weekly': 'camp_weekly', 'out_geo_weekly': 'geo_weekly', 'out_age_weekly': 'age_weekly',
       'out_gender_weekly': 'gender_weekly', 'out_device_weekly': 'device_weekly',
       'out_ad_img': 'ad_img', 'out_img_data': 'img_data'}
for a, b in MAP.items():
    p = os.path.join(src, a + '.json')
    json.load(open(p))  # validate
    shutil.copy(p, D(b + '.json'))

api = json.load(open(os.path.join(src, 'out_daily_direct.json')))
daily = json.load(open(D('daily_all.json')))
have = {r['date'] for r in daily if r['source'] == 'Яндекс Директ'}
FROM = '2026-12-01'  # do not touch older history
warn = []
for r in daily:
    if r['source'] != 'Яндекс Директ' or r['date'] < FROM:
        continue
    a = next((x for x in api if x['date'] == r['date']), None)
    if not a:
        continue
    if r['spend'] and abs(r['spend'] - a['spend']) / max(r['spend'], 1) > 0.01:
        warn.append(r['date'])
    r['spend'], r['impressions'], r['clicks'] = a['spend'], a['impressions'], a['clicks']
added = []
for a in api:
    if a['date'] >= FROM and a['date'] not in have:
        daily.append({'date': a['date'], 'source': 'Яндекс Директ', 'spend': a['spend'],
                      'impressions': a['impressions'], 'clicks': a['clicks'], 'leads': a['leads'], 'qual': 0})
        added.append(a['date'])
daily.sort(key=lambda r: (r['date'], r['source']))
json.dump(daily, open(D('daily_all.json'), 'w'), ensure_ascii=False)

last = max(a['date'] for a in api)
m = json.load(open(D('meta.json')))
sd = m.get('sheet_date', '2026-12-10')
m['sheet_date'] = sd
fmt = lambda s: datetime.date.fromisoformat(s).strftime('%d.%m')
new_from = min(added) if added else None
m.update(updated=datetime.date.today().isoformat(), last_data=last,
         notes=('Директ: расход, показы, клики и недели по кампаниям, гео, возрасту, полу и устройствам из API до %s. '
                % fmt(last)) +
               ('Лиды за %s и позже из API, квал не проставлен. ' % fmt(new_from) if new_from else '') +
               'Квал по кампаниям, баланс Calltouch, ВК по источникам, объявления и креативы: на %s.' % fmt(sd))
json.dump(m, open(D('meta.json'), 'w'), ensure_ascii=False)

r = subprocess.run([sys.executable, os.path.join(root, 'build.py')], cwd=root, capture_output=True, text=True)
print(r.stdout[-300:], r.stderr[-300:])
sz = os.path.getsize(os.path.join(root, 'index.html'))
print('last_data', last, 'added', added, 'spend_diff>1%', warn, 'index.html', sz)
if r.returncode or sz < 1_000_000:
    sys.exit('BUILD FAILED')
