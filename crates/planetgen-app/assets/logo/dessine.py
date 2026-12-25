# Dessine les pistes de logo de planetgen (SVG). Python seul, sans dépendance.
import math, random, os
D=os.path.dirname(os.path.abspath(__file__))
NUIT,OR,ENCRE="#080B13","#E2BE70","#ECE8DE"
MER,TERRE,OMBRE="#2F6E8C","#E2BE70","#15344A"
R=200; C=256

def bruit(seed):
    p=list(range(256)); random.Random(seed).shuffle(p); p+=p
    v=random.Random(seed+1); val=[v.uniform(-1,1) for _ in range(256)]
    s=lambda t:t*t*t*(t*(t*6-15)+10)
    def n(x,y,z):
        X,Y,Z=(math.floor(a) for a in (x,y,z)); u,w,q=s(x-X),s(y-Y),s(z-Z)
        r=0
        for i in (0,1):
            for j in (0,1):
                for k in (0,1):
                    h=val[p[p[p[(X+i)&255]+((Y+j)&255)]+((Z+k)&255)]]
                    r+=h*(u if i else 1-u)*(w if j else 1-w)*(q if k else 1-q)
        return r
    return n

def champ(seed,freq,octs):
    n=bruit(seed)
    def f(px,py):
        x,y=(px-C)/R,(py-C)/R; d=math.hypot(x,y)
        if d>1: x,y,z=x/d,y/d,0
        else: z=math.sqrt(1-d*d)
        x,y=.79*x-.61*y,.61*x+.79*y; y,z=.76*y-.65*z,.65*y+.76*z  # hors des axes du bruit
        return sum(n(x*freq*2**o+9,y*freq*2**o+9,z*freq*2**o+9)*.5**o for o in range(octs))
    return f

N=110; A0=C-R-14; PAS=(2*R+28)/N
def grille(f): return [[f(A0+i*PAS,A0+j*PAS) for i in range(N+1)] for j in range(N+1)]
def contours(g,niv,ferme=False):
    v=lambda i,j:(-9 if ferme and (i in(0,N) or j in(0,N)) else g[j][i]-niv)
    suiv={}
    def pt(a,b):
        va,vb=v(*a),v(*b); t=va/(va-vb); return (A0+(a[0]+t*(b[0]-a[0]))*PAS, A0+(a[1]+t*(b[1]-a[1]))*PAS)
    seg=[]
    for j in range(N):
        for i in range(N):
            c=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; e=[]
            for k in range(4):
                a,b=c[k],c[(k+1)%4]
                if (v(*a)>0)!=(v(*b)>0): e.append(tuple(sorted((a,b))))
            for k in range(0,len(e)-1,2): seg.append((e[k],e[k+1]))
    adj={}
    for a,b in seg: adj.setdefault(a,[]).append(b); adj.setdefault(b,[]).append(a)
    vus=set(); out=[]
    for dep in sorted(adj,key=lambda k:len(adj[k])):
        if dep in vus: continue
        ch=[dep]; vus.add(dep)
        while True:
            s=[x for x in adj[ch[-1]] if x not in vus]
            if not s: break
            ch.append(s[0]); vus.add(s[0])
        clos=len(ch)>2 and ch[0] in adj[ch[-1]]
        P=[pt(*k) for k in ch]
        for _ in range(3):
            L=len(P); P=[((P[k-1][0]+2*P[k][0]+P[(k+1)%L][0])/4,(P[k-1][1]+2*P[k][1]+P[(k+1)%L][1])/4) if clos or 0<k<L-1 else P[k] for k in range(L)]
        aire=max(p[0] for p in P)-min(p[0] for p in P)+max(p[1] for p in P)-min(p[1] for p in P)
        out.append((P,clos,aire))
    return out
def chemin(cs,mini):
    d=""
    for P,clos,a in cs:
        if a<mini: continue
        Q=P[::2] if len(P)>8 else P
        d+="M"+"L".join(f"{x:.1f} {y:.1f}" for x,y in Q)+("Z" if clos else "")
    return d

def graticule(nm,np,tilt,ep):
    s=f'<g fill="none" stroke="{OR}" stroke-width="{ep}" transform="rotate({tilt} {C} {C})">'
    for k in range(nm):
        rx=R*abs(math.cos(math.pi*k/nm))
        s+= f'<ellipse cx="{C}" cy="{C}" rx="{rx:.1f}" ry="{R}"/>' if rx>1 else f'<path d="M{C} {C-R}V{C+R}"/>'
    for k in range(1,np):
        y=R*math.cos(math.pi*k/np); w=R*math.sin(math.pi*k/np)
        s+=f'<path d="M{C-w:.1f} {C-y:.1f}H{C+w:.1f}"/>'
    return s+"</g>"

def A(petit=False):
    t=20
    g=grille(champ(9,1.5,2 if petit else 4)); vals=sorted(x for l in g for x in l); niv=vals[int(len(vals)*.56)]
    terre=chemin(contours(g,niv,True),60 if petit else 22)
    ep=20 if petit else 6
    # moitié construite : à droite d'un méridien incliné
    rx=60
    demi=f'M{C} {C-R}A{R} {R} 0 0 1 {C} {C+R}A{rx} {R} 0 0 1 {C} {C-R}Z'
    return f'''<defs><clipPath id="a1"><path d="{demi}" transform="rotate({t} {C} {C})"/></clipPath><clipPath id="a2"><circle cx="{C}" cy="{C}" r="{R}"/></clipPath></defs>
{graticule(2 if petit else 6,2 if petit else 6,t,ep)}
<g clip-path="url(#a1)"><g clip-path="url(#a2)"><circle cx="{C}" cy="{C}" r="{R+4}" fill="{MER}"/><path d="{terre}" fill="{ENCRE}" fill-rule="evenodd"/></g></g>
<circle cx="{C}" cy="{C}" r="{R}" fill="none" stroke="{OR}" stroke-width="{ep}"/>'''

def B(petit=False):
    g=grille(champ(2,1.25,1 if petit else 2)); vals=sorted(x for l in g for x in l)
    qs=[.3,.7] if petit else [.08,.2,.32,.44,.56,.68,.8,.9]
    ep=22 if petit else 6.5
    s=f'<defs><clipPath id="b1"><circle cx="{C}" cy="{C}" r="{R}"/></clipPath></defs><g clip-path="url(#b1)" fill="none" stroke="{OR}" stroke-width="{ep}" stroke-linejoin="round">'
    for q in qs: s+=f'<path d="{chemin(contours(g,vals[int(len(vals)*q)]),40)}"/>'
    hq=vals[int(len(vals)*(.86 if petit else .9))]
    s+=f'<path d="{chemin(contours(g,hq,True),20)}" fill="{OR}" fill-rule="evenodd" stroke="none"/></g>'
    return s+f'<circle cx="{C}" cy="{C}" r="{R}" fill="none" stroke="{OR}" stroke-width="{ep*1.4:.1f}"/>'

def Cc(petit=False):
    # p : le croissant éclairé fait la panse, la hampe descend du limbe gauche
    r=150; cx,cy=276,206; e=52
    r2=112; dx=-20; dy=-16
    return f'''<path fill="{OR}" fill-rule="evenodd" d="M{cx-r} {cy}a{r} {r} 0 1 0 {2*r} 0a{r} {r} 0 1 0 {-2*r} 0ZM{cx+dx-r2+4} {cy+dy}a{r2} {r2} 0 1 1 {2*r2} 0a{r2} {r2} 0 1 1 {-2*r2} 0Z"/>
<path fill="{OR}" d="M{cx-r} {cy}V470H{cx-r+e}V{cy+80}Z"/>'''

def svg(corps,fond=True):
    f=f'<rect width="512" height="512" rx="112" fill="{NUIT}"/>' if fond else ''
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">{f}{corps}</svg>\n'
noms=[("a-genese",A),("b-relief",B),("c-lettre-p",Cc)]
h=f'<meta charset="utf-8"><style>body{{margin:0;background:{NUIT};color:{ENCRE};font:15px Georgia;width:1500px}}.r{{display:flex;align-items:center;gap:44px;padding:26px 50px;height:300px;border-bottom:1px solid #20263a}}.w{{font-size:76px;letter-spacing:-1.5px;flex:1}}.w b{{font-weight:400;color:{OR}}}.i{{border-radius:22%;outline:1px solid #252c42}}.l{{width:24px;color:{OR};font-size:26px}}</style>'
for n,f in noms:
    for suf,p,fo in(("",False,True),("-petit",True,True),("-transparent",False,False)):
        open(f"{D}/{n}{suf}.svg","w",encoding="utf-8").write(svg(f(p),fo))
    h+=f'<div class="r"><span class="l">{n[0].upper()}</span><img src="{n}-transparent.svg" width="290"><span class="w">planet<b>gen</b></span>'+"".join(f'<img class="i" src="{n}{"-petit" if t<=48 else ""}.svg" width="{t}">' for t in(128,48,32,16))+'</div>'
open(f"{D}/planche.html","w",encoding="utf-8").write(h)
