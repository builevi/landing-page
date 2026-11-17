"""Monochrome Function-study geometry only; not an approved final room."""
import bpy, math, json
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent.parent
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
S=bpy.context.scene;S.unit_settings.system='METRIC'
groups={}
def tag(o,g):groups.setdefault(g,[]).append(o);o.color=(.92,.92,.92,1);return o
def box(n,p,d,g='lower',bevel=.03):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.name=n;o.dimensions=d;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if bevel:
  m=o.modifiers.new('Designed edge radius','BEVEL');m.width=bevel;m.segments=4
  o.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL')
 return tag(o,g)
def ball(n,p,d,g='lower'):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=p);o=bpy.context.object;o.name=n;o.scale=Vector(d)/2;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 for f in o.data.polygons:f.use_smooth=True
 return tag(o,g)
def cyl(n,p,r,h,g='lower'):
 bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=r,depth=h,location=p);o=bpy.context.object;o.name=n;return tag(o,g)
def rod(n,a,b,r=.015,g='lower'):
 o=cyl(n,(Vector(a)+Vector(b))/2,r,(Vector(b)-Vector(a)).length,g);o.rotation_euler=(Vector(b)-Vector(a)).to_track_quat('Z','Y').to_euler();return o
def aperture(wall,name,p,d):
 cutter=box(name+' cutter',p,d,'cutters',0);mod=wall.modifiers.new(name+' Exact Boolean','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter
 bpy.context.view_layer.objects.active=wall;bpy.ops.object.modifier_apply(modifier=mod.name);cutter.hide_render=True;cutter.hide_set(True)
floor=box('Structural floor',(0,0,-.08),(6.98,4.98,.16),'floor',0)
back=box('Back substrate with window',(0,2.4,1.5),(6.98,.18,3),'walls',0)
left=box('Left substrate with door',(-3.4,0,1.5),(.18,4.8,3),'walls',0)
box('Right substrate',(3.4,0,1.5),(.18,4.8,3),'walls',0)
box('Front substrate — cinematic cutaway only',(0,-2.4,1.5),(6.98,.18,3),'front',0)
box('Ceiling substrate',(0,0,3.08),(6.98,4.98,.16),'ceiling',0)
aperture(back,'night-window',(-2.15,2.4,1.8),(1.4,.6,1.35))
aperture(left,'bedroom-door',(-3.4,-1.2,1.05),(.6,.9,2.1))
box('Window sill',(-2.15,2.23,1.11),(1.55,.37,.07),'lower')
box('Doorway exterior apron',(-4.03,-1.2,-.07),(1.1,1.1,.14),'lower',0)
box('Hall backing',(-4.7,-1.2,1.2),(.18,1.3,2.4),'walls',0)
# Actual proposed furniture silhouettes, with individual supports and rounded geometry.
box('Vanity rounded tabletop',(-.65,-.7,.78),(1.65,.6,.075),bevel=.06)
for x in [-1.35,.05]:
 for y in [-.92,-.48]:rod('Vanity tapered leg',(x,y,0),(x+.015,y,.73),.035)
for x in [-1.15,-.15]:box('Separate drawer',(x,-.7,.65),(.51,.49,.18))
mirror=ball('Offset oval mirror — left side',(-1.18,-.48,1.21),(.48,.035,.68))
for x in [-1.40,-.96]:rod('Mirror anchored support',(x,-.48,.81),(x,-.48,1.27),.015)
box('Chair seat',(-.35,.03,.46),(.55,.55,.12),bevel=.08)
box('Curved backrest',(-.35,.29,.69),(.55,.09,.38),bevel=.045)
for x in [-.55,-.15]:
 for y in [-.17,.23]:rod('Chair legs',(x,y,0),(x,y,.42),.027)
# Hero reserve study is a seated spatial envelope; it does not prove facial mesh quality.
ball('Teacher reserved torso',(-.35,-.04,.94),(.64,.42,.67),'hero')
ball('Teacher reserved head',(-.35,-.06,1.39),(.28,.27,.33),'hero')
for x in [-.52,-.18]:
 rod('Thigh reserve',(x,-.05,.53),(x,-.38,.50),.09,'hero');rod('Shin reserve',(x,-.38,.5),(x,-.4,.12),.07,'hero')
box('Bed frame',(1.95,1.15,.24),(1.6,2.05,.20),bevel=.055)
box('Mattress',(1.95,1.15,.43),(1.52,1.98,.23),bevel=.10)
box('Upholstered headboard',(1.95,2.13,.69),(1.65,.12,1.05),bevel=.06)
for x in [1.30,2.60]:
 for y in [.32,1.98]:cyl('Bed feet',(x,y,.1),.045,.2)
for x in [1.56,2.34]:
 o=box('Pillow separate from duvet',(x,1.80,.60),(.67,.43,.16),bevel=.075);o.rotation_euler[0]=.12
box('Folded duvet',(1.95,.83,.60),(1.53,1.28,.17),bevel=.075)
box('Nightstand',(2.98,1.85,.29),(.45,.45,.58))
cyl('Lamp base',(2.98,1.85,.60),.15,.025);rod('Lamp support',(2.98,1.85,.62),(2.98,1.85,.98),.018)
bpy.ops.mesh.primitive_cone_add(vertices=48,radius1=.21,radius2=.13,depth=.23,location=(2.98,1.85,1.04));tag(bpy.context.object,'lower')
cyl('Planter on floor',(-2.8,1.4,.2),.22,.40)
for i in range(5):
 a=i*2.4;end=(-2.8+.26*math.cos(a),1.4+.26*math.sin(a),.95+(i%2)*.15)
 rod('Botanical stem',(-2.8,1.4,.4),end,.012);leaf=ball('Leaf silhouette',end,(.18,.36,.045));leaf.rotation_euler=(.5,0,a)
ball('Oval rug',(-.6,-.3,.012),(2.5,1.9,.018),'lower')
box('Clock backing',(.45,2.28,2.15),(.7,.07,.27),'lower')
# Reflected ceiling layer: visible mounting canopy and flush fixture footprint.
cyl('Ceiling canopy',(0,.45,2.975),.10,.045,'fixtures')
cyl('Flush ceiling shade',(0,.45,2.91),.32,.08,'fixtures')
rod('Service circulation',(-3.4,-1.2,.02),(-2.3,-1.2,.02),.007,'route');rod('Service circulation',(-2.3,-1.2,.02),(-2.3,.30,.02),.007,'route');rod('Service circulation',(-2.3,.30,.02),(-.8,.30,.02),.007,'route')
bpy.ops.object.camera_add();cam=bpy.context.object;S.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=9.4
S.render.engine='BLENDER_WORKBENCH';S.render.resolution_x=1440;S.render.resolution_y=1100;S.render.resolution_percentage=100
d=S.display.shading;d.light='FLAT';d.color_type='SINGLE';d.single_color=(1,1,1);d.show_shadows=False;d.show_cavity=True;d.cavity_type='BOTH';d.curvature_ridge_factor=2;d.curvature_valley_factor=2;d.show_object_outline=True;d.object_outline_color=(0,0,0);d.background_type='WORLD';S.world.color=(1,1,1)
S.view_settings.view_transform='Standard';S.render.image_settings.file_format='PNG';S.render.film_transparent=False
def render(name,pos,target,visible,scale):
 for g,obs in groups.items():
  for o in obs:o.hide_render=g not in visible
 cam.data.ortho_scale=scale;cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();S.render.filepath=str(P/'plans'/name);bpy.ops.render.render(write_still=True)
render('lower-room.png',(-.35,0,14),(-.35,0,0),['walls','front','lower','hero','route'],9.4)
render('reflected-ceiling.png',(-.35,0,14),(-.35,0,0),['walls','front','fixtures'],9.4)
render('back-elevation.png',(0,-10,1.5),(0,2.4,1.5),['walls','lower'],8.6)
for g,obs in groups.items():
 for o in obs:o.hide_render=g in ['cutters','front','ceiling']
bpy.ops.wm.save_as_mainfile(filepath=str(P/'plans/function-layout-study.blend'))
print('FUNCTION_STUDY_RENDERED: real preliminary meshes only; no final mesh approval or export')
