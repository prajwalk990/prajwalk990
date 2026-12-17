import json,os,sys,urllib.request
u,out=sys.argv[1:3]; token=os.environ["GITHUB_TOKEN"]
q='query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}}}'
r=urllib.request.Request("https://api.github.com/graphql",data=json.dumps({"query":q,"variables":{"u":u}}).encode(),headers={"Authorization":"bearer "+token,"Content-Type":"application/json"})
d=json.load(urllib.request.urlopen(r))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
days=[x["contributionCount"] for w in d["weeks"] for x in w["contributionDays"]]; m=max(days or [1])
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="360" viewBox="0 0 1200 360"><rect width="1200" height="360" rx="24" fill="#10172d"/>',f'<text x="40" y="55" fill="#d7ff3c" font-family="monospace" font-size="20">~/year-in-code · {d["totalContributions"]} contributions</text>']
for i,v in enumerate(days):
 x=70+(i//7)*16; y=275-(i%7)*9; h=8+100*v/m
 s.append(f'<rect x="{x}" y="{y-h}" width="13" height="{h}" rx="2" fill="hsl({120-i/max(1,len(days))*200},75%,{35+v/m*30}%)"/>')
s.append('<text x="40" y="330" fill="#a9b7ce" font-family="Arial" font-size="15">One bar per day · height represents contributions · refreshed daily</text></svg>')
os.makedirs(os.path.dirname(out),exist_ok=True);open(out,"w").write("".join(s))
