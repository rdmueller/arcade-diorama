"""Setzt den Mini-Automaten aus dem flachen Tinkercad-Drucklayout zusammen.

Im Export liegen die Teile so, wie sie gedruckt werden: zwei Seitenteile (bereits in Einbaulage),
ein Frontstreifen (obj_6) und eine Rueckwand (obj_7) als flache Streifen mit Knicklinien (Filmscharniere).
Das Skript teilt die Dreiecke an den Knicklinien und faltet die Streifen um das Profil der Seitenteile.

Aufruf:  python3 automat_zusammensetzen.py <tinker.obj des Automaten> <Ausgabeordner>
Ausgabe: cabinet_real.obj/.mtl/.json in Automaten-Koordinaten (X Breite, mittig; Y Hoehe ab Boden; Z Tiefe, hinten = 0).
Alle Masse in mm."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from arcade_parse import load
if len(sys.argv) != 3: sys.exit(__doc__)
SRC, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
V,F=load(SRC)
ZC=17.025                       # centre between the side panels (z in the assembled stack)
def vset(o,c): return F[(o,c)]

# ---- front strip: piecewise rigid fold ----
hy=[-76.0,-43.75,0.75,5.25,12.75,44.25,55.25,65.25,79.45]
P=np.array([[-0.45,-44.27],[-32.7,-44.27],[-32.7,0.23],[-37.1,1.14],[-37.1,8.64],[-20.14,35.18],[-31.04,36.62],[-28.30,46.24],[-14.58,42.60]])
for k in range(len(hy)-1): assert abs(np.linalg.norm(P[k+1]-P[k])-(hy[k+1]-hy[k]))<0.08,(k,np.linalg.norm(P[k+1]-P[k]),hy[k+1]-hy[k])
def clip_slab(tri,lo,hi):
    """Clip one triangle (3x3, layout coords) to lo<=y<=hi; returns a list of triangles."""
    poly=[q for q in tri]
    for sign,bound in ((1,lo),(-1,hi)):
        if bound is None: continue
        out=[]
        for i in range(len(poly)):
            p0=poly[i]; p1=poly[(i+1)%len(poly)]; d0=sign*(p0[1]-bound); d1=sign*(p1[1]-bound)
            if d0>=0: out.append(p0)
            if (d0>0 and d1<0) or (d0<0 and d1>0): out.append(p0+(p1-p0)*(d0/(d0-d1)))
        poly=out
        if len(poly)<3: return []
    return [np.array([poly[0],poly[i],poly[i+1]]) for i in range(1,len(poly)-1)]
def split_at(T,ys):
    """Split triangles at the hinge lines ys; returns (triangles, panel index per triangle, source triangle index)."""
    edges=[None]+list(ys)+[None]; outT=[]; outK=[]; src=[]
    for i,tri in enumerate(T):
        y0,y1=tri[:,1].min(),tri[:,1].max()
        for k in range(len(edges)-1):
            lo,hi=edges[k],edges[k+1]
            if (hi is not None and y0>=hi) or (lo is not None and y1<=lo): continue
            for q in clip_slab(tri,lo,hi): outT.append(q); outK.append(k); src.append(i)
    return np.array(outT),np.array(outK),np.array(src)
def fold_strip(T,K):
    out=np.empty_like(T)
    for i,(tri,k) in enumerate(zip(T,K)):
        a0,b0=P[k],P[k+1]; d=(b0-a0)/np.linalg.norm(b0-a0); n=np.array([-d[1],d[0]])
        for j,v in enumerate(tri):
            xy=a0+d*(v[1]-hy[k])+n*(v[2]-2.4); out[i,j]=(xy[0],xy[1],(v[0]-62.1)+ZC)
    return out
# ---- back plate: straight up the back, the part above its hinge folds onto the roof ----
YH=38.5; Kp=np.array([-0.7,YH]); dr=np.array([-0.9665,0.2566]); nin=np.array([-0.2566,-0.9665])
def fold_back(T,K):
    out=np.empty_like(T)
    for i,(tri,k) in enumerate(zip(T,K)):
        for j,(x,y,z) in enumerate(tri):
            xy=np.array([-0.7-z,y]) if k==0 else Kp+dr*(y-YH)+nin*z
            out[i,j]=(xy[0],xy[1],(x-22.6)+ZC)
    return out
def place_block(v): return np.stack([-v[:,2]-0.7,v[:,1],(v[:,0]-22.6)+ZC],1)
ident=lambda v:v
parts={'obj_0':ident,'obj_4':ident,'obj_1':ident,'obj_2':ident,'obj_6':None,'obj_7':None,'obj_8':place_block}
FOLD={'obj_6':(fold_strip,hy[1:-1]),'obj_7':(fold_back,[YH])}
def to_cab(a): return np.stack([a[:,2]-ZC,a[:,1]+46.07,-a[:,0]+1.12],1)   # proper rotation, no mirroring

# ---- colours as on the user's real (single-colour white, hand-painted) print ----
MAT={'white':(0.93,0.93,0.91),'relief':(0.80,0.80,0.79),'black':(0.04,0.04,0.05),'red':(0.86,0.12,0.11),'blue':(0.10,0.42,0.86),'green':(0.16,0.66,0.26),
     'yellow':(0.95,0.80,0.12),'orange':(0.93,0.50,0.13),'steel':(0.55,0.57,0.60),'pcb':(0.07,0.41,0.21),'gold':(0.88,0.68,0.20),'dpcb':(0.0,0.46,0.66),'lcd':(0.03,0.03,0.04),
     'rb0':(0.90,0.16,0.16),'rb1':(0.95,0.52,0.12),'rb2':(0.95,0.82,0.12),'rb3':(0.18,0.68,0.26),'rb4':(0.13,0.45,0.90),'rb5':(0.55,0.28,0.80)}
def mat_for(o,c):
    if o in('obj_0','obj_4'): return 'white' if c=='2829873' else 'relief'
    if o=='obj_7': return 'white' if c=='10988977' else 'red'
    if o=='obj_8': return 'red'
    if o=='obj_1': return {'30377':'dpcb','2829873':'black','6383466':'lcd'}[c]
    if o=='obj_2': return {'1206582':'pcb','2829873':'black','10988977':'steel','14789940':'gold','16089887':'orange','16448250':'white'}[c]
    return {'40919':'blue','2829873':'black','4634441':'green','6383466':'white','11909273':'TEXT','12568524':'steel','15277357':'red','16089887':'orange','16768282':'yellow'}[c]

groups={}   # material -> list of triangles (3x3 arrays)
info={}
for (o,c),tri in F.items():
    if o not in parts: continue
    idx=np.unique(tri); src=np.arange(len(tri))
    if o in FOLD:
        fn,ys=FOLD[o]; T0,Kk,src=split_at(V[tri],ys); folded=fn(T0,Kk); T=to_cab(folded.reshape(-1,3)).reshape(-1,3,3)
    else:
        loc=to_cab(parts[o](V[idx])); remap={g:i for i,g in enumerate(idx)}; T=loc[np.vectorize(remap.get)(tri)]
    m=mat_for(o,c)
    if m=='TEXT':   # marquee letters: one colour per letter (rainbow); letters = connected components, ordered left to right
        par={int(g):int(g) for g in idx}
        def find(a):
            while par[a]!=a: par[a]=par[par[a]]; a=par[a]
            return a
        # merge coincident vertices first (Tinkercad duplicates vertices per face)
        key={}
        for g in idx:
            kk=tuple(np.round(V[g],3)); 
            if kk in key: par[find(int(g))]=find(key[kk])
            else: key[kk]=int(g)
        for a,b,c2 in tri: par[find(int(a))]=find(int(b)); par[find(int(b))]=find(int(c2))
        comp=np.array([find(int(a)) for a in tri[:,0]])[src]; cx=T[:,:,0].mean(1)
        roots=sorted(set(comp),key=lambda r:cx[comp==r].mean()); info['letters']=len(roots)
        for li,r in enumerate(roots): groups.setdefault(f'rb{min(li,5)}',[]).append(T[comp==r])
    else: groups.setdefault(m,[]).append(T)
    if (o,c)==('obj_1','6383466'): lcd=T
    if o=='obj_6' and c=='6383466': strip=T
allv=np.concatenate([np.concatenate(g).reshape(-1,3) for g in groups.values()])
info['bounds']=[np.round(allv.min(0),2).tolist(),np.round(allv.max(0),2).tolist()]

# ---- screen window in the front strip (largest hole of the reclined panel) -> quad for the game image ----
from shapely.geometry import Polygon
from shapely.ops import unary_union
tri6=F[('obj_6','6383466')]; tv=V[tri6]; nrm=np.cross(tv[:,1]-tv[:,0],tv[:,2]-tv[:,0])
top=(nrm[:,2]>1e-9)&(np.abs(tv[:,:,2]-2.4).max(1)<0.02)
U=unary_union([Polygon(q[:,:2]) for q in tv[top] if Polygon(q[:,:2]).area>1e-9]).buffer(0.02).buffer(-0.02)
polys=list(getattr(U,'geoms',[U])); holes=[Polygon(h) for pl in polys for h in pl.interiors]
holes=[h for h in holes if 12.75<h.centroid.y<44.25]; win=max(holes,key=lambda h:h.area); x0,y0,x1,y1=win.bounds
info['window_strip']={'x':[round(x0,2),round(x1,2)],'y':[round(y0,2),round(y1,2)],'holes_in_panel':len(holes)}
corners=np.array([[x0,y0,0.3],[x1,y0,0.3],[x1,y1,0.3],[x0,y1,0.3]])          # bottom-left, bottom-right, top-right, top-left (seen from outside)
info['screen_quad']=np.round(to_cab(fold_strip(corners[None,:3],[4])[0]).tolist()+to_cab(fold_strip(corners[None,[0,2,3]],[4])[0])[2:].tolist(),3).tolist()
kpan=4; d=(P[kpan+1]-P[kpan])/np.linalg.norm(P[kpan+1]-P[kpan]); info['screen_tilt_deg']=round(float(np.degrees(np.arctan2(d[0],d[1]))),1)

with open(os.path.join(OUT,'cabinet_real.mtl'),'w') as f:
    for k,(r,g,b) in MAT.items(): f.write(f'newmtl {k}\nKd {r} {g} {b}\nd 1\nillum 2\n\n')
with open(os.path.join(OUT,'cabinet_real.obj'),'w') as f:
    f.write('mtllib cabinet_real.mtl\n'); vi=1
    for m,lst in groups.items():
        T=np.concatenate(lst); f.write(f'g {m}\nusemtl {m}\n')
        for t in T:
            for p in t: f.write(f'v {p[0]:.4f} {p[1]:.4f} {p[2]:.4f}\n')
        for i in range(len(T)): f.write(f'f {vi+3*i} {vi+3*i+1} {vi+3*i+2}\n')
        vi+=3*len(T)
json.dump(info,open(os.path.join(OUT,'cabinet_real.json'),'w'),indent=1); print(json.dumps(info,indent=1))
