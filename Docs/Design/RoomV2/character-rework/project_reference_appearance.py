"""Repair local candidate's facial depth and project the approved photo onto visible 3D surfaces.
Standard mesh texturing; the original image is unchanged. Unseen surfaces retain reconstructed colors.
This remains an unapproved Blender authoring candidate, not a runtime export or exact face scan.
"""
import bpy,bmesh,numpy as np,math,json
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent;S=bpy.context.scene
o=next(o for o in bpy.data.objects if o.type=='MESH');bpy.context.view_layer.objects.active=o;o.select_set(True)
bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
points=np.array([tuple(v.co) for v in o.data.vertices]);head=points[points[:,2]>1.48]
cx=float(np.median(head[:,0]));cy=float(np.median(head[:,1]));cz=1.60
for v in o.data.vertices:
 x,y,z=v.co
 if 1.49<z<1.69 and y<cy:
  d=1-((x-cx)/.125)**2-((z-cz)/.155)**2
  if d>0:
   face=cy-.105*math.sqrt(d)-.018*math.exp(-((x-cx)/.025)**2-((z-1.60)/.027)**2)
   if y<face:v.co.y=face
o.data.update()
group=o.vertex_groups.new(name='Facial surface cleanup')
for vert in o.data.vertices:
 if 1.49<vert.co.z<1.71:
  weight=min(1,(vert.co.z-1.49)/.035,(1.71-vert.co.z)/.035)
  if weight>0:group.add([vert.index],weight,'REPLACE')
smooth=o.modifiers.new('Repair facial transition planes','SMOOTH');smooth.vertex_group=group.name;smooth.factor=.35;smooth.iterations=3;bpy.ops.object.modifier_apply(modifier=smooth.name)
# Replace the failed eye/glasses reconstruction with clean facial topology. The approved
# appearance is retained by reference UV texturing; this is not a claim of a full face scan.
bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z>1.49],context='VERTS');bm.to_mesh(o.data);bm.free()
bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32)
h=bpy.context.object;h.name='Clean reconstructed-face replacement'
for vert in h.data.vertices:
 x,y,z=vert.co;X=cx+.125*x;Z=1.595+.135*z;front=max(0,-y)**5
 Y=cy+.095*y-front*(.025*math.exp(-((X-cx)/.022)**2-((Z-1.59)/.031)**2)+.006*math.exp(-((abs(X-cx)-.075)/.04)**2-((Z-1.56)/.04)**2))
 vert.co=(X,Y,Z)
cattr=h.data.color_attributes.new(name=o.data.color_attributes[0].name,type=o.data.color_attributes[0].data_type,domain='POINT')
for vert in h.data.vertices:cattr.data[vert.index].color_srgb=(.075,.055,.04,1) if vert.co.z>1.65 else (.75,.58,.47,1)
h.data.materials.append(o.data.materials[0]);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);h.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.join()
for poly in o.data.polygons:poly.use_smooth=True
o.data.update()
# Remove the reconstruction's duplicate/glitched eyewear colors on unseen temple surfaces.
colors=o.data.color_attributes[0]
for vert in o.data.vertices:
 if 1.49<vert.co.z<1.645 and vert.normal.y>-.4:
  indices=[vert.index] if colors.domain=='POINT' else [l.index for l in o.data.loops if l.vertex_index==vert.index]
  for index in indices:colors.data[index].color_srgb=(.75,.58,.47,1)
img=bpy.data.images.load(str(P/'conditioning.png'));img.colorspace_settings.name='sRGB';img.pack()
a=np.array(img.pixels[:],dtype=np.float32).reshape(img.size[1],img.size[0],4);mask=np.max(np.abs(a[:,:,:3]-.5),axis=2)>.04;yy,xx=np.where(mask)
u0,u1=xx.min()/img.size[0],xx.max()/img.size[0];v0,v1=yy.min()/img.size[1],yy.max()/img.size[1]
pts=np.array([tuple(v.co) for v in o.data.vertices]);lo=pts.min(axis=0);hi=pts.max(axis=0)
uv=o.data.uv_layers.new(name='Approved reference projection')
uv.active_render=True;o.data.uv_layers.active=uv
for poly in o.data.polygons:
 for li in poly.loop_indices:
  p=o.data.vertices[o.data.loops[li].vertex_index].co
  uv.data[li].uv=(u0+(p.x-lo[0])/(hi[0]-lo[0])*(u1-u0),v0+(p.z-lo[2])/(hi[2]-lo[2])*(v1-v0))
attr=o.data.attributes.new('ReferenceFrontWeight','FLOAT','POINT')
for v in o.data.vertices:attr.data[v.index].value=max(0,min(1,(-v.normal.y-.5)/.4))
m=bpy.data.materials.new('Approved image · front projection with reconstructed back');m.use_nodes=True;nt=m.node_tree;n=nt.nodes
tex=n.new('ShaderNodeTexImage');tex.image=img;tex.extension='CLIP'
col=n.new('ShaderNodeVertexColor');col.layer_name=o.data.color_attributes[0].name
w=n.new('ShaderNodeAttribute');w.attribute_name=attr.name
# Exclude the conditioning gray background from the projected appearance.
distance=n.new('ShaderNodeVectorMath');distance.operation='DISTANCE';distance.inputs[1].default_value=(.21586,.21586,.21586);nt.links.new(tex.outputs['Color'],distance.inputs[0])
valid=n.new('ShaderNodeMapRange');valid.inputs['From Min'].default_value=.012;valid.inputs['From Max'].default_value=.05;valid.clamp=True;nt.links.new(distance.outputs['Value'],valid.inputs['Value'])
factor=n.new('ShaderNodeMath');factor.operation='MULTIPLY';nt.links.new(w.outputs['Fac'],factor.inputs[0]);nt.links.new(valid.outputs['Result'],factor.inputs[1])
mix=n.new('ShaderNodeMixRGB');nt.links.new(factor.outputs[0],mix.inputs[0]);nt.links.new(col.outputs['Color'],mix.inputs[1]);nt.links.new(tex.outputs['Color'],mix.inputs[2]);nt.links.new(mix.outputs[0],n.get('Principled BSDF').inputs['Base Color']);n.get('Principled BSDF').inputs['Roughness'].default_value=.9
o.data.materials.clear();o.data.materials.append(m)
for name,p,power,size in [('Neutral key',(-2,-3,3),160,3),('Neutral fill',(2,-1,2),60,2)]:
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.size=size;g=bpy.data.objects.new(name,d);S.collection.objects.link(g);g.location=p;g.rotation_euler=(Vector((0,0,.9))-g.location).to_track_quat('-Z','Y').to_euler()
S.world.use_nodes=True;S.world.node_tree.nodes.get('Background').inputs[0].default_value=(.3,.3,.3,1);S.world.node_tree.nodes.get('Background').inputs[1].default_value=.4
S.render.engine='CYCLES';S.cycles.samples=32;S.cycles.use_denoising=False;S.render.resolution_x=600;S.render.resolution_y=800;S.view_settings.view_transform='AgX';S.camera.data.type='ORTHO';S.camera.data.ortho_scale=2.05
def render(name,p,t,scale):
 S.camera.location=p;S.camera.rotation_euler=(Vector(t)-S.camera.location).to_track_quat('-Z','Y').to_euler();S.camera.data.ortho_scale=scale;S.render.filepath=str(P/name);bpy.ops.render.render(write_still=True)
render('reference-textured-front.png',(0,-4,.95),(0,0,.88),2.05)
S.render.resolution_x=700;S.render.resolution_y=700
render('reference-textured-face.png',(0,-4,1.55),(0,0,1.55),.43)
render('reference-textured-quarter.png',(1.45,-4,1.55),(0,0,1.55),.43)
bpy.ops.wm.save_as_mainfile(filepath=str(P/'reference-textured-candidate.blend'))
(P/'projection-notes.json').write_text(json.dumps({'method':'Front-view reference texture projection onto repaired full 3D mesh, reconstructed vertex colors on unseen surfaces','originalImageUnchanged':True,'paidCalls':0,'approved':False,'runtimeExported':False,'limitations':['Projection alone does not establish unseen facial anatomy or profile likeness.','Face silhouette and seams still require manual sculpting before final acceptance.','Appearance at the source view is preserved using image texture; glasses are not yet separate rigged geometry.']},indent=2)+'\n')
