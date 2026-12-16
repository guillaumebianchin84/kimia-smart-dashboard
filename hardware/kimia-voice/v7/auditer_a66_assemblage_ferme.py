"""A66: actual closed assembly, section maps, leak localization. Diagnostic only.
Never modify reference CAD or infer watertightness from a solid count.
"""
import json, math, itertools
from pathlib import Path
import cadquery as cq
from PIL import Image, ImageDraw
from shapely.geometry import box, Point
import etudier_a32_montage_cible as a
from auditer_a27_assemblage import hit,measure,valid,bbox,volume
OUT=Path(__file__).parent/"audit_a66_assemblage_ferme"
OUT.mkdir(exist_ok=True)
v=a.v6
def V(w):return volume(w.val())
def save(r): (OUT/"AUDIT_A66.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n")
def export(name,objects):
    q=cq.Compound.makeCompound([w.val() for w in objects])
    cq.exporters.export(q,str(OUT/(name+".stl")),tolerance=.10,angularTolerance=.15)
def main():
    a.a22.rebuild_profile(2.);a.a19.LOCAL_WALL=3.2;a.a19.BOARD_CLEAR=.65
    ca=a.load(a.HERE/"audit_a62_raccords_continus/A62_CAISSON_RACCORDS_ESSAI.step")
    ref=a.load(a.HERE/"audit_a42_toit_xvf/A42_CAISSON_TOIT_075_ESSAI.step")
    sh=a.load(a.HERE/"audit_a49_ecran_y/A49_COQUE_ECRAN_Y_ESSAI.step")
    ba=a.load(a.HERE/"audit_a47_bme_socle_integre/A47_SOCLE_BME_MONOBLOC_ESSAI.step")
    joint=a.load(a.HERE/"audit_a27_assemblage/A27_JOINT_PLAT_TRACAGE_ESSAI.step")
    B=a.B;hp=a.hp_model();pr=[a.pr_model(s,True) for s in (-1,1)]
    prs=[p[0] for p in pr]
    esp=B(0,54.5,65,28,13,64);zpcb=v.BODY_TOP+4.8;cy=v.TOP_CENTER_Y
    xv=a.zc(50.25,1.1,0,cy,zpcb)
    plugs=[B(0,cy+s*18,zpcb-10,33,8,20).rotate((0,cy+s*18,0),(0,cy+s*18,1),90) for s in (-1,1)]
    bme=B(0,-52,4,13.5,10.5,19).cut(a.zc(1.5,19.2,-4.25,-54.75,-5.6))
    y=v.FRONT_Y;z=v.SCREEN_Z
    pts=[(0,z-14.85+math.sqrt(38.5**2-14.75**2)),(-14.75,z-14.85),(14.75,z-14.85)]
    def cyl(rad,dep,offset,x=0,zz=z):return a.yc(rad,dep,x,y+offset,zz)
    glass=cyl(27.5,1,.65)
    pcb=cyl(25.5,3.2,1.65).union(cyl(27.5,3.2,1.65).intersect(B(0,y+3.25,z-22,29.5,3.2,20)))
    screen=a.union([glass,pcb]+[cyl(2.5,4,4.85,x,zz) for x,zz in pts])

    fixed=dict(coque=sh,socle=ba,ecran=screen,ESP=esp,XVF=xv,BME=bme)
    driver=dict(HP=hp,PR1=prs[0],PR2=prs[1])
    r={"revision":"A66","source":"A62+A49+A47, A42 comparison","diagnostic_only":True,"liberation_impression":False,"static":{},"sections":[],"leaks":{}}
    # Real assembly positions, no exploded translations. Alternate plugs
    # are shown only on a separate STL because both are not simultaneously fitted.
    export("A66_ASSEMBLAGE_FERME", [sh,ba,ca,hp,*prs,esp,xv,bme,screen])
    export("A66_INTERIEUR_EQUIPE_SANS_COQUE", [ba,ca,hp,*prs,esp,xv,bme,screen])
    export("A66_ENVELOPPES_CONNECTEURS_XVF", [xv,*plugs])
    r["static"]={n:measure(ca,w) for n,w in dict(fixed,**driver,prise1=plugs[0],prise2=plugs[1]).items()}
    save(r)
    # Sections in XY of the assembled instrument at actual elevations.
    # Grey shell/socle, blue acoustic wall, orange speaker/passives,
    # green electronics, purple connector hypotheses, pale green free space.
    # Projection of a 0.1mm solid slice; not a perspective screenshot.
    colors={"coque":"#687381","socle":"#687381","caisson":"#3475bb","HP":"#e7a24a","PR1":"#e7a24a","PR2":"#e7a24a","ecran":"#31a188","ESP":"#31a188","XVF":"#31a188","BME":"#31a188","prise1":"#a36cc1","prise2":"#a36cc1","libre":"#dcebd4"}
    # Mask the grill openings: the nominal inner contour is only the outer
    # limit of the design region. Actual shell supports, all components,
    # screws and socket hypotheses are removed from each section.
    nominal=v.PROFILE.buffer(-v.WALL-1.0)
    envelope=a.a1.solid(nominal,5.1,89.)
    reserved=dict(fixed,**driver,prise1=plugs[0],prise2=plugs[1])
    for i,(xx,yy) in enumerate(list(a.a1.SCREWS)+[(-55.,-10.),(55.,-10.)]):
        reserved["vis"+str(i)]=a.zc(5.5,35.,xx,yy,-3.)
    # Free region within nominal contour, excluding actual hardware and
    # current chamber. It is not yet a safe new shape or acoustic volume.
    objs=dict(reserved,caisson=ca)
    def drawslice(z):
        slab=B(0,0,z,180,180,.1)
        slices={n:w.intersect(slab) for n,w in objs.items()}
        libre=envelope.intersect(slab)
        for w in slices.values():
            if V(w)>.00001:libre=libre.cut(w)
        slices={"libre":libre,**slices}
        img=Image.new("RGB",(680,720),"white");dr=ImageDraw.Draw(img)
        def xy(p):return (340+p.x*4.5,350+p.y*4.5)
        for n,w in slices.items():
            if V(w)<.00001:continue
            for solid in w.val().Solids():
                verts,tris=solid.tessellate(.15)
                for ids in tris:dr.polygon([xy(verts[i]) for i in ids],fill=colors.get(n,"#b85c5c"))
        dr.text((18,10),f"Z = {z} mm | FRONT = top",fill="black")
        dr.text((18,680),"Blue: caisson   Grey: coque/socle   Orange: HP/PR   Green: electronics",fill="black")
        dr.text((18,698),"Light green: unoccupied region   Purple: XVF plug hypotheses   Red: screws",fill="black")
        img.save(OUT/f"COUPE_Z{z:04.1f}.png")
        r["sections"].append({"z_mm":z,"free_area_mm2":round(V(libre)/.1,2),"file":f"COUPE_Z{z:04.1f}.png"})
        save(r)
    for z in (10.,15.,20.,25.,30.,35.,45.,53.,64.,75.,85.,92.):
        drawslice(z)
    # Acoustic connectivity independent of CAD solid validity. Seal only
    # known functional openings virtually, then compare actual air regions.
    # A full square face cap is a second diagnostic to distinguish a leak
    # around a PR seat from a different wall opening.
    _,air,_=a.a19.chamber(0.,54.5,65.)
    domain=B(0,0,52,200,200,130)
    def airregions(ch,caps):
        d=domain.cut(ch)
        for cap in caps:d=d.cut(cap)
        ss=sorted(d.val().Solids(),key=lambda s:s.Volume(),reverse=True)
        rows=[]
        for i,s in enumerate(ss):
            w=cq.Workplane("XY").newObject([s])
            rows.append({"i":i,"vol_ml":round(V(w)/1000,4),"nominal_overlap_ml":round(hit(w,air)/1000,4),"bbox":bbox(w)})
        return {"regions":rows,"bounded_main":any(x["nominal_overlap_ml"]>50 for x in rows[1:]),"exterior_nominal_overlap_ml":rows[0]["nominal_overlap_ml"] if rows else None}
    caps=[B(0,0,4.9,180,180,.2),v.axis_y_cylinder(2.2,21.,0,34.5,a.a19.Z_TOP-12)]
    roundcaps=[a.xc(28.,.6,a.a1.PR_X-.3 if s>0 else -a.a1.PR_X-.3,a.a1.PR_Y,a.a1.PR_Z) for s in (-1,1)]
    fullcaps=[B(s*a.a1.PR_X,a.a1.PR_Y,a.a1.PR_Z,.6,64.,64.) for s in (-1,1)]
    for name,ch in (("A42",ref),("A62",ca)):
        r["leaks"][name]={}
        for key,c in (("known_ports",caps+roundcaps),("full_PR_seat",caps+fullcaps)):
            r["leaks"][name][key]=airregions(ch,c);save(r)
        # Temporary external collars, never exported as repaired chamber.
        # If they isolate air, the implicated band is a leak candidate;
        # if not, there may be other leaks or inadequate virtual caps.
        if not r["leaks"][name]["full_PR_seat"]["bounded_main"]:
            collars=[]
            for sign in (-1,1):
                collars.append(B(sign*52,-12.5,19.5,24.,87.,25.))
            for key,extra in (("lower_left",collars[:1]),("lower_right",collars[1:]),("both_lower_sides",collars)):
                r["leaks"][name][key]=airregions(ch,caps+fullcaps+extra);save(r)
    r["limits"]=["STEP and component envelopes, not actual vendor models; cables, power connector and physical seals not modeled","free section areas clipped to nominal interior, no continuous clearance or acoustic connectivity implied","virtual collars are localization tests only, not repairs; sealing inference can be inconclusive","A59 XVF insertion remains unresolved","no modification of existing CAD"]
    save(r)
if __name__=="__main__":main()
