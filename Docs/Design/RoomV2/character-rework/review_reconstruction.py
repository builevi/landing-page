"""Native Blender review of actual local reconstructed geometry, no runtime export."""
import bpy,math,json
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent;S=bpy.context.scene
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.wm.ply_import(filepath=str(P/'reconstruction-candidate.ply'));o=bpy.context.object;o.name='Approved reference · reconstructed candidate'
lo=Vector(tuple(min(v.co[i] for v in o.data.vertices) for i in range(3)));hi=Vector(tuple(max(v.co[i] for v in o.data.vertices) for i in range(3)));scale=1.73/(hi.z-lo.z)
for v in o.data.vertices:v.co=Vector(((v.co.x-(hi.x+lo.x)/2)*scale,(v.co.y-(hi.y+lo.y)/2)*scale,(v.co.z-lo.z)*scale))
o.rotation_euler[2]=-math.pi/2
for f in o.data.polygons:f.use_smooth=True
m=bpy.data.materials.new('Local reconstruction · vertex appearance');m.use_nodes=True;v=m.node_tree.nodes.new('ShaderNodeVertexColor');v.layer_name=o.data.color_attributes[0].name;m.node_tree.links.new(v.outputs['Color'],m.node_tree.nodes.get('Principled BSDF').inputs['Base Color']);m.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.85;o.data.materials.clear();o.data.materials.append(m)
bpy.ops.object.camera_add();cam=bpy.context.object;S.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=2.05
S.render.engine='BLENDER_WORKBENCH';S.render.resolution_x=720;S.render.resolution_y=1000;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG'
d=S.display.shading;d.color_type='VERTEX';d.light='STUDIO';d.show_shadows=True;d.show_cavity=False;d.show_specular_highlight=False;d.background_type='WORLD';S.world.color=(.36,.38,.4);S.view_settings.view_transform='Standard'
def render(n,pos,target,size):
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=size;S.render.filepath=str(P/n);bpy.ops.render.render(write_still=True)
render('candidate-front.png',(0,-4,.95),(0,0,.88),2.05)
render('candidate-quarter.png',(2,-4,1.0),(0,0,.88),2.05)
render('candidate-back.png',(0,4,.95),(0,0,.88),2.05)
S.render.resolution_x=800;S.render.resolution_y=800
render('candidate-face.png',(0,-4,1.55),(0,0,1.55),.43)
bpy.ops.wm.save_as_mainfile(filepath=str(P/'character-candidate.blend'))
print('NATIVE_CHARACTER_CANDIDATE_REVIEW_READY',len(o.data.vertices),len(o.data.polygons),'no runtime export')
