"""V7 Audio Premium A1: prototype CAD, not print-ready.
Original V6 modules are reused in memory. All exports stay in v7/audio_a1.
"""
import math
import sys
import json
from pathlib import Path
import cadquery as cq
from shapely import affinity
from shapely.geometry import Point, box, LineString
from shapely.ops import unary_union
OUT=Path(__file__).resolve().parent/'audio_a1'
OUT.mkdir(exist_ok=True)
sys.path.insert(0,str(OUT.parent.parent/'v6'))
import generer_kimia_v6 as v6
import generer_fixations_v6 as fx
import generer_coque_monobloc_v6 as mono

SCALE=1.06
H_ADD=4.
HP_Y=13.
HP_CUT=63.8  # provisional: confirm actual basket mounting drawing
HP_PCD=79.
PR_X=49.291
PR_Y=-20.
PR_Z=64.
PR_REAR=48. # includes excursion: reject if measured envelope is larger
PR_CUT=52.
SCREEN_FORWARD=3.0
SCREEN_BOSS_END=13.0 # relative to front; 0.2 mm behind new bracket front
LOW_TOP=80.
HIGH_TOP=97.8
SIDE_START=20.
WALL=3.5
CAP=4.
SCREWS=((-28*SCALE,-56*SCALE),(28*SCALE,-56*SCALE),(-18.,54.),(18.,54.))
FEET=((-40.,-42.,8.),(40.,-42.,8.),(0.,57.,5.))

def configure():
    v6.PROFILE=affinity.scale(v6.PROFILE,SCALE,SCALE,origin=(0,0))
    v6.FRONT_Y*=SCALE
    v6.FRONT_HALF_WIDTH*=SCALE
    v6.BODY_TOP+=H_ADD
    mono.UNDER_BASE_SCREWS=SCREWS
    # Screen stays at original z, XVF and upper mounting rise 4 mm.
    # Do NOT scale speaker, electronics or screw dimensions.
configure()
P=v6.PROFILE
# Flat lateral chamber faces; clear screen rear and lower screw bosses/webs.
F=P.buffer(-6.0).intersection(box(-PR_X,-60.,PR_X,60.))
F=F.difference(box(-40.,-100.,40.,-43.))
for x,y in SCREWS:
    pt=Point(x,y)
    nearest=P.boundary.interpolate(P.boundary.project(pt))
    F=F.difference(pt.buffer(7.5).union(LineString([pt,nearest]).buffer(5.0)))
# Tiny rounding for printable corners; no change to outside silhouette.
F=F.buffer(-.35).buffer(.35)
assert F.geom_type=='Polygon' and F.is_valid
I=F.buffer(-WALL)
SIDES=[F.intersection(box(a,-100.,b,100.)) for a,b in [(-100.,-SIDE_START),(SIDE_START,100.)]]

def solid(p,z,h):
    if p.geom_type=='MultiPolygon':
        return union([solid(q,z,h) for q in p.geoms])
    return v6.solid_from_profile(p,z,h)

def union(seq):
    s=seq[0]
    for q in seq[1:]: s=s.union(q)
    return s

def xcyl(r,length,x,y,z):
    return cq.Workplane('XY').newObject([cq.Solid.makeCylinder(r,length,cq.Vector(x,y,z),cq.Vector(1,0,0))])

def B(x,y,z,sx,sy,sz):
    return cq.Workplane('XY').box(sx,sy,sz).translate((x,y,z))

def shell():
    s=mono.shell_mono()
    # Shorten only the rear ends of the two screen bosses; do not touch the facade.
    for x in (-33.,33.):
        s=s.cut(B(x,v6.FRONT_Y+SCREEN_BOSS_END+3.,v6.SCREEN_Z,11.6,6.,11.6))
    # Vertical slits rather than exposed membrane. Preserve exterior envelope.
    # Acoustic free area must be measured and optimised after physical test.
    for sign in (-1,1):
        for dy in (-24,-16,-8,0,8,16,24):
            h=2*math.sqrt(29**2-dy**2)-2
            s=s.cut(B(sign*65,PR_Y+dy,PR_Z,40,5.6,h))
        # Recess inner ribs to reserve outward excursion; outer shape unchanged.
        start=PR_X+2. if sign>0 else -(PR_X+9.)
        s=s.cut(xcyl(27.5,7.,start,PR_Y,PR_Z))
    return s

def chamber():
    z=v6.BASE_H
    s=solid(F,z,LOW_TOP-z)
    for p in SIDES: s=s.union(solid(p,LOW_TOP-.3,HIGH_TOP-LOW_TOP+.3))
    # Connected inner space, side lobes rise above the central ESP shelf.
    air=solid(I,z-.2,LOW_TOP-CAP-z+.2)
    for p in SIDES:
        q=p.buffer(-WALL)
        air=air.union(solid(q,LOW_TOP-CAP-.3,HIGH_TOP-CAP-(LOW_TOP-CAP)+.3))
    # Add sealed local pockets around the conservative PR basket envelope.
    # Maintain a 3 mm radial wall and 0.6 mm basket clearance.
    # Original 52 mm face aperture remains; exterior is audited below.
    for sign in (-1,1):
        def inward(r,depth,offset=0.):
            x=PR_X-offset-depth if sign>0 else -PR_X+offset
            return xcyl(r,depth,x,PR_Y,PR_Z)
        # Rear relief stops 1 mm behind the face: preserve mounting land.
        outer=inward(30.6,25.6)
        pocket=inward(27.6,22.6,1.)
        s=s.union(outer)
        air=air.union(pocket)
    s=s.cut(air)
    for sign in (-1,1):
        start=sign*PR_X-10
        s=s.cut(xcyl(PR_CUT/2,20,start,PR_Y,PR_Z))
        # NO guessed PR bolt pattern: verify on real hardware.
    # Cable passage must be sealed after wiring.
    s=s.cut(v6.axis_y_cylinder(2.,20.,0,35.,LOW_TOP-12))
    return s,air

def base():
    s=v6.slab(0.,v6.BASE_H)
    s=s.cut(v6.cylinder(HP_CUT/2,5.4,0,HP_Y,-.2))
    for angle in (45,135,225,315):
        a=math.radians(angle)
        x=HP_PCD/2*math.cos(a);y=HP_Y+HP_PCD/2*math.sin(a)
        s=s.cut(v6.cylinder(1.7,5.4,x,y,-.2))
    for x,y in SCREWS:
        s=s.cut(v6.cylinder(1.7,5.4,x,y,-.2))
        s=s.cut(v6.cylinder(3.25,2.1,x,y,-.1))
    # Shallow locating lip. Gasket between chamber and socle is required.
    lip=solid(F.buffer(1.5),5.,2.)
    lip=lip.cut(solid(F.buffer(.5),4.9,2.2))
    s=s.union(lip)
    for x,y,r in FEET: s=s.union(v6.cylinder(r,10.,x,y,-10.))
    return s

def screen_retainer():
    # Keep the original three Waveshare and two shell fasteners. Only shorten
    # the standoffs and advance the rear ring, leaving LCD/glass position fixed.
    old=v6.SCREEN_SPACER_LENGTH
    try:
        v6.SCREEN_SPACER_LENGTH=old-SCREEN_FORWARD
        assert v6.SCREEN_SPACER_LENGTH>=3.
        s=v6.retainer_ecran()
    finally:
        v6.SCREEN_SPACER_LENGTH=old
    return s.rotate((0,0,0),(1,0,0),-90).translate((0,v6.FRONT_Y+16.2-SCREEN_FORWARD,v6.SCREEN_Z))

def envelopes():
    # Nominal conservative bounds, NOT manufacturer STEP models.
    hp=v6.cylinder(33.,30.,0,HP_Y,0).union(v6.cylinder(31.,14.,0,HP_Y,30.))
    flange=B(0,HP_Y,-1.,70.,70.,2.).edges('|Z').fillet(7.)
    hp=hp.union(flange)
    prs=[]
    for sign in (-1,1):
        # basket + complete moving rear envelope. 5 mm inward motion included in PR_REAR.
        x0=PR_X-22 if sign>0 else -PR_X
        x1=PR_X-PR_REAR if sign>0 else -PR_X+22
        body=xcyl(27.,22.,x0,PR_Y,PR_Z).union(xcyl(11.,PR_REAR-22,x1,PR_Y,PR_Z))
        flange=B(sign*(PR_X+1.5),PR_Y,PR_Z,3.,64.,64.)
        body=body.union(flange)
        prs.append(body)
    esp=B(0,0,LOW_TOP+8.,37.8,75.4,14.)
    screen=screen_retainer()
    screen=screen.union(v6.axis_y_cylinder(27.5,11.,0,v6.FRONT_Y+.65,v6.SCREEN_Z))
    xvf=v6.cylinder(50.,1.6,0,v6.TOP_CENTER_Y,v6.BODY_TOP+4.8)
    fronts=[]
    for sign in (-1,1):
        start=PR_X+3. if sign>0 else -(PR_X+8.)
        fronts.append(xcyl(26.,5.,start,PR_Y,PR_Z))
    return hp,prs,esp,screen,xvf,fronts

def export(obj,name):
    for ext in ('.stl','.step'):
        cq.exporters.export(obj,str(OUT/(name+ext)),tolerance=.13,angularTolerance=.18)

def run():
    sh=shell();ba=base();ch,air=chamber()
    hp,prs,esp,screen,xvf,fronts=envelopes()
    export(sh,'01_COQUE_V7_AUDIO_PREVIEW')
    export(ba,'02_SOCLE_CE70PR_PREVIEW')
    export(ch,'03_CAISSON_DUAL_PR_PREVIEW')
    retainer=screen_retainer()
    export(retainer,'04_SUPPORT_ECRAN_V7_PREVIEW')
    parts=[sh,ba,ch,hp,*prs,esp,screen,xvf]
    export(cq.Compound.makeCompound([p.val() for p in parts]),'00_V7_AUDIO_ASSEMBLAGE_ENVELOPPES')
    export(cq.Compound.makeCompound([ba.val(),ch.translate((0,0,45)).val(),sh.translate((0,0,150)).val()]),'00_V7_AUDIO_ECLATE')
    results={}
    for name,obj in [('shell',sh),('base',ba),('chamber',ch),('screen_retainer',retainer)]:
        results[name+'_valid']=obj.val().isValid() and len(obj.solids().vals())==1
    # Contact flange/chamber expected; check only independent solids here.
    pairs=[('shell/chamber',sh,ch),('base/chamber',ba,ch),
           ('HP/PR left',hp,prs[0]),('HP/PR right',hp,prs[1]),
           ('PR/PR',prs[0],prs[1]),('PR left/screen',prs[0],screen),
           ('PR right/screen',prs[1],screen),('HP/screen',hp,screen),
           ('ESP/PR left',esp,prs[0]),('ESP/PR right',esp,prs[1]),
           ('ESP/XVF',esp,xvf),('chamber/screen',ch,screen),
           ('HP/chamber',hp,ch),('PR left/shell',prs[0],sh),
           ('PR right/shell',prs[1],sh),('PR left outward/shell',fronts[0],sh),
           ('PR right outward/shell',fronts[1],sh),('HP flange/feet',hp,union([v6.cylinder(r,10.,x,y,-10.) for x,y,r in FEET]))]
    overlaps={name:round(a.val().intersect(b.val()).Volume(),3) for name,a,b in pairs}
    # The inflated basket is intentionally larger than the mounting hole;
    # only check its rear part behind the mounting wall for chamber collisions.
    for sign,pr in zip((-1,1),prs):
        rear=pr.intersect(B(sign*(PR_X-WALL-50.),PR_Y,PR_Z,100.,100.,100.))
        overlaps[f'PR rear {sign}/chamber']=round(rear.val().intersect(ch.val()).Volume(),3)
    # Audit outer pocket clearance from electronics, other parts and swept insertion.
    overlaps['retainer/shell']=round(retainer.val().intersect(sh.val()).Volume(),3)
    overlaps['chamber/ESP']=round(ch.val().intersect(esp.val()).Volume(),3)
    overlaps['chamber/XVF']=round(ch.val().intersect(xvf.val()).Volume(),3)
    # Conservative net volume: subtract occupied envelope volume in cavity.
    occupied=hp.union(prs[0]).union(prs[1])
    gross=air.val().Volume()/1000
    net=gross-air.val().intersect(occupied.val()).Volume()/1000
    # Test chamber insertion, including lateral flanges and screen, at 5 mm steps.
    pack=cq.Compound.makeCompound([ch.val(),prs[0].val(),prs[1].val()])
    insertion=[]
    # 1 mm samples of insertion travel (not a continuous sweep).
    for dz in range(-95,1):
        moved=pack.translate((0,0,dz))
        insertion.append([dz,round(moved.intersect(sh.val()).Volume(),3),round(moved.intersect(screen.val()).Volume(),3)])
    report=dict(screen_retainer_forward_mm=SCREEN_FORWARD,dimensions_mm=[round(P.bounds[2]-P.bounds[0],3),round(P.bounds[3]-P.bounds[1],3),117],
        geometry_valid=results,overlaps_mm3=overlaps,insertion_mm3=insertion,
        gross_ml=round(gross,2),net_conservative_ml=round(net,2),
        status='PREVIEW_ONLY',unknowns=['PR rear depth with mass and excursion','PR bolt pattern','real ESP/connectors','screen M2 screw length / standoff and connector clearance','BME location','gaskets and grille clearance','XVF top without plexi'])
    (OUT/'AUDIT_A1.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2),flush=True)
    # Fail the build rather than declaring a collision-free design when not true.
    assert all(results.values())
    assert max(overlaps.values())<.05, 'Component overlap: review AUDIT_A1.json'
    assert all(max(v[1:])<.05 for v in insertion), 'Insertion overlap: review AUDIT_A1.json'
if __name__=='__main__': run()
