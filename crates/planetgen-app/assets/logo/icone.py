# Fabrique l'icône de planetgen (logo B) : planetgen.ico et logo.png, rendus par Edge.
#   python icone.py DOSSIER_DE_SORTIE
import os, struct, subprocess, sys, tempfile
D=os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode=True
src=open(D+"/dessine.py",encoding="utf-8").read().split("noms=[")[0]
ns={"__file__":D+"/dessine.py"}; exec(src,ns)
EDGE=r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
tmp=tempfile.mkdtemp()
def rendu(svg,t,nom):
    h=f"{tmp}/{nom}.html"; p=f"{tmp}/{nom}.png"
    open(h,"w",encoding="utf-8").write(f'<style>body{{margin:0;overflow:hidden}}svg{{display:block;width:{t}px;height:{t}px}}</style>{svg}')
    subprocess.run([EDGE,"--headless","--disable-gpu","--hide-scrollbars",f"--user-data-dir={tmp}/edge","--default-background-color=00000000","--force-device-scale-factor=1",f"--window-size={t},{t}",f"--screenshot={p}","file:///"+h.replace("\\","/")],stderr=subprocess.DEVNULL,check=True)
    b=open(p,"rb").read(); w,hh=struct.unpack(">II",b[16:24]); assert (w,hh)==(t,t),(w,hh); return b
# Aux petites tailles : dessin simplifié, agrandi dans la tuile.
grand=ns["svg"](ns["B"]())
def petit(z): return ns["svg"](f'<g transform="translate(256 256) scale({z}) translate(-256 -256)">{ns["B"](True)}</g>')
def mini():  # une seule courbe, pour 16 et 20 px
    g=ns["grille"](ns["champ"](2,1.25,1)); v=sorted(x for l in g for x in l)
    d=ns["chemin"](ns["contours"](g,v[int(len(v)*.6)]),90); o=ns["OR"]
    return ns["svg"](f'<g transform="translate(256 256) scale(1.12) translate(-256 -256)" fill="none" stroke="{o}"><clipPath id="m"><circle cx="256" cy="256" r="200"/></clipPath><path clip-path="url(#m)" stroke-width="34" d="{d}"/><circle cx="256" cy="256" r="200" stroke-width="41"/></g>')
ims=[(t,rendu(mini() if t<=20 else petit(1.14) if t<=48 else grand,t,f"i{t}")) for t in (16,20,24,32,40,48,64,128,256)]
o=struct.pack("<HHH",0,1,len(ims)); pos=6+16*len(ims)
for t,b in ims: o+=struct.pack("<BBBBHHII",t%256,t%256,0,0,1,32,len(b),pos); pos+=len(b)
out=sys.argv[1]; os.makedirs(out,exist_ok=True)
open(out+"/planetgen.ico","wb").write(o+b"".join(b for _,b in ims))
open(out+"/icone-fenetre.png","wb").write(rendu(petit(1.14),256,"f"))
open(out+"/logo.png","wb").write(rendu(ns["svg"](f'<circle cx="256" cy="256" r="200" fill="{ns["NUIT"]}"/>'+ns["B"](),False).replace('0 0 512 512','50 50 412 412'),256,"l"))
