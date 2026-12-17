import json,os,sys,urllib.request
u,out=sys.argv[1:3]; token=os.environ["GITHUB_TOKEN"]
q='query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{weekday contributionCount}}}}}}'
req=urllib.request.Request("https://api.github.com/graphql",data=json.dumps({"query":q,"variables":{"u":u}}).encode(),headers={"Authorization":"bearer "+token,"Content-Type":"application/json","User-Agent":"profile-fish"})
data=json.load(urllib.request.urlopen(req,timeout=30))
if data.get("errors") or not data.get("data",{}).get("user"): raise SystemExit(str(data.get("errors","No public contribution data")))
cal=data["data"]["user"]["contributionsCollection"]["contributionCalendar"]; weeks=cal["weeks"]; total=cal["totalContributions"]
cols=len(weeks); cell=12; gap=4; gx=35; gy=65; W=gx*2+cols*(cell+gap); H=205
days=[(c,d["weekday"],d["contributionCount"]) for c,w in enumerate(weeks) for d in w["contributionDays"]]
active=sum(n>0 for _,_,n in days); empty=len(days)-active
s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Animated fish swimming across GitHub contribution graph">','<defs><linearGradient id="water" x2="0" y2="1"><stop stop-color="#14204a"/><stop offset="1" stop-color="#061722"/></linearGradient><linearGradient id="fish"><stop stop-color="#ffc15e"/><stop offset="1" stop-color="#ff713d"/></linearGradient></defs>',f'<rect width="{W}" height="{H}" rx="18" fill="url(#water)"/>',f'<text x="{gx}" y="32" fill="#d7ff3c" font-family="monospace" font-size="14">~/fish-tank</text>',f'<text x="{W-gx}" y="32" text-anchor="end" fill="#9db2c8" font-family="monospace" font-size="12">the fish swims through your contribution year</text>']
for i in range(9):
 x=50+(i*113)%(W-100);s.append(f'<circle cx="{x}" cy="195" r="{2+i%3}" fill="none" stroke="#bcecff" opacity=".4"><animate attributeName="cy" values="195;45" dur="{6+i%4}s" begin="{i*.7}s" repeatCount="indefinite"/></circle>')
for c,r,n in days:
 x=gx+c*(cell+gap);y=gy+r*(cell+gap);color="#26384b" if n==0 else ["#245b50","#23896c","#37b982","#d7ff3c"][min(3,n//3)]
 s.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2" fill="{color}"/>')
s.append(f'<g><path d="M-30 0 L-50 -14 L-46 0 L-50 14 Z" fill="#ff8a3d"><animateTransform attributeName="transform" type="rotate" values="-12 -30 0;12 -30 0;-12 -30 0" dur=".65s" repeatCount="indefinite"/></path><ellipse cx="-13" cy="0" rx="25" ry="16" fill="url(#fish)"/><circle cx="-4" cy="-4" r="4" fill="white"/><circle cx="-3" cy="-4" r="1.7" fill="#101426"/><animateMotion path="M -60 118 C 100 50 240 150 420 100 S 760 55 {W+60} 108" dur="16s" repeatCount="indefinite" rotate="auto"/></g>')
s.append(f'<text x="{gx}" y="{H-12}" fill="#9db2c8" font-family="monospace" font-size="11">{active} active days · {total:,} contributions · {empty} quiet days</text><rect x=".75" y=".75" width="{W-1.5}" height="{H-1.5}" rx="18" fill="none" stroke="#fff" stroke-opacity=".15"/></svg>')
os.makedirs(os.path.dirname(out) or ".",exist_ok=True);open(out,"w",encoding="utf-8").write("".join(s));print("Generated",out)
