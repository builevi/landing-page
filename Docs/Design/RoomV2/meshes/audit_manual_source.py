"""Non-mutating geometric checks and plans of the authored meshes, not proxy evidence."""
import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent.parent;S=bpy.context.scene;deps=bpy.context.evaluated_depsgraph_get()
def points(objects):
 out=[]
 for o in objects:
  if o.type not in {'MESH','CURVE','FONT'}:continue
  e=o.evaluated_get(deps);m=e.to_mesh();out.extend(o.matrix_world@v.co for v in m.vertices);e.to_mesh_clear()
 return out
def bounds(objects):
 p=points(objects);return [min(v[i] for v in p) for i in range(3)],[max(v[i] for v in p) for i in range(3)]
def findcol(prefix):return next(c for c in bpy.data.collections if c.name.startswith(prefix))
report={'schema':'truong-alo.manual-geometry-audit.v1','readOnlySource':True,'checks':{},'floorContacts':{},'limitations':[]}
for prefix in ['Teacher · seated','Vanity ·','Chair ·','Bed ·']:
 c=findcol(prefix);lo,hi=bounds(c.objects);gap=lo[2]-.011
 report['floorContacts'][c.name]={'bounds':[lo,hi],'minZRelativeToFloorboardMeters':round(gap,6),'withinFiveMillimeterInset':-.005<=gap<=.00001}
report['checks']['majorAssetFloorContacts']=all(a['withinFiveMillimeterInset'] for a in report['floorContacts'].values())
shell={}
for o in findcol('Architecture').objects:
 if not o.name.startswith('Shell '):continue
 e=o.evaluated_get(deps);m=e.to_mesh();bm=bmesh.new();bm.from_mesh(m);bad=sum(not x.is_manifold for x in bm.edges);bm.free();e.to_mesh_clear();shell[o.name]={'nonManifoldEdges':bad}
report['shellMeshes']=shell;report['checks']['shellPartsManifold']=all(a['nonManifoldEdges']==0 for a in shell.values())
ops=json.loads((P/'openings.json').read_text())['openings'];cuts={}
for op in ops:
 wall=bpy.data.objects.get('Shell '+op['wall']);direction=Vector((1,0,0) if op['wall']=='left' else (0,1,0));center=Vector(op['center']);origin=center-direction*.4;inv=wall.matrix_world.inverted()
 hit,*_=wall.ray_cast(inv@origin,inv.to_3x3()@direction,distance=.8);cuts[op['id']]={'centerRayPassesThroughSubstrate':not hit,'kind':op['kind'],'nominalWidthMeters':op['widthMeters'],'nominalHeightMeters':op['heightMeters']}
report['openingRays']=cuts;report['checks']['scheduledAperturesOpen']=all(v['centerRayPassesThroughSubstrate'] for v in cuts.values())
cam=bpy.data.objects['Production camera · approved 16x9'];head=bpy.data.objects.get('Sculpted likeness head.001')
if head is None:head=next(o for o in findcol('Teacher · seated').objects if o.name.startswith('Sculpted likeness head'))
mirror=next(o for o in findcol('Vanity ·').objects if o.name.startswith('Oval satin mirror'))
def screenrect(o):
 p=[world_to_camera_view(S,cam,v) for v in points([o])];return [min(v.x for v in p),min(v.y for v in p),max(v.x for v in p),max(v.y for v in p)]
h=screenrect(head);m=screenrect(mirror);gap=max(h[0]-m[2],m[0]-h[2])*1600
report['screenSpace']={'heroHead':h,'mirror':m,'horizontalGapPixels':round(gap,2)};report['checks']['mirrorDoesNotCoverFace']=gap>10
def tree(collection):
 v=[];f=[]
 for o in collection.objects:
  if o.type not in {'MESH','CURVE','FONT'}:continue
  e=o.evaluated_get(deps);m=e.to_mesh();m.calc_loop_triangles();off=len(v);v.extend(o.matrix_world@x.co for x in m.vertices);f.extend(tuple(off+i for i in t.vertices) for t in m.loop_triangles);e.to_mesh_clear()
 return BVHTree.FromPolygons(v,f,all_triangles=True,epsilon=.000001)
report['independentPropBVH']={}
for a,b in [('Vanity ·','Bed ·'),('Chair ·','Bed ·'),('Teacher · seated','Bed ·')]:report['independentPropBVH'][a+' / '+b]={'triangleIntersections':len(tree(findcol(a)).overlap(tree(findcol(b))))}
report['checks']['independentMajorPropsDoNotIntersect']=all(a['triangleIntersections']==0 for a in report['independentPropBVH'].values())
lo,hi=bounds(findcol('Ceiling fixture').objects);report['ceilingMount']={'topWorldZ':hi[2],'undersideWorldZ':3,'gapMeters':3-hi[2]};report['checks']['ceilingAssemblyTouchesSupport']=abs(hi[2]-3)<.005
props=json.loads((P/'props.json').read_text());policy=json.loads((P/'cost-policy.json').read_text())
report['costEvidence']={'declaredBudgetVND':policy['budget'],'recordedGenerationAttempts':sum(len(a.get('attempts',[])) for a in props['assets']),'authoringMethod':'Local Blender Python; no external service in builder'}
report['limitations']=['BVH covers independent major props; intentional body/clothing, hand/table, chair/body and joinery contacts are not treated as collisions.','No runtime, lightmap or browser performance claim; these are native Blender assets.','Facial likeness is an initial authored stylization requiring owner review.','Main camera framing refined to 33.5 degrees vertical during Form; viewport and approved object layout preserved.']
(P/'meshes/geometry-audit.json').write_text(json.dumps(report,indent=2)+'\n')
# Render actual evaluated meshes as monochrome engineering projections. Do not save over source.
for o in bpy.data.objects:
 if o.type=='LIGHT':o.hide_render=True
for o in findcol('Teacher · standing').objects:o.hide_render=True
S.render.engine='BLENDER_WORKBENCH';S.render.resolution_x=1440;S.render.resolution_y=1100;S.render.resolution_percentage=100
d=S.display.shading;d.light='FLAT';d.color_type='SINGLE';d.single_color=(.85,.85,.85);d.show_shadows=False;d.show_cavity=True;d.cavity_type='BOTH';d.show_object_outline=True;d.object_outline_color=(0,0,0);d.background_type='WORLD';S.world.color=(1,1,1);S.view_settings.view_transform='Standard'
data=bpy.data.cameras.new('Actual mesh plan');c=bpy.data.objects.new('Actual mesh plan',data);S.collection.objects.link(c);S.camera=c;data.type='ORTHO';data.ortho_scale=9.4;c.location=(-.35,0,14);c.rotation_euler=(Vector((-.35,0,0))-c.location).to_track_quat('-Z','Y').to_euler()
for o in bpy.data.objects:
 if o.name in ['Shell floor','Shell ceiling']:o.hide_render=True
 if o.name=='Shell front':o.hide_render=False
S.render.filepath=str(P/'plans/actual-mesh-lower-room.png');bpy.ops.render.render(write_still=True)
allowed=['Architecture','Ceiling fixture']
for ccol in list(S.collection.children):
 if not any(ccol.name.startswith(x) for x in allowed):
  for o in ccol.objects:o.hide_render=True
S.render.filepath=str(P/'plans/actual-mesh-reflected-ceiling.png');bpy.ops.render.render(write_still=True)
print('GEOMETRY_AUDIT',json.dumps(report['checks']),flush=True)
