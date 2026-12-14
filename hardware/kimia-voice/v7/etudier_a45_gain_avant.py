"""A45 non-destructive front volume study on the actual A43 candidate.
Keep A43 untouched. Test small closed acoustic lobes on central front wall,
not a blanket front extension. Report incremental air gain and clearance.
No final print release.
"""
import json,math,itertools
from pathlib import Path
import cadquery as cq
from shapely.geometry import box
import etudier_a32_montage_cible as a
from auditer_a27_assemblage import hit,measure,valid,bbox,volume
OUT=Path(__file__).parent/"audit_a45_gain_avant"
OUT.mkdir(exist_ok=True)
v=a.v6
def B(*x):return a.B(*x)
def V(w):return volume(w.val())
def save(r): (OUT/"AUDIT_A45.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n")
def export(w,name):
    if not valid(w):return False
    p=OUT/(name+".step")
    cq.exporters.export(w,str(p))
    a.load(p)
    cq.exporters.export(w,str(p.with_suffix(".stl")),tolerance=.13,angularTolerance=.15)
    return True
def hits(w,obs):return {n:round(hit(w,q),6) for n,q in obs.items()}
def clear(h):return max(h.values(),default=0)<.001
def main():
    a.a22.rebuild_profile(2.);a.a19.LOCAL_WALL=3.2;a.a19.BOARD_CLEAR=.65
    ca=a.load(a.HERE/"audit_a42_toit_xvf/A42_CAISSON_TOIT_075_ESSAI.step")
    sh=a.load(a.HERE/"audit_a43_integration/A43_COQUE_OUIES_BME_FERMEES_ESSAI.step")
    ret=a.load(a.HERE/"etude_a34_fixation_ecran/A34_SUPPORT_ECRAN_3M2_ESSAI.step")
    ba=a.load(a.HERE/"audit_a43_integration/A43_SOCLE_BME_AVANT_ESSAI.step")
    cover=a.load(a.HERE/"audit_a43_integration/A43_CACHE_BME_AVANT_ESSAI.step")
    joint=a.load(a.HERE/"audit_a27_assemblage/A27_JOINT_PLAT_TRACAGE_ESSAI.step")
    hp=a.hp_model(); prs=[a.pr_model(s,True)[0] for s in (-1,1)]
    esp=B(0,54.5,65,28,13,64);zpcb=v.BODY_TOP+4.8;cy=v.TOP_CENTER_Y
    xv=a.zc(50.25,1.1,0,cy,zpcb)
    plugs=[B(0,cy+s*18,zpcb-10,33,8,20).rotate((0,cy+s*18,0),(0,cy+s*18,1),90) for s in (-1,1)]
    y=v.FRONT_Y;z=v.SCREEN_Z
    pts=[(0,z-14.85+math.sqrt(38.5**2-14.75**2)),(-14.75,z-14.85),(14.75,z-14.85)]
    def cyl(rad,dep,offset,x=0,zz=z):return a.yc(rad,dep,x,y+offset,zz)
    glass=cyl(27.5,1,.65)
    pcb=cyl(25.5,3.2,1.65).union(cyl(27.5,3.2,1.65).intersect(B(0,y+3.25,z-22,29.5,3.2,20)))
    screen=a.union([glass,pcb]+[cyl(2.5,4,4.85,x,zz) for x,zz in pts])
    # Reserve additional 2mm behind the rear screen bracket and screen
    # (screen cable and screw tool still need separate real checks).
    screen_keepout=ret.union(screen)
    _,air,_=a.a19.chamber(0.,54.5,65.)
    obs=dict(coque=sh,support_ecran=ret,ecran=screen,socle=ba,cache_BME=cover,HP=hp,PR1=prs[0],PR2=prs[1],ESP=esp,XVF=xv,prise1=plugs[0],prise2=plugs[1])
    r={"revision":"A45","source":"A43 intacte","liberation_impression":False,"trials":[],"selection":None,"baseline_screen":{n:measure(ca,w) for n,w in (("support",ret),("ecran",screen),("coque",sh))}}
    save(r)
    # Map real local clearances using small witness boxes in front of wall.
    # This is not a continuous clearance map.
    witnesses=[]
    for x,z0 in itertools.product((-30,-20,-10,0,10,20,30),(12,18,24,30,36,42,48,54,60,66,72,78,84)):
        q=B(x,-48,z0,6,6,6)
        witnesses.append({"x":x,"z":z0,"hits":{n:round(hit(q,w),4) for n,w in (("coque",sh),("support",ret),("ecran",screen),("caisson",ca),("HP",hp),("PR1",prs[0]),("PR2",prs[1]))}})
    r["front_map"]=witnesses;save(r)
    # Lobes are round-corner rectangular in plan, flat in Z. New front
    # wall remains 3.5mm, top/bottom caps 3.5mm. Rear opening extends
    # through original y=-43 front wall into its nominal cavity.
    # No change below z=9 (joint/fasteners). Width constrained to central
    # front flat wall; do not extend into PR mounts.
    jobs=[]
    for label,zlo,zhi in (("bas",10.,25.),("bas_haut",12.,33.),("milieu_bas",21.,42.),("milieu",31.,65.),("haut",64.,76.),("haut_long",60.,79.)):
        for width,dep in itertools.product((24.,40.,56.),(2.,4.,6.,8.)):
            jobs.append((label,0.,width,dep,zlo,zhi))
    # Narrow lobes on either side of central screen, remain within flat wall.
    for x in (-27.,27.):
        for dep in (2.,4.,6.):
            jobs.append(("lateral",x,16.,dep,24.,72.))
    good=[]
    for label,x,width,dep,zlo,zhi in jobs:
        # Rounded corners only in XY; rear plane is deliberately inside ca.
        outer2=box(x-width/2,-43-dep,x+width/2,-35.5).buffer(-.6).buffer(.6)
        if not v.PROFILE.buffer(-4.5).contains(outer2):continue
        # inner side and front walls 3.5, extend rear to y=-35.6
        # where original cavity must cover the entire rear opening.
        inner2=box(x-width/2+3.5,-43-dep+3.5,x+width/2-3.5,-35.6).buffer(-.3).buffer(.3)
        if inner2.is_empty or zhi-zlo<=7.:continue
        outer=a.a1.solid(outer2,zlo,zhi-zlo)
        void=a.a1.solid(inner2,zlo+3.5,zhi-zlo-7.)
        # Check rear opening lies entirely inside original air, rather
        # than piercing an external surface or another wall.
        rear=void.intersect(B(x,-35.8,(zlo+zhi)/2,width,.4,zhi-zlo))
        rearv=V(rear)
        if rearv<.001:continue
        rear_fraction=hit(rear,air)/rearv
        # Added external material only, then carve inner opening.
        added=outer.cut(ca)
        row={"label":label,"center_x":x,"width":width,"extension":dep,"z":[zlo,zhi],"rear_air_fraction":round(rear_fraction,6)}
        r["trials"].append(row)
        if rear_fraction<.999 or hit(rear,ca)>.001:row["reject"]="rear_not_in_existing_air";continue
        row["added_intersections"]=hits(added,obs)
        if not clear(row["added_intersections"]):row["reject"]="component";continue
        # No encroachment on screen keep-out or shell. Only test added
        # region here to avoid rejecting original design clearances.
        row["added_screen_gap"]=round(added.val().distance(screen_keepout.val()),4)
        row["added_shell_gap"]=round(added.val().distance(sh.val()),4)
        if row["added_screen_gap"]<2. or row["added_shell_gap"]<.5:
            row["reject"]="margin";continue
        q=ca.union(outer).cut(void)
        row["valid"]=valid(q)
        if not row["valid"]:row["reject"]="solid";continue
        # New void relative to original nominal air clipped by actual wall.
        # This is incremental proxy, not a physical displacement measure.
        oldair=air.cut(ca)
        gained=void.cut(oldair)
        row["gain_gross_ml"]=round(V(gained)/1000.,5)
        row["gain_net_proxy_ml"]=round(V(gained.cut(a.union([hp]+prs)))/1000.,5)
        # Reject any lost preexisting air from outer addition outside
        # the new void, including near the rear of the new lobe.
        lost=oldair.intersect(q)
        row["lost_existing_air_ml"]=round(V(lost)/1000.,6)
        row["incremental_net_proxy_ml"]=round(row["gain_net_proxy_ml"]-row["lost_existing_air_ml"],5)
        row["joint_coverage"]=round(hit(joint,q)/V(joint),6)
        row["static"]=hits(q,obs)
        if row["incremental_net_proxy_ml"]<=0 or row["joint_coverage"]<.999 or not clear(row["static"]):
            row["reject"]="volume_joint_static";continue
        row["candidate"]=True
        good.append((row,q,void))
    save(r)
    good.sort(key=lambda t:-t[0]["incremental_net_proxy_ml"])
    # Full sampled insertion only for promising candidates. Verify screen
    # bracket is already installed. No claim of cable flex clearance.
    for row,q,void in good[:8]:
        row["path"]=a.path(q,{"coque":sh,"support":ret,"ecran":screen,"ESP":esp,"XVF":xv,"prise1":plugs[0],"prise2":plugs[1]},[(0,0,-d) for d in (0,.25,.5,1,2,4,6,8,12,16,24,40,60,80,100,108)])
        if not row["path"]["ok"]:row["reject"]="insertion";save(r);continue
        row["export"]=export(q,"A45_CAISSON_GAIN_AVANT_ESSAI")
        if row["export"]:
            r["selection"]=row
            cq.exporters.export(cq.Compound.makeCompound([w.val() for w in (q,ret,screen,sh)]),str(OUT/"A45_CONTEXTE_ECRAN.stl"),tolerance=.15,angularTolerance=.15)
            break
    r["limitations"]=["incremental volume is a CAD proxy; recalculate with sealed cavity method A44 if chosen","screen flexible cable/actual tool access not certified","sampled trajectories only; no physical leak test or print release","A43 retained even if an A45 candidate is exported"]
    save(r)
    print("A45 selection",r["selection"],flush=True)
if __name__=="__main__":main()
