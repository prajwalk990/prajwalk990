import json,os,sys,urllib.request,html
u,out=sys.argv[1:3]; token=os.environ["GITHUB_TOKEN"]
q='query($u:String!){user(login:$u){name contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}'
req=urllib.request.Request("https://api.github.com/graphql",data=json.dumps({"query":q,"variables":{"u":u}}).encode(),headers={"Authorization":"bearer "+token,"Content-Type":"application/json","User-Agent":"profile-city"})
data=json.load(urllib.request.urlopen(req,timeout=30))
if data.get("errors") or not data.get("data",{}).get("user"): raise SystemExit(str(data.get("errors","No public contribution data")))
user=data["data"]["user"]; cal=user["contributionsCollection"]["contributionCalendar"]; weeks=cal["weeks"]; total=cal["totalContributions"]
days=[d for w in weeks for d in w["contributionDays"]]; peak=max([d["contributionCount"] for d in days] or [1])
W,H=1200,620; ox,oy=590,235; sx,sy=12,7
def P(c,r,z=0): return (ox+c*sx-r*sx,oy+c*sy+r*sy-z)
def points(a): return " ".join(f"{x:.1f},{y:.1f}" for x,y in a)
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="620" viewBox="0 0 1200 620" role="img" aria-label="Animated 3D contribution city">','<defs><radialGradient id="sky"><stop stop-color="#1c2451"/><stop offset="1" stop-color="#050711"/></radialGradient><linearGradient id="glow"><stop stop-color="#d7ff3c"/><stop offset="1" stop-color="#38c99a"/></linearGradient></defs>','<rect width="1200" height="620" rx="20" fill="url(#sky)"/>']
for i in range(70):
 x=(i*191+23)%1200;y=(i*73+13)%185;s.append(f'<circle cx="{x}" cy="{y}" r="1.2" fill="white"><animate attributeName="opacity" values=".15;.9;.15" dur="{2+i%5}s" repeatCount="indefinite"/></circle>')
s += [f'<text x="38" y="44" fill="#d7ff3c" font-family="monospace" font-size="15">~/year-in-code</text>',f'<text x="38" y="92" fill="#fff" font-family="Arial" font-size="36" font-weight="700">{total:,} contributions</text>',f'<text x="40" y="121" fill="#aab4d0" font-family="Arial" font-size="16">{html.escape(user.get("name") or u)} · last 12 months</text>']
for wi,w in enumerate(weeks):
 for di,d in enumerate(w["contributionDays"]):
  n=d["contributionCount"]; h=5 if n==0 else 10+90*n/peak
  A=P(wi,di,h); B=P(wi+1,di,h); C=P(wi+1,di+1,h); D=P(wi,di+1,h)
  b=P(wi+1,di); c=P(wi+1,di+1); e=P(wi,di+1)
  col="#26344c" if n==0 else ["#245b50","#23896c","#37b982","#d7ff3c"][min(3,n*4//(peak+1))]
  begin=wi*.025+di*.035
  s.append(f'<g><polygon points="{points([A,B,C,D])}" fill="{col}"><animate attributeName="opacity" values=".72;1;.72" dur="4s" begin="{begin:.2f}s" repeatCount="indefinite"/></polygon><polygon points="{points([B,C,c,b])}" fill="#101d32"/><polygon points="{points([D,C,c,e])}" fill="#17283a"/></g>')
s.append(f'<text x="38" y="580" fill="#9aa9c5" font-family="monospace" font-size="13">{sum(1 for d in days if d["contributionCount"])} active days · buildings rise with daily contributions</text></svg>')
os.makedirs(os.path.dirname(out) or ".",exist_ok=True);open(out,"w",encoding="utf-8").write("".join(s));print("Generated",out)
