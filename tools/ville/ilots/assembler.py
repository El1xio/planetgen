"""Emboîte des modules (formes.py) dans une parcelle, tous posés au sol : la règle de REGLE.md, jugée maille par maille."""
import math
import numpy as np
U = 3
def sens(V,k,mi):
    if mi: V=V[::-1]
    return np.rot90(V,k,(0,1))
def prepare(m,k,mi):
    _c=m.setdefault("vus",{}); c=(k,mi)
    if c in _c: return _c[c]
    V=sens(m["V"],k,mi); P=np.pad(V,1); v=np.argwhere(V); cot=[]
    for a,s in ((0,1),(0,-1),(1,1),(1,-1)): cot.append(np.argwhere(np.roll(P,s,a)&~P)-1)
    dessous=np.argwhere(V&~np.concatenate([np.ones_like(V[:,:,:1]),V[:,:,:-1]],2)); dessous=dessous[dessous[:,2]>0]; dessous=dessous[~V[dessous[:,0],dessous[:,1],0]]  # (une rainure ou une gueule au-dessus de son propre pied se porte seule)
    r=_c[c]=dict(V=V,v=v,c=np.concatenate(cot),d=dessous,pied=int(V[:,:,0].sum()),port=m["port"]); return r
def emboite(M,sol,haut,R,vide=.03,essais=26,compte=None,rates=14,pas=2,niv=None,plafond=None,menu=None,sous=None,tun=None):
    """sol : mailles constructibles (3 m) ; haut : hauteur voulue (m) en chaque maille. Rend les poses (nom, i, j, quart de tour, miroir, niveau).
    niv : sol en mailles de 3 m, 0 au plus bas ; un module part du point le plus bas sous son pied, et s'enterre de 12 m au plus. plafond : hauteur à ne jamais passer (m) ; menu : nombre d'exemplaires permis à chaque petit bouche-trou.
    sous : niveau à ne pas atteindre en chaque maille (le dessous du plancher) ; tun : niveau le plus bas d'un pied au-dessus d'un passage."""
    nx,ny=sol.shape; niv=np.zeros((nx,ny),int) if niv is None else niv; NZ=70+int(niv.max()); B=8; NI=np.pad(niv,B); PR=np.zeros((nx+2*B,ny+2*B),bool); SO=None if sous is None else np.pad(sous,B); TU=None if tun is None else np.pad(tun,B); O=np.zeros((nx+2*B,ny+2*B,NZ+2),np.int8); hors=np.ones((nx+2*B,ny+2*B),bool); hors[B:-B,B:-B]=~sol
    compte=compte if compte is not None else {}; poses=[]; f=0; noms=list(M); aire={n:M[n]["V"].any(2).sum() for n in noms}; hm={n:M[n]["V"].shape[2]*U for n in noms}; total=sol.sum(); sur={n:len(prepare(M[n],0,False)['d'])>0 for n in noms}
    tours=[*[q for part in (.78,.58,.38,.2) for q in (("socle",lambda n:aire[n]>=60 and not sur[n],rates,part),("tete",lambda n:sur[n] and not M[n]["port"],rates//2,part-.1),*([("pont",lambda n:M[n]["port"],rates//2,part-.13)] if part==.58 else []))],("tete",lambda n:(sur[n] or aire[n]>=50) and not M[n]["port"],rates*2,0),("moyen",lambda n:sur[n] or 20<=aire[n]<110,rates),("petit",lambda n:aire[n]<=48,rates),("coin",lambda n:aire[n]<=20,rates)]
    for nom_t,garde,lim,*part in tours:
        C0=[n for n in noms if garde(n)]; f=0
        if not C0: continue
        while f<lim:
            C=[n for n in C0 if menu is None or aire[n]>32 or compte.get(n,0)<menu]
            if not C: break
            best=None; libre=sol&~PR[B:-B,B:-B]
            # (Socles et têtes alternent : tout le sol pris d'abord, aucune tête ne trouverait sa place.)
            if part and libre.sum()<part[0]*total: break
            if libre.sum()<max(4,min(aire[n] for n in C)*.5): break
            po=[(2.5 if sur[n] and nom_t=='tete' else 1)/(1+compte.get(n,0))**1.3 for n in C]
            for n in R.choices(C,po,k=essais):
                q=prepare(M[n],R.randrange(4),R.random()<.5); a,b,c=q["V"].shape
                # (Les coins possibles : au pas de 6 m, là où le pied tombe sur du libre.)
                I,J=np.meshgrid(np.arange(0,nx-a+1,pas),np.arange(0,ny-b+1,pas),indexing="ij"); I,J=I.ravel(),J.ravel()
                if not len(I): continue
                if len(I)>420 and not sur[n]:  # (un surplomb a peu de places : on les essaie toutes)                     # (Au hasard, mais surtout là où il reste de la place : sinon les derniers creux ne sont jamais essayés.)
                    w=libre[np.minimum(I+a//2,nx-1),np.minimum(J+b//2,ny-1)]; k=np.nonzero(w)[0].tolist(); k=np.array(R.sample(k,min(len(k),800))+R.sample(range(len(I)),90)); I,J=I[k],J[k]
                v=q["v"]; pl=v[v[:,2]==0]
                e=np.unique(v[:,:2],axis=0); ok=~hors[I[:,None]+B+e[:,0],J[:,None]+B+e[:,1]].any(1); ok&=~PR[I[:,None]+B+pl[:,0],J[:,None]+B+pl[:,1]].any(1); g=NI[I[:,None]+B+pl[:,0],J[:,None]+B+pl[:,1]]; K=g.min(1); ok&=g.max(1)-K<=4; ok&=True if TU is None else (TU[I[:,None]+B+pl[:,0],J[:,None]+B+pl[:,1]]<=K[:,None]).all(1); ok&=True if SO is None else (K[:,None]+np.array([q['V'][x,y].nonzero()[0].max() for x,y in e])<SO[I[:,None]+B+e[:,0],J[:,None]+B+e[:,1]]).all(1); I,J,K=I[ok],J[ok],K[ok]
                if plafond is not None: ok=c*U<=plafond[np.minimum(I+a//2,nx-1),np.minimum(J+b//2,ny-1)]; I,J,K=I[ok],J[ok],K[ok]
                if not len(I): continue
                ok=~(O[I[:,None]+B+v[:,0],J[:,None]+B+v[:,1],K[:,None]+v[:,2]+1]>0).any(1); I,J,K=I[ok],J[ok],K[ok]
                if not len(I): continue
                d=q["d"]; sup=np.zeros(len(I))
                if len(d):
                    X,Y,Z=I[:,None]+B+d[:,0],J[:,None]+B+d[:,1],K[:,None]+d[:,2]; s=(O[X,Y,Z]>0)|(O[X,Y,np.maximum(Z-1,0)]>0)|(NI[X,Y]>=Z); sup=s.mean(1)
                    if not q["port"]: ok=sup>=.8; I,J,K,sup=I[ok],J[ok],K[ok],sup[ok]
                    if not len(I): continue
                t=q["c"]; co=(O[I[:,None]+B+t[:,0],J[:,None]+B+t[:,1],K[:,None]+t[:,2]+1]>0).mean(1); bas=t[t[:,2]==0]; X,Y=I[:,None]+B+bas[:,0],J[:,None]+B+bas[:,1]; br=(hors[X,Y]|PR[X,Y]).mean(1)
                h=haut[np.minimum(I+a//2,nx-1),np.minimum(J+b//2,ny-1)]; dh=np.abs(c*U-h)/40
                sc=1.5*co+.9*br+(.5 if q["port"] else .9)*(sup if len(d) else 0)-.95*dh+.12*math.log(aire[n])-.3*math.log1p(compte.get(n,0))+np.array([R.random()*.15 for _ in I]); k=int(sc.argmax())
                if best is None or sc[k]>best[0]: best=(sc[k],n,q,int(I[k]),int(J[k]),int(K[k]))
            if best is None: f+=1; continue
            _,n,q,i,j,z=best; v=q["v"]; O[i+B+v[:,0],j+B+v[:,1],z+v[:,2]+1]=1; pl=v[v[:,2]==0]; PR[i+B+pl[:,0],j+B+pl[:,1]]=True; k,mi=next((k,mi) for k in range(4) for mi in (False,True) if prepare(M[n],k,mi) is q)
            # (On ne remplit plus sous un surplomb : rien n'y tiendrait.)
            poses.append((n,i,j,k,mi,z)); compte[n]=compte.get(n,0)+1; f=0
    plein=((O[B:-B,B:-B,1:].any(2)|PR[B:-B,B:-B])&sol).sum()/max(total,1); return poses,O[B:-B,B:-B,1:],float(plein)
