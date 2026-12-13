import io,json,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
r=lambda p:io.open(p,encoding='utf-8').read()
KEYS=['campaigns','age','balance','device','gender','geo','weekly','monthly','plan','plan_all','qual_camp','quiz_qual','lead_types','daily_all','ads','creatives','ikr','meta','todo']
OPT=['camp_weekly','geo_weekly','age_weekly','device_weekly','gender_weekly','ad_img','img_data']
def load(k): return json.dumps(json.loads(r('data/%s.json'%k)),ensure_ascii=False,separators=(',',':'))
data='const DATA={\n'+',\n'.join(k+':'+load(k) for k in KEYS+[o for o in OPT if os.path.exists('data/%s.json'%o)])+'\n};\n'
shell=r('src/shell.html').replace('<!--RP_NOV-->',r('src/rp_nov.html'))
html='<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>СЗСМ: результаты рекламных кампаний</title><link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600;700;800&display=swap&subset=cyrillic" rel="stylesheet"><style>:root{--color-fg:#1f2937;--color-fg-muted:#6b7280;--color-panel:#fff;--color-border-line:#e5e7eb}body{margin:0;background:#f5f3ff;font-family:\'Montserrat\',system-ui,sans-serif}</style><style>'+r('src/base.css')+'\n'+r('src/extra.css')+'</style></head><body>'+shell+'<script>'+data+'</script><script>'+r('src/report.js')+'</script><script>'+r('src/app.js')+'</script></body></html>'
io.open('index.html','w',encoding='utf-8').write(html)
print(len(html))
