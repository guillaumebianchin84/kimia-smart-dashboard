"""V7 A10 acoustic-rear-pocket study, separate from approved A3.

Explores horizontal-long-edge ESP vertical board (64 X 13 Y 28 Z)
with a sealed inset pocket cut into the rear wall, while reclaiming
an upper central acoustic extension.
A1/A2/A3 and exterior are unchanged. Prototype NOT print-ready.
"""
import json
from pathlib import Path
from shapely.geometry import box
import cadquery as cq
import generer_kimia_v7_audio_a3_design as a3

a1=a3.a1;v6=a3.v6
OUT=Path(__file__).parent/'audio_a10_study'
OUT.mkdir(exist_ok=True)
PCB_DIMS=(64.,13.,28.)
PCB_POSITIONS=((0.,25.,65.),(0.,35.,65.))
CLEARANCE=2.
WALL=3.5
ROOF_Z=94.
BASE_ROOF=a1.LOW_TOP
# Limit new roof to central band away from XVF connector centred at X~+18.
# Top-left lobe need not be extended; conserve side PR geometry.
TOP_EXTENSION_X=(-14.,10.)
TOP_EXTENSION_Y=(-38.,35.)

def base_chamber():
    c,air=a1.chamber()
    return c,air

def make(xyz):
    c,air=base_chamber()
    cx,cy,cz=xyz
    pcb=a1.B(cx,cy,cz,*PCB_DIMS)
    # Separate cable and fixing clearance not yet captured: 2mm each direction.
    pocket_dims=tuple(d+2*CLEARANCE for d in PCB_DIMS)
    pocket=a1.B(cx,cy,cz,*pocket_dims)
    buffered_dims=tuple(d+2*WALL for d in pocket_dims)
    guard=a1.B(cx,cy,cz,*buffered_dims)
    # Reinforce former acoustic air locally so the rear PCB pocket retains
    # a closed 3.5 mm minimum separation from air. Does not count as air.
    local_reinforcement=air.intersect(guard)
    top_profile=a1.F.intersection(box(
        TOP_EXTENSION_X[0],TOP_EXTENSION_Y[0],
        TOP_EXTENSION_X[1],TOP_EXTENSION_Y[1]))
    inner_profile=top_profile.buffer(-WALL)
    ext=a1.solid(top_profile,BASE_ROOF-.25,ROOF_Z-BASE_ROOF+.25)
    upper_air=a1.solid(inner_profile,BASE_ROOF-4.,
                       ROOF_Z-WALL-(BASE_ROOF-4.))
    # Keep sealed thickness around the rear pocket throughout the extension.
    upper_air=upper_air.cut(guard)
    newch=c.union(ext).union(local_reinforcement).cut(upper_air).cut(pocket)
    gross_air=air.union(upper_air).cut(guard)
    return newch,gross_air,pcb,pocket,guard

def run():
    a3.a2.original_shell=a3.design_shell
    shell=a3.a2.smooth_shell()
    hp,prs,_,screen,xvf,_=a1.envelopes()
    screen_support=a1.screen_retainer()
    connector=a1.B(18.,v6.TOP_CENTER_Y,
                    (v6.BODY_TOP+4.8 + (v6.BODY_TOP+4.8-20.))/2.,
                    8.,33.,20.)
    report=[]
    for i,coords in enumerate(PCB_POSITIONS):
        ch,air,pcb,pocket,guard=make(coords)
        solids={
            'ESP/HP':pcb.intersect(hp),
            'ESP/PR_L':pcb.intersect(prs[0]),
            'ESP/PR_R':pcb.intersect(prs[1]),
            'ESP/shell':pcb.intersect(shell),
            'ESP/screen':pcb.intersect(screen),
            'ESP/XVF_connector_nominal':pcb.intersect(connector),
            'ESP/chamber':pcb.intersect(ch),
            'chamber/shell':ch.intersect(shell),
            'chamber/HP':ch.intersect(hp),
            'chamber/PR_L':ch.intersect(prs[0]),
            'chamber/PR_R':ch.intersect(prs[1]),
            'chamber/screen':ch.intersect(screen),
            'chamber/screen_support':ch.intersect(screen_support),
            'chamber/XVF_board':ch.intersect(xvf),
            'chamber/XVF_connector_nominal':ch.intersect(connector)
        }
        intersections={name:round(obj.val().Volume(),3) for name,obj in solids.items()}
        occupied=hp.union(prs[0]).union(prs[1])
        gross_ml=air.val().Volume()/1000
        net_ml=gross_ml-air.val().intersect(occupied.val()).Volume()/1000
        # Audit leakage: candidate pocket must not intersect theoretical air.
        pocket_air_overlap=pocket.intersect(air).val().Volume()
        row={'position_xyz_mm':list(coords),'pcb_xyz_mm':list(PCB_DIMS),
             'pocket_dims_mm':list(pocket.val().BoundingBox().toTuple() if False else
                                   [d+2*CLEARANCE for d in PCB_DIMS]),
             'gross_air_ml':round(gross_ml,2),'net_air_ml':round(net_ml,2),
             'net_minus_A2_ml':round(net_ml-376.14,2),
             'pocket_air_overlap_mm3':round(pocket_air_overlap,3),
             'overlaps_mm3':intersections}
        report.append(row)
        name='A10_'+str(i+1)
        for part,obj in [('caisson',ch),('esp32',pcb),('poche',pocket)]:
            cq.exporters.export(obj,str(OUT/(name+'_'+part+'.stl')))
        cq.exporters.export(cq.Compound.makeCompound(
           [shell.val(),ch.val(),pcb.val(),connector.val(),hp.val(),
            prs[0].val(),prs[1].val()]),str(OUT/(name+'_assemblage.stl')))
        print('A10_CANDIDATE',json.dumps(row,ensure_ascii=False))
    result={'status':'DIAGNOSTIC_ONLY_NO_PRINT',
            'exterior_unchanged':True,
            'roof_extension_z_mm':[BASE_ROOF,ROOF_Z],
            'roof_extension_xy_mm':[list(TOP_EXTENSION_X),list(TOP_EXTENSION_Y)],
            'sealing_wall_nominal_mm':WALL,'pcb_clearance_mm':CLEARANCE,
            'reference_net_ml':376.14,'candidates':report,
            'unknowns':['PCB plug wires and access','XVF ribbon real route and sign',
                        'manufacturing and sealing test','insert fasteners',
                        'acoustic port and HP/PR swept volume','assembly sweep']}
    (OUT/'AUDIT_A10.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    return result
if __name__=='__main__':run()
