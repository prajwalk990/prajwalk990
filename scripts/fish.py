import json,os,sys,urllib.request
u,out=sys.argv[1:3]; token=os.environ["GITHUB_TOKEN"]
q='query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}}}'
r=urllib.request.Request("https://api.github.com/graphql",data=json.dumps({"query":q,"variables":{"u":u}}).encode(),headers={"Authorization":"bearer "+token,"Content-Type":"application/json"})
d=json.load(urllib.request.urlopen(r))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
days=[x["contributionCount"] for w in d["weeks"] for x in w["contributionDays"]]; cells=[]
for i,v in enumerate(days):
 x=32+(i//7)*16;y=58+(i%7)*16;color="#d7ff3c" if v else "#25465a"
 cells.append(f'<rect x="{x}" y="{y}" width="12" height="12" rx="3" fill="{color}"/>')
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="210" viewBox="0 0 1200 210"><rect width="1200" height="210" rx="22" fill="#0d2436"/><text x="32" y="35" fill="#d7ff3c" font-family="monospace" font-size="16">~/fish-tank · contribution graph</text>',*cells,'<g><path d="M0 0 Q-15 -15 -27 0 Q-15 15 0 0" fill="#ff974d"/><circle cx="-7" cy="-3" r="2" fill="white"/><animateMotion path="M80 100 C250 30 500 140 750 80 S1000 140 1120 85" dur="18s" repeatCount="indefinite"/></g>',f'<text x="32" y="195" fill="#b9c8d9" font-family="Arial" font-size="14">{d["totalContributions"]} contributions · active days in lime · empty days in blue</text></svg>']
os.makedirs(os.path.dirname(out),exist_ok=True);open(out,"w").write("".join(s))
