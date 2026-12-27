import json,os,urllib.request,datetime as dt,collections
U='this-isSumiya'; OUT=os.environ.get('OUT','assets'); os.makedirs(OUT,exist_ok=True)
M="font-family='ui-monospace,SFMono-Regular,Consolas,monospace'"
S="font-family='Segoe UI,Ubuntu,Helvetica,Arial,sans-serif'"
def save(n,w,h,b):
    open(f'{OUT}/{n}.svg','w').write(f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}' viewBox='0 0 {w} {h}'><rect width='{w}' height='{h}' rx='14' fill='#0d0821'/>{b}</svg>")
def T(x,y,s,size=14,fill='#94a3b8',font=M,extra=''): return f"<text x='{x}' y='{y}' {font} font-size='{size}' fill='{fill}' {extra}>{s}</text>"
def anim(a,v,d,b=0): return f"<animate attributeName='{a}' values='{v}' dur='{d}s' begin='{b}s' repeatCount='indefinite'/>"
def bob(y,d,b=0): return f"<animateTransform attributeName='transform' type='translate' values='0 0;0 {-y};0 0' dur='{d}s' begin='{b}s' repeatCount='indefinite'/>"
def slab(x,y,w,h,z,top,l,r):
    return (f"<polygon points='{x},{y-h} {x+w},{y} {x},{y+h} {x-w},{y}' fill='{top}' stroke='{r}'/>"
            f"<polygon points='{x-w},{y} {x},{y+h} {x},{y+h+z} {x-w},{y+z}' fill='{l}'/>"
            f"<polygon points='{x+w},{y} {x},{y+h} {x},{y+h+z} {x+w},{y+z}' fill='{r}'/>")

def api(path):
    h={'Accept':'application/vnd.github+json','User-Agent':U}
    if os.environ.get('GITHUB_TOKEN'): h['Authorization']='Bearer '+os.environ['GITHUB_TOKEN']
    return json.load(urllib.request.urlopen(urllib.request.Request('https://api.github.com/'+path,headers=h)))

def dashboard():
    today=dt.datetime.now(dt.timezone.utc).date(); since=today-dt.timedelta(days=364)
    repos=[r for r in api(f'users/{U}/repos?per_page=100') if not r['fork'] and r['name']!=U]
    per={};days=[];lang=collections.Counter()
    for r in repos:
        lang.update(list(api(f"repos/{U}/{r['name']}/languages")))
        page=1;c=0
        while r['size']:
            x=api(f"repos/{U}/{r['name']}/commits?author={U}&since={since}T00:00:00Z&per_page=100&page={page}")
            days+=[dt.date.fromisoformat(i['commit']['author']['date'][:10]) for i in x];c+=len(x)
            if len(x)<100: break
            page+=1
        per[r['name']]=c
    b=T(24,32,'// commits per project, last 12 months (public repos)',12,'#64748b')
    top=sorted(per.items(),key=lambda k:-k[1])[:5];mx=max([v for _,v in top]+[1])
    for i,(n,v) in enumerate(top):
        y=55+i*30;w=max(4,v/mx*280)
        b+=T(220,y+12,n[:26],12,'#e2e8f0',M,'text-anchor="end"')+f"<rect x='232' y='{y}' height='15' rx='3' width='{w}' fill='#f472b6'>{anim('opacity','.65;1;.65',3,i*.4)}</rect>"+T(240+w,y+12,v,12)
    wd=[0]*7
    for d in days: wd[(d.weekday()+1)%7]+=1
    b+=T(610,32,'// weekly rhythm',12,'#64748b');mw=max(wd+[1])
    for i,v in enumerate(wd):
        h=max(3,v/mw*130);x=610+i*38
        b+=f"<rect x='{x}' y='{185-h}' width='28' height='{h}' rx='3' fill='#22d3ee'>{anim('opacity','.55;1;.55',3,i*.3)}</rect>"+T(x+14,205,'SMTWTFS'[i],12,'#64748b',M,'text-anchor="middle"')
    b+="<path d='M24 232H876' stroke='#1e293b'/>"+T(24,262,'// languages, by number of projects using each',12,'#64748b')
    tot=sum(lang.values()) or 1;x=24;cols=['#3b82f6','#facc15','#f472b6','#f472b6','#fb923c','#22d3ee']
    top=lang.most_common(5); rest=tot-sum(v for _,v in top)
    if rest: top.append(('Other',rest))
    for i,(n,v) in enumerate(top):
        w=v/tot*852
        b+=f"<rect x='{x}' y='278' width='{w}' height='14' fill='{cols[i]}'/>";x+=w
        lx=24+(i%3)*290;ly=322+(i//3)*26
        b+=f"<circle cx='{lx+5}' cy='{ly-4}' r='5' fill='{cols[i]}'/>"+T(lx+18,ly,f"{n}  · {v}",13,'#e2e8f0')
    save('dashboard',900,370,b)
import datetime as dt
def islands(counts,path,unit='contributions'):
    today=dt.date.today()
    start=today-dt.timedelta(days=(today.weekday()+1)%7+51*7)
    F="font-family='ui-monospace,Consolas,monospace'"
    b="<rect width='900' height='620' rx='14' fill='#0d0821'/>"
    b+=f"<text x='36' y='44' {F} font-size='18' fill='#22d3ee'>// my year in 3D</text><text x='864' y='44' text-anchor='end' {F} font-size='14' fill='#f0abfc'>{sum(v for d,v in counts.items() if start<=d<=today)} {unit}</text>"
    def poly(p,c,o=1): return f"<polygon points='{' '.join(f'{x:.1f},{y:.1f}' for x,y in p)}' fill='{c}' opacity='{o}'/>"
    for q,(ox,oy,col) in enumerate([(160,135,'#22d3ee'),(590,135,'#a78bfa'),(160,400,'#f472b6'),(590,400,'#4ade80')]):
        U,V=18,9
        P=lambda w,d,z=0:(ox+(w-d)*U,oy+(w+d)*V-z)
        A,B,C,D=P(0,0),P(13,0),P(13,7),P(0,7)
        dn=lambda p:(p[0],p[1]+22)
        g=poly([D,C,dn(C),dn(D)],'#1b1240')+poly([C,B,dn(B),dn(C)],'#2a1b5e')+poly([A,B,C,D],'#140d30')
        first=None
        for w in range(13):
            for d in range(7):
                day=start+dt.timedelta(days=(q*13+w)*7+d)
                if day>today: continue
                first=first or day; last=day
                n=counts.get(day,0)
                t=[P(w+.08,d+.08),P(w+.92,d+.08),P(w+.92,d+.92),P(w+.08,d+.92)]
                wave=f"<animate attributeName='opacity' values='.14;.14;.55;.14;.14' keyTimes='0;.35;.5;.65;1' dur='4s' begin='{(w+d)*.12-4:.2f}s' repeatCount='indefinite'/>"
                g+=poly(t,col,.14).replace('/>','>'+wave+'</polygon>')
        for w in range(13):
            for d in range(7):
                day=start+dt.timedelta(days=(q*13+w)*7+d); n=counts.get(day,0)
                if day>today or not n: continue
                h=18+min(n,8)*8
                def tower(z):
                    a,bb,c,e=P(w,d,z),P(w+1,d,z),P(w+1,d+1,z),P(w,d+1,z); a0,b0,c0,e0=P(w,d),P(w+1,d),P(w+1,d+1),P(w,d+1)
                    return [[e,c,c0,e0],[c,bb,b0,c0],[a,bb,c,e]]
                for i,(lo,hi,fill) in enumerate(zip(tower(1),tower(h),[col,col,'#ffffff'])):
                    s=lambda p:' '.join(f'{x:.1f},{y:.1f}' for x,y in p)
                    g+=f"<polygon points='{s(hi)}' fill='{fill}' opacity='{(.55,.8,1)[i]}'><animate attributeName='points' values='{s(lo)};{s(hi)};{s(hi)};{s(lo)}' keyTimes='0;.3;.9;1' dur='6s' repeatCount='indefinite'/></polygon>"
                x,y=P(w+.5,d+.5,h)
                g+=f"<circle cx='{x:.1f}' cy='{y-12:.1f}' r='3' fill='#fff'><animate attributeName='cy' values='{y-8:.1f};{y-42:.1f}' dur='2.5s' begin='{(w%5)*.4}s' repeatCount='indefinite'/><animate attributeName='opacity' values='0;1;0' dur='2.5s' begin='{(w%5)*.4}s' repeatCount='indefinite'/></circle>"
        label=f"{first:%b %Y} - {last:%b %Y}" if first else ''
        g+=f"<text x='{ox+54}' y='{oy+206}' text-anchor='middle' {F} font-size='13' fill='{col}'>{label}</text>"
        b+=f"<g>{g}<animateTransform attributeName='transform' type='translate' values='0 0;0 -9;0 0' dur='{5+q*.6}s' repeatCount='indefinite'/></g>"
    open(path,'w').write(f"<svg xmlns='http://www.w3.org/2000/svg' width='900' height='640' viewBox='0 0 900 640'><rect width='900' height='640' rx='14' fill='#0d0821'/>{b}</svg>")

def contributions():
    q='query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'
    req=urllib.request.Request('https://api.github.com/graphql',json.dumps({'query':q,'variables':{'u':U}}).encode(),{'Authorization':'Bearer '+os.environ['GITHUB_TOKEN'],'User-Agent':U})
    w=json.load(urllib.request.urlopen(req))['data']['user']['contributionsCollection']['contributionCalendar']['weeks']
    return {dt.date.fromisoformat(d['date']):d['contributionCount'] for x in w for d in x['contributionDays']}

dashboard()
islands(contributions(),'assets/graph.svg')
