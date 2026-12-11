import io,json,os,sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
r=lambda p:io.open(p,encoding='utf-8').read()
KEYS=['campaigns','age','balance','device','gender','geo','weekly','monthly','plan','plan_all','qual_camp','quiz_qual','lead_types','daily_all','ads','creatives','ikr']
data='const DATA={\n'+',\n'.join(k+':'+json.dumps(json.loads(r('data/%s.json'%k)),ensure_ascii=False,separators=(',',':')) for k in KEYS)+'\n};\n'
data+="DATA.daily=DATA.daily_all.filter(function(r){return r.source==='Яндекс Директ'}).map(function(r){return {date:r.date,spend:r.spend,impressions:r.impressions,clicks:r.clicks,leads:r.leads,qual:r.qual}});\n"
html='''<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>СЗСМ — Яндекс Директ</title><link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600;700;800&display=swap&subset=cyrillic" rel="stylesheet"><style>:root{--color-fg:#1f2937;--color-fg-muted:#6b7280;--color-panel:#fff;--color-border-line:#e5e7eb}body{margin:0;background:#f5f3ff;font-family:'Montserrat',system-ui,sans-serif}</style></head><body>'''
html+=r('src/page.html')+'<script>'+r('src/d3.min.js')+'</script><script>'+data+'\n'+r('src/shim.js')+'</script><script>'+r('src/page.js')+'\ndash.render();document.addEventListener("click",function(e){if(e.target.closest&&e.target.closest(".sz-nav button"))setTimeout(dash.render,0)});</script></body></html>'
io.open('index.html','w',encoding='utf-8').write(html)
print(len(html))
