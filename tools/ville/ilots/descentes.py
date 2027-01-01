"""Générateur, sans rien de placé à la main : où s'ouvrent les cuvettes, les rues basses qui les relient, et les descentes cachées.
Une descente cachée part du flanc d'une allée ou d'une rue, tourne sous les bâtiments par des marches ou de petites pentes, et rejoint la ville basse.
Tout se joue sur une trame de 12 m (4 mailles de 3 m) ; seules entrées : les axes, les tours, le sol, et une graine."""
import heapq, math
PAS=4; DIRS=((1,0),(-1,0),(0,1),(0,-1))
def cuves(dA,tour_loin,R,W,H,BAS):
    """Les creux du terrain : au plus loin des axes et des tours, espacés ; les plus larges descendent au niveau -1, une sur deux sous les bâtiments."""
    L=[]
    for x in range(18,W-12,12):
        for y in range(18,H-12,12):
            a=float(dA[y,x]); b=min(x,y,W-x,H-y)
            if min(a,b)>=62 and tour_loin[y,x]>=62: L.append((min(a,130,b)+R.random()*45,x,y,min(a,b)))
    L.sort(reverse=True); C=[]; G=[]; n=0
    for _,x,y,a in L:
        if all(math.hypot(x-c[0],y-c[1])>205 for c in C):
            if a>=100:
                if n%2: G.append(len(C)); C.append((x,y,84,BAS))
                else: C.append((x,y,int(min(a*.92,125)),BAS))
                n+=1
            else: C.append((x,y,int(a*.95),R.choice((-12,-18))))
    return C,tuple(G)
def relie(deb,fini,libre,R,NX,NY,brut=3.):
    """Le chemin le moins cher sur la trame, d'un point de départ à un nœud qui convient. Le prix de chaque nœud est tiré au sort : le chemin serpente."""
    prix={}; vu={}; T=[(0.,0,deb,None,(0,0))]; k=0
    while T:
        c,_,n,av,d=heapq.heappop(T)
        if (n,d) in vu: continue
        vu[n,d]=av
        if fini(n):
            P=[n]; e=(n,d)
            while vu[e] is not None: e=vu[e]; P.append(e[0])
            return P[::-1]
        for v in DIRS:
            m=(n[0]+v[0],n[1]+v[1])
            if (v[0]==-d[0] and v[1]==-d[1] and d!=(0,0)) or not(2<=m[0]<NX-2 and 2<=m[1]<NY-2) or not libre(n,m): continue
            if m not in prix: prix[m]=1+brut*R.random()
            k+=1; heapq.heappush(T,(c+prix[m]+(0 if v==d else .6),k,m,(n,d),v))
def profil(n,R):
    """Allure de chaque tronçon : des marches surtout, parfois une petite pente ou un palier."""
    return [R.choices((1.5,.42,0.),(.68,.24,.08))[0] for _ in range(n)]
def marche(dep,d,z,R,NX,NY,ok,BAS,w=2):
    """Une descente au hasard : de nœud en nœud, on tourne souvent, on descend, jusqu'au niveau -1. ok(maille, z) dit si l'on passe. Un tournant est un palier ; tout droit, la pente continue.
    Rend les nœuds et les pentes."""
    P=[dep]; A=[]; vus={dep}; droit=0
    while z>BAS+.01 and len(P)<24:
        n=P[-1]; ch=[v for v in DIRS if v!=(-d[0],-d[1]) and (n[0]+v[0],n[1]+v[1]) not in vus]
        if len(P)==1: ch=[d]
        if not ch: return None
        v=R.choices(ch,[(2.6 if droit<1 else 1.3 if droit<2 else .25) if c==d else 1. for c in ch])[0]; p=profil(1,R)[0]; p=1.5 if len(P)==1 and R.random()<.5 else p; zz=max(BAS,z-p*(PAS if v==d and A else PAS-w)); m=(n[0]+v[0],n[1]+v[1])
        if not(2<=m[0]<NX-2 and 2<=m[1]<NY-2) or not ok(n,m,z,zz): return None
        droit=droit+1 if v==d else 0; d=v; z=zz; P.append(m); A.append(p); vus.add(m)
    return (P,A) if z<=BAS+.01 else None
if __name__=="__main__":
    import random
    R=random.Random(1); mur={(x,10) for x in range(20) if x!=13}
    p=relie((5,5),lambda n:n==(5,15),lambda a,b:b not in mur,R,24,24); assert p[0]==(5,5) and p[-1]==(5,15) and (13,10) in p and all(abs(a[0]-b[0])+abs(a[1]-b[1])==1 for a,b in zip(p,p[1:]))
    q=next(filter(None,(marche((9,9),(1,0),0.,R,40,40,lambda *a:True,-36) for _ in range(200)))); assert len(set(q[0]))==len(q[0]) and len(q[1])==len(q[0])-1 and sum(4*a for a in q[1])>=36; print("bon")
