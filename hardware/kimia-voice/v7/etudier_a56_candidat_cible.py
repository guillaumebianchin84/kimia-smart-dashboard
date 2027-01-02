"""A56: broad front wall with rounded U relief, using A49 shell and A47 base.
Study only. Preserve PR mounting plane, original lower joint, and A42.
"""
import json,math,itertools
from pathlib import Path
import cadquery as cq
from shapely.geometry import box,Point
import etudier_a32_montage_cible as a
from auditer_a27_assemblage import hit,measure,valid,bbox,volume
OUT=Path(__file__).parent/"audit_a56_candidat_cible"
OUT.mkdir(exist_ok=True)
v=a.v6
def B(*x):return a.B(*x)
def V(w):return volume(w.val())
def hits(w,obs):return {n:round(hit(w,q),6) for n,q in obs.items()}
def clean(d):return max(d.values(),default=0)<.001
def save(r): (OUT/"AUDIT_A56.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n")
def xz(poly,front,back):
    # XY polygon interpreted as XZ, extrusion direction -Y.
    return a.a1.solid(poly,-back,back-front).rotate((0,0,0),(1,0,0),90)
def main():
    a.a22.rebuild_profile(2.);a.a19.LOCAL_WALL=3.2;a.a19.BOARD_CLEAR=.65
    ca=a.load(a.HERE/"audit_a42_toit_xvf/A42_CAISSON_TOIT_075_ESSAI.step")
    sh=a.load(a.HERE/"audit_a49_ecran_y/A49_COQUE_ECRAN_Y_ESSAI.step")
    ba=a.load(a.HERE/"audit_a47_bme_socle_integre/A47_SOCLE_BME_MONOBLOC_ESSAI.step")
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
    # Reserve both PR mounting regions (including real 46mm square screw
    # pattern) and retain A42 face planes. Do not move the membranes.
    guards={};bores={};tools={}
    for s in (-1,1):
      for dy,dz in itertools.product((-23.,23.),repeat=2):
        key="PR_vis_%s_%s_%s"%(s,dy,dz)
        face=s*a.a1.PR_X;fy=a.a1.PR_Y+dy;fz=a.a1.PR_Z+dz
        # Actual CAD A26: blind pilot Ø2.6 x 3.8, pad Ø8.5 x 5.8.
        guards[key]=a.xc(4.25,5.8,face-5.8 if s>0 else face,fy,fz)
        bores[key]=a.xc(1.3,3.8,face-3.8 if s>0 else face,fy,fz)
        tools[key]=a.xc(3.5,25.,face+1 if s>0 else face-26,fy,fz)
    bme=B(0,-52,4,13.5,10.5,19)
    obs=dict(coque=sh,socle=ba,HP=hp,PR1=prs[0],PR2=prs[1],ESP=esp,XVF=xv,prise1=plugs[0],prise2=plugs[1],ecran=screen,BME=bme)
    _,nom_air,_=a.a19.chamber(0.,54.5,65.)
    oldair=nom_air.cut(ca)
    occupied=a.union([hp]+prs)
    r={"revision":"A56","source":"A42+A49+A47","liberation_impression":False,"trials":[],"selection":None,"baseline_net_A44_ml":413.9267}
    good=[]
    # Two vertical side wings, rounded bottom of the central screen notch.
    # An open upward notch is mandatory for the shell equipped with screen.
    # Width kept inside PR planes; thickness around added cavity 3.5mm.
    for width,dep,rad,zlo,zhi in itertools.product((90.,),(8.,),(28.,),(18.,),(92.,)):
        rear=-35.5;front=-43-dep
        notch=Point(0,z).buffer(rad,resolution=32).union(box(-rad,z,rad,zhi+20))
        outer2=box(-width/2,zlo,width/2,zhi).difference(notch).buffer(-.8).buffer(.8)
        inner2=outer2.buffer(-3.5)
        row={"width":width,"extension":dep,"notch_radius":rad,"z":[zlo,zhi],"front_y":front}
        r["trials"].append(row)
        if inner2.is_empty or outer2.geom_type!="Polygon":row["reject"]="profile";continue
        outer=xz(outer2,front,rear+.2)
        void=xz(inner2,front+3.5,rear)
        # Each connected air extension must reach the old cavity.
        # Trim rear opening to pre-existing nominal air, with a robust
        # overlap; preserve any existing PR screw bosses in the area.
        rearw=xz(inner2,rear-.4,rear)
        rear_frac=hit(rearw,oldair)/V(rearw)
        row["rear_air_fraction"]=round(rear_frac,5)
        if rear_frac<.97:row["reject"]="rear_opening";continue
        # Keep existing blind pilot void and backing material; allow merging with pads.
        for pad in guards.values():void=void.cut(pad)
        newouter=outer.cut(oldair)
        for bore in bores.values():newouter=newouter.cut(bore)
        added=newouter.cut(ca).cut(void)
        row["added_hits"]=hits(added,obs)
        if not clean(row["added_hits"]):row["reject"]="added_collision";continue
        # Preserve PR channel voids wherever new solid overlaps the
        # existing nominal air or modeled occupied envelope.
        q=ca.union(newouter).cut(void)
        row["pilot_before"]=hits(ca,bores);row["pilot_after"]=hits(q,bores)
        row["pad_before"]=hits(ca,guards);row["pad_after"]=hits(q,guards)
        row["outside_tool_added"]=hits(q.cut(ca),tools)
        if any(row["pilot_after"][k]>row["pilot_before"][k]+.001 or row["pad_after"][k]<row["pad_before"][k]-.001 for k in bores) or not clean(row["outside_tool_added"]):
            row["reject"]="PR_pilot_pad_tool";continue
        row["valid"]=valid(q);row["solids"]=len(q.val().Solids())
        if not row["valid"] or row["solids"]!=1:row["reject"]="solid";continue
        row["static"]=hits(q,obs)
        row["joint_coverage"]=round(hit(joint,q)/V(joint),6)
        row["new_shell_gap"]=round(added.val().distance(sh.val()),4)
        row["new_screen_gap"]=round(added.val().distance(screen.val()),4)
        if not clean(row["static"]) or row["joint_coverage"]<.999 or row["new_shell_gap"]<.5 or row["new_screen_gap"]<2.:
            row["reject"]="static_margin_joint";continue
        # Only count additional void inside outer, not a nominal exterior.
        gained=void.cut(oldair).cut(occupied)
        lost=oldair.intersect(q)
        row["gain_net_proxy_ml"]=round((V(gained)-V(lost))/1000.,5)
        if row["gain_net_proxy_ml"]<=0:row["reject"]="volume";continue
        good.append((row,q,added))
        save(r)
    save(r)
    good.sort(key=lambda t:-t[0]["gain_net_proxy_ml"])
    for row,q,added in good[:8]:
        offsets=[(0,0,-d) for d in (0,.25,.5,1,2,4,6,8,12,16,24,40,60,80,100,108)]
        row["path"]=a.path(q,dict(coque=sh,ecran=screen,ESP=esp,XVF=xv,prise1=plugs[0],prise2=plugs[1]),offsets)
        if not row["path"]["ok"]:row["reject"]="insertion";save(r);continue
        row["added_path_margin"]=min(round(added.translate(d).val().distance(screen.val()),4) for d in offsets)
        row["added_shell_path_margin"]=min(round(added.translate(d).val().distance(sh.val()),4) for d in offsets)
        # A55 demonstrated nominal insertion passes A42.
        # Compare absolute conservative overlap and new material separately.
        row["PR_lateral_paths"]=[]
        row["PR_conservative_reference"]=[]
        row["PR_conservative_candidate"]=[]
        row["PR_conservative_new_hits"]=[]
        new=q.cut(ca)
        for sign,pr in zip((-1,1),prs):
            ds=[(sign*d,0,0) for d in (0,.25,.5,1,2,3,4,5,6,8,10,12,16,20,24,40,60)]
            nominal=a.pr_model(sign,False)[0]
            row["PR_lateral_paths"].append(a.path(nominal,{"caisson":q},ds))
            row["PR_conservative_reference"].append(a.path(pr,{"caisson":ca},ds))
            row["PR_conservative_candidate"].append(a.path(pr,{"caisson":q},ds))
            row["PR_conservative_new_hits"].append(a.path(pr,{"new_material":new},ds))
        if not all(p["ok"] for p in row["PR_conservative_new_hits"]):
            row["reject"]="new_PR_insertion_collision";save(r);continue
        if row["added_shell_path_margin"]<.5 or not all(p["ok"] for p in row["PR_lateral_paths"]):
            row["reject"]="shell_margin_or_PR_insertion";save(r);continue
        if row["added_path_margin"]<2:row["reject"]="screen_swept_margin";save(r);continue
        p=OUT/"A56_CAISSON_AVANT_U_ESSAI.step"
        cq.exporters.export(q,str(p));a.load(p)
        cq.exporters.export(q,str(p.with_suffix(".stl")),tolerance=.13,angularTolerance=.15)
        cq.exporters.export(cq.Compound.makeCompound([sh.translate((0,0,130)).val(),q.val(),ba.translate((0,0,-45)).val()]),str(OUT/"A56_VUE_ECLATEE_3_PIECES.stl"),tolerance=.13,angularTolerance=.15)
        row["export"]=True;r["selection"]=row;save(r);break
    r["limits"]=["Intermediate A51 U candidate only, not A53+A54 consolidation","Nominal PR insertion and no new conservative insertion collision required; conservative 54mm absolute insertion remains unresolved pending physical dimensions","A49 face circularity unresolved","U lobe geometry only, not physical acoustic seal; check remaining PR round protrusions visually","volume incremental proxy, A44 seal diagnosis pending","PR excursion and cables approximate; no FDM release","A42/A49/A47 unchanged","PR blind pilot and pad geometry from A26; actual screws and driver to verify; no artificial 13mm internal exclusion"]
    save(r);print("A56",r["selection"],flush=True)
if __name__=="__main__":main()
