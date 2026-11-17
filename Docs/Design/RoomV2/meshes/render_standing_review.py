"""Actual full-body sculpt review. Does not save edits to the authored room."""
import bpy
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent.parent;S=bpy.context.scene
stand=next(c for c in bpy.data.collections if c.name.startswith('Teacher · standing'))
for c in S.collection.children:
 for o in c.objects:o.hide_render=c!=stand
root=next(o for o in stand.objects if o.type=='EMPTY');root.location=(0,0,0)
for o in bpy.data.objects:
 if o.type=='LIGHT':o.hide_render=True
mat=bpy.data.materials.new('Studio ground');mat.diffuse_color=(.45,.46,.44,1);mat.use_nodes=True;mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.45,.46,.44,1)
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.0002));ground=bpy.context.object;ground.data.materials.append(mat)
for name,pos,power,size in [('Studio key',(-2,-3,3),400,3),('Studio fill',(2,-1,2),180,2),('Studio rim',(0,2,2.5),220,2)]:
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.size=size;o=bpy.data.objects.new(name,d);S.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector((0,0,.9))-o.location).to_track_quat('-Z','Y').to_euler()
d=bpy.data.cameras.new('Full body review');cam=bpy.data.objects.new('Full body review',d);S.collection.objects.link(cam);cam.location=(1.5,-3.6,1.5);cam.rotation_euler=(Vector((0,0,.91))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=2.10;S.camera=cam
S.world.node_tree.nodes.get('Background').inputs[0].default_value=(.45,.47,.49,1);S.world.node_tree.nodes.get('Background').inputs[1].default_value=.35
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=64;S.cycles.use_denoising=False;S.render.resolution_x=720;S.render.resolution_y=1000;S.render.resolution_percentage=100;S.render.filepath=str(P/'renders/standing-character.png');bpy.ops.render.render(write_still=True)
print('ACTUAL_STANDING_SCULPT_CAPTURED')
