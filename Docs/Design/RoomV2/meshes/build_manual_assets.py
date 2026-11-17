"""Zero-cost manual Blender source. References guide authored topology, never textured billboards.
Run with Blender 4.3+: blender -b -t 4 --python build_manual_assets.py
No networking, API calls, paid services or runtime exports.
"""
import bpy, bmesh, math, json, hashlib
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi,exp
P=Path(__file__).resolve().parent.parent
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for c in list(bpy.data.collections):
 if c.name!='Collection' and c.users==0:bpy.data.collections.remove(c)
S=bpy.context.scene;S.unit_settings.system='METRIC'
COL=None;ROOT=None
def mat(n,c,rough=.5,metal=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;return m
ivory=mat('Robe · warm ivory',(.78,.70,.55),.9);trim=mat('Robe · raised terry seams',(.90,.84,.70),.85)
skin=mat('Skin · warm medium',(.57,.32,.20),.62);lip=mat('Lips · natural muted rose',(.34,.13,.10),.6)
hair=mat('Hair · near-black brown',(.022,.017,.014),.48);hairhi=mat('Hair · combed highlights',(.044,.032,.023),.5)
black=mat('Glasses · black acetate',(.012,.015,.017),.26);eye=mat('Eyes · warm ivory',(.82,.80,.72),.26);iris=mat('Eyes · dark brown',(.036,.023,.015),.2)
oak=mat('Oak · honey grain',(.44,.24,.105),.48);brass=mat('Brass · satin',(.60,.39,.14),.3,.72)
sage=mat('Fabric · sage',(.23,.32,.20),.9);linen=mat('Linen · cream',(.79,.74,.61),.95);terracotta=mat('Headboard · clay linen',(.42,.23,.16),.85)
mirror=mat('Mirror · satin silver',(.58,.69,.67),.17,.83);wallmat=mat('Wall · sage plaster',(.27,.38,.29),.94)
night=mat('Exterior · deep indigo',(.008,.018,.047),.9);leafmat=mat('Leaves · forest',(.065,.17,.09),.6)
def grain(m,scale,strength):
 nt=m.node_tree;n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=2
 b=nt.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=strength;b.inputs['Distance'].default_value=.008;nt.links.new(n.outputs['Fac'],b.inputs['Height']);nt.links.new(b.outputs['Normal'],nt.nodes.get('Principled BSDF').inputs['Normal'])
for m in [ivory,trim,linen,sage,terracotta]:grain(m,150,.18)
grain(oak,7,.12);grain(wallmat,38,.08)
def begin(n,p=(0,0,0),rot=0):
 global COL,ROOT
 COL=bpy.data.collections.new(n);S.collection.children.link(COL);ROOT=bpy.data.objects.new(n+' anchor',None);COL.objects.link(ROOT);ROOT.location=p;ROOT.rotation_euler[2]=rot;return COL
def link(o,n,m):
 o.name=n
 for c in list(o.users_collection):c.objects.unlink(o)
 COL.objects.link(o);o.parent=ROOT
 if m:o.data.materials.append(m)
 return o
def smooth(o):
 if o.type=='MESH':
  for f in o.data.polygons:f.use_smooth=True
 return o
def mesh(n,v,f,m):
 data=bpy.data.meshes.new(n+' topology');data.from_pydata(v,[],f);data.update();o=bpy.data.objects.new(n,data);COL.objects.link(o);o.parent=ROOT
 bm=bmesh.new();bm.from_mesh(data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000001);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(data);bm.free()
 if m:data.materials.append(m)
 return smooth(o)
def box(n,p,d,m,r=.015):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=link(bpy.context.object,n,m);o.dimensions=d;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if r:
  b=o.modifiers.new('Manufactured edge bevel','BEVEL');b.width=r;b.segments=3;o.modifiers.new('Weighted face normals','WEIGHTED_NORMAL')
 return o
def ell(n,p,d,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=p);o=link(bpy.context.object,n,m);o.scale=Vector(d)/2;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);return smooth(o)
def curve(n,points,r,m):
 data=bpy.data.curves.new(n+' paths','CURVE');data.dimensions='3D';data.resolution_u=3 if len(points)<12 else 1;data.bevel_depth=r;data.bevel_resolution=1;data.use_fill_caps=True
 sp=data.splines.new('BEZIER');sp.bezier_points.add(len(points)-1)
 for b,p in zip(sp.bezier_points,points):b.co=p;b.handle_left_type='AUTO';b.handle_right_type='AUTO'
 o=bpy.data.objects.new(n,data);COL.objects.link(o);o.parent=ROOT;data.materials.append(m);return o
def lathe(n,rings,m,N=40,center=(0,0),folds=0):
 # rings = z, half width, half depth, depth center; closed smooth bespoke cross sections.
 v=[];f=[]
 for j,(z,rx,ry,yc) in enumerate(rings):
  for i in range(N):
   a=2*pi*i/N;wave=1+folds*sin(a*10+j*.37);v.append((center[0]+rx*cos(a)*wave,center[1]+yc+ry*sin(a)*wave,z))
 for j in range(len(rings)-1):
  for i in range(N):a=j*N+i;b=j*N+(i+1)%N;f.append((a,b,b+N,a+N))
 f.append(tuple(range(N-1,-1,-1)));f.append(tuple((len(rings)-1)*N+i for i in range(N)))
 return mesh(n,v,f,m)
def tube(n,pts,radii,m,N=16):
 vs=[];fs=[]
 for j,p in enumerate(pts):
  p=Vector(p);t=Vector(pts[min(j+1,len(pts)-1)])-Vector(pts[max(0,j-1)]);q=t.to_track_quat('Z','Y')
  for i in range(N):vs.append(tuple(p+q@Vector((radii[j]*cos(2*pi*i/N),radii[j]*sin(2*pi*i/N),0))))
 for j in range(len(pts)-1):
  for i in range(N):a=j*N+i;b=j*N+(i+1)%N;fs.append((a,b,b+N,a+N))
 fs+=[tuple(range(N-1,-1,-1)),tuple((len(pts)-1)*N+i for i in range(N))];return mesh(n,vs,fs,m)
def rim(n,p,w,h,r,depth,m):
 pts=[]
 for cx,cz,start in [(w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)]:
  for j in range(6):a=math.radians(start+j*90/5);pts.append((p[0]+cx+r*cos(a),p[1],p[2]+cz+r*sin(a)))
 pts.append(pts[0]);return curve(n,pts,depth,m)
def ribbon(n,pts,width,m):
 vs=[];fs=[]
 for x,y,z in pts:vs.extend([(x-width/2,y,z),(x+width/2,y-.005,z)])
 for i in range(len(pts)-1):fs.append((i*2,i*2+1,i*2+3,i*2+2))
 o=mesh(n,vs,fs,m);b=o.modifiers.new('Fabric thickness','SOLIDIFY');b.thickness=.007;s=o.modifiers.new('Soft sewn fold','SUBSURF');s.levels=2;s.render_levels=2;return o

def character(name,origin,seated):
 col=begin(name,origin);neck=1.105 if seated else 1.46;hz=neck+.185
 zhip=.55 if seated else .85;zbelt=.735 if seated else 1.065;zchest=neck-.14
 lathe('Bathrobe tailored torso',[(zhip,.245,.18,.01),(zhip+.09,.263,.208,0),(zbelt-.06,.266,.226,-.022),(zbelt,.252,.224,-.018),(zbelt+.09,.26,.215,-.012),(zchest,.279,.188,0),(neck-.07,.237,.145,.005),(neck-.015,.145,.108,0)],ivory,48,folds=.012)
 if seated:
  lathe('Draped lap and knee fabric',[(.41,.25,.23,-.14),(.48,.28,.29,-.17),(.54,.29,.30,-.13),(.61,.25,.21,-.02)],ivory,48,folds=.025)
 else:
  lathe('Bathrobe knee length skirt',[(.48,.255,.18,0),(.53,.26,.18,0),(.70,.26,.18,0),(.86,.25,.19,0)],ivory,48,folds=.028)
 for sign in [-1,1]:
  x=sign*.145
  if seated:
   tube('Lower leg',[(x,-.28,.48),(x,-.31,.29),(x,-.34,.12)],[.065,.058,.045],skin)
  else:tube('Lower leg',[(x,0,.54),(x,0,.34),(x,-.008,.12)],[.072,.060,.045],skin)
  fy=-.39 if seated else -.065
  box('Slipper sole',(x,fy,.02),(.12,.25,.04),sage,.018);ell('Soft slipper upper',(x,fy-.035,.060),(.125,.19,.10),sage)
  shoulder=(sign*.20,.015,neck-.14);elbow=(sign*.36,.015,neck-.34)
  cuff=(sign*.39,-.09,neck-.40) if seated else (sign*.35,-.015,neck-.50)
  tube('Robe sleeve with fabric rings',[shoulder,(sign*.26,.015,neck-.19),elbow,cuff],[.060,.100,.095,.088],ivory,24)
  # Circumference rolls are true circular sewn cuffs.
  end=Vector(cuff);axis=(end-Vector(elbow)).normalized();q=axis.to_track_quat('Z','Y');pts=[tuple(end+q@Vector((.088*cos(2*pi*i/24),.088*sin(2*pi*i/24),0))) for i in range(25)];curve('Rolled cuff seam',pts,.012,trim)
  wrist=(sign*.28,-.46,.844) if seated else (sign*.36,-.03,.81)
  tube('Forearm',[cuff,tuple((Vector(cuff)+Vector(wrist))/2),wrist],[.067,.055,.038],skin,20)
  palm=(wrist[0],wrist[1]-.035,wrist[2]-.012);ell('Modeled palm',palm,(.084,.105,.036) if seated else (.085,.045,.115),skin)
  for i in range(4):
   fx=palm[0]+(i-1.5)*.017;L=[.061,.074,.070,.053][i]
   if seated:pts=[(fx,palm[1]-.035,palm[2]),(fx,palm[1]-.035-L*.55,palm[2]-.004),(fx,palm[1]-.035-L,palm[2]-.012)]
   else:pts=[(fx,palm[1],palm[2]-.035),(fx,palm[1]-.008,palm[2]-.035-L*.55),(fx,palm[1]-.013,palm[2]-.035-L)]
   tube('Finger '+str(i+1),pts,[.010,.009,.006],skin,10)
  tube('Thumb',[(palm[0]+sign*.034,palm[1],palm[2]),(palm[0]+sign*.055,palm[1]-.026,palm[2]-.018),(palm[0]+sign*.054,palm[1]-.040,palm[2]-.031)],[.014,.012,.008],skin,10)
 # Collar follows chest, opening onto a modeled neck rather than overlapping tubes.
 ell('Neck',(0,0,neck-.005),(.16,.145,.20),skin)
 for s in [-1,1]:
  ribbon('Shawl collar',[(s*.09,-.083,neck+.035),(s*.16,-.145,neck-.07),(s*.15,-.19,neck-.15),(s*.085,-.231,neck-.25),(s*.015,-.247,neck-.34)],.080,trim)
 lathe('Fabric waist belt',[(zbelt-.018,.259,.232,-.018),(zbelt+.018,.259,.232,-.018)],trim,48)
 ell('Belt knot',(.055,-.264,zbelt),(.075,.043,.045),trim)
 for x,z in [(.065,zbelt-.16),(.11,zbelt-.12)]:ribbon('Belt hanging end',[(.055,-.272,zbelt),(x,-.282,zbelt-.08),(x+.02,-.282,z)],.035,trim)
 # Hand-authored facial surface: broad forehead, full cheek planes and a modest chin.
 vs=[];fs=[];N=48;M=32
 for j in range(M+1):
  t=pi*j/M
  for i in range(N):
   a=2*pi*i/N;z=.167*cos(t);x=.134*sin(t)*cos(a)*(1+.12*exp(-((z+.065)/.07)**2));front=max(0,-sin(a))**6
   y=.115*sin(t)*sin(a)
   y-=front*(.030*exp(-(x/.022)**2-((z+.005)/.035)**2)+.012*exp(-(x/.035)**2-((z-.045)/.065)**2)+.010*exp(-((abs(x)-.077)/.035)**2-((z+.03)/.05)**2))
   y+=front*.006*exp(-((abs(x)-.054)/.025)**2-((z-.032)/.023)**2)
   vs.append((x,y,hz+z))
 for j in range(M):
  for i in range(N):a=j*N+i;b=j*N+(i+1)%N;fs.append((a,b,b+N,a+N))
 mesh('Sculpted likeness head',vs,fs,skin)
 for s in [-1,1]:
  ell('Outer ear',(s*.134,.005,hz-.008),(.044,.035,.071),skin);curve('Ear inner fold',[(s*.139,-.017,hz+.015),(s*.146,-.019,hz-.002),(s*.137,-.018,hz-.024)],.004,lip)
  ex=s*.054;ez=hz+.031
  ell('Eyeball',(ex,-.100,ez),(.035,.020,.014),eye);ell('Brown iris',(ex,-.112,ez),(.014,.005,.015),iris);ell('Eye catchlight',(ex-.003,-.116,ez+.004),(.003,.002,.003),eye)
  curve('Upper eyelid',[(ex-.017,-.103,ez),(ex,-.110,ez+.008),(ex+.017,-.102,ez+.001)],.0025,skin)
  curve('Natural eyebrow',[(ex-.024,-.104,hz+.065),(ex,-.112,hz+.072),(ex+.022,-.100,hz+.067)],.0045,hair)
  rim('Rectangular eyeglass frame',(s*.058,-.135,hz+.034),.103,.067,.013,.0042,black)
  curve('Glasses temple',[(s*.112,-.132,hz+.045),(s*.143,-.045,hz+.041),(s*.141,.016,hz+.023)],.0035,black)
 curve('Glasses bridge',[(-.008,-.136,hz+.041),(0,-.141,hz+.047),(.008,-.136,hz+.041)],.0037,black)
 ell('Nose tip',(0,-.139,hz-.010),(.034,.016,.022),skin)
 for s in [-1,1]:ell('Nostril',(s*.013,-.142,hz-.020),(.008,.005,.004),lip)
 # A thin shaped lip surface follows the actual face rather than a protruding tube.
 lipverts=[];lipfaces=[]
 for i in range(17):
  x=-.043+.086*i/16;z=-.076+.006*(x/.043)**2;y=-.115*math.sqrt(max(.1,1-(x/.134)**2-(z/.167)**2))-.002
  thick=.0032*sin(pi*i/16)
  lipverts.extend([(x,y,hz+z+thick*.55),(x,y-.001,hz+z-thick)])
 for i in range(16):lipfaces.append((2*i,2*i+1,2*i+3,2*i+2))
 mesh('Natural closed lips',lipverts,lipfaces,lip)
 # Hair cap is one tailored scalp surface with a short side-part hairline.
 v=[];f=[];N=48;M=16
 for j in range(M+1):
  for i in range(N):
   a=2*pi*i/N;front=max(0,-sin(a));theta=(1.93-1.08*front)*j/M
   v.append((.138*sin(theta)*cos(a),.119*sin(theta)*sin(a),hz+.008+.176*cos(theta)+.009*max(0,-cos(a))*sin(theta)))
 for j in range(M):
  for i in range(N):a=j*N+i;b=j*N+(i+1)%N;f.append((a,b,b+N,a+N))
 mesh('Short side-part haircut',v,f,hair)
 for i in range(20):
  a=-pi+.14+i*.143;pts=[]
  for j in range(7):t=.86-j*.082;phi=a+j*.042;pts.append((.140*sin(t)*cos(phi),.121*sin(t)*sin(phi),hz+.012+.178*cos(t)))
  curve('Combed hair ridge',pts,.0007,hairhi)
 curve('Short side part',[(.036,-.093,hz+.139),(.036,-.061,hz+.170),(.033,-.015,hz+.186),(.028,.034,hz+.181)],.0015,skin)
 # Pockets and centre overlap remain separate cloth surfaces.
 if not seated:
  for x in [-.15,.15]:ribbon('Robe pocket seam',[(x-.047,-.179,.83),(x-.047,-.185,.73),(x+.047,-.185,.73),(x+.047,-.179,.83)],.006,trim)
 return col

def vanity(origin):
 c=begin('Vanity · rounded oak and offset mirror',origin)
 box('Oak tabletop',(0,0,.78),(1.65,.60,.065),oak,.035)
 for x in [-.70,.70]:
  for y in [-.23,.23]:lathe('Tapered carved leg',[(0,.024,.024,0),(.045,.034,.034,0),(.12,.026,.026,0),(.60,.044,.044,0),(.71,.048,.048,0)],oak,20,center=(x,y))
 for x in [-.51,.51]:
  box('Drawer case',(x,0,.655),(.52,.51,.19),oak,.018);box('Cream recessed drawer',(x,-.264,.655),(.46,.035,.14),linen,.018)
  curve('Brass drawer pull',[(x-.08,-.29,.66),(x-.07,-.31,.66),(x+.07,-.31,.66),(x+.08,-.29,.66)],.007,brass)
 box('Back rail',(0,.23,.63),(1.43,.055,.11),oak,.012)
 # Mirror moves left; full right side remains clear around the teacher.
 mx=-.50
 for x in [mx-.24,mx+.24]:
  lathe('Mirror supported post',[(.81,.025,.025,0),(.84,.016,.016,0),(1.38,.014,.014,0)],brass,20,center=(x,.19))
 ell('Oval satin mirror',(mx,.19,1.22),(.45,.022,.65),mirror)
 curve('Continuous oval brass rim',[(mx+.238*cos(2*pi*i/64),.176,1.22+.338*sin(2*pi*i/64)) for i in range(65)],.012,brass)
 return c
def chair(origin):
 c=begin('Chair · upholstered sage oak',origin)
 box('Seat wooden rim',(0,0,.405),(.55,.55,.06),oak,.05);box('Shaped seat cushion',(0,-.01,.475),(.51,.51,.10),sage,.045)
 for x in [-.20,.20]:
  for y in [-.19,.19]:tube('Tapered chair leg',[(x*1.12,y*1.12,0),(x,y,.40)],[.019,.028],oak,16)
 for y in [-.17,.17]:tube('Chair stretcher',[(-.20,y,.18),(.20,y,.18)],[.012,.012],oak)
 # Curved backrest, not a ball: cylindrical swept cross-section, two upholstered faces.
 vs=[];fs=[]
 for z in [.47,.53,.76,.84]:
  for j in range(17):a=-1.0+2*j/16;vs.append((.30*sin(a),.30*cos(a)-.015,z-.035*a*a))
 for k in range(3):
  for j in range(16):a=k*17+j;fs.append((a,a+1,a+18,a+17))
 o=mesh('Curved upholstered backrest',vs,fs,sage);o.modifiers.new('Backrest padded depth','SOLIDIFY').thickness=.05;o.modifiers.new('Soft fabric contour','SUBSURF').levels=1
 curve('Oak back crest',[(.30*sin(-1+2*j/24),.30*cos(-1+2*j/24),.85-.035*(-1+2*j/24)**2) for j in range(25)],.017,oak)
 return c
def bed(origin):
 c=begin('Bed · separate frame mattress and sewn bedding',origin)
 box('Rounded oak bed frame',(0,0,.25),(1.6,2.05,.18),oak,.045)
 for x in [-.66,.66]:
  for y in [-.86,.86]:lathe('Bed tapered foot',[(0,.025,.025,0),(.035,.03,.03,0),(.20,.045,.045,0)],oak,20,center=(x,y))
 box('Mattress',(0,0,.43),(1.50,1.95,.23),linen,.10)
 # Rounded-arch headboard from a closed extruded polygon.
 outline=[(-.81,0),(.81,0),(.81,.72)]+[(.81*cos(pi*i/32),.72+.25*sin(pi*i/32)) for i in range(33)]
 vs=[(x,y,z+.20) for y in [.94,1.06] for x,z in outline];L=len(outline);fs=[tuple(range(L-1,-1,-1)),tuple(L+i for i in range(L))]+[(i,(i+1)%L,(i+1)%L+L,i+L) for i in range(L)]
 mesh('Arched upholstered headboard',vs,fs,terracotta)
 curve('Headboard oak welt',[(-.82,1.01,.23),(-.82,1.01,.92)]+[(.82*cos(pi-i*pi/32),1.01,.92+.25*sin(pi-i*pi/32)) for i in range(33)]+[(.82,1.01,.23)],.022,oak)
 for x in [-.385,.385]:
  o=box('Soft sewn pillow',(x,.67,.61),(.68,.45,.18),linen,.083);o.rotation_euler[0]=.12
  curve('Pillow seam',[(x+.30*cos(2*pi*i/40),.67+.19*sin(2*pi*i/40),.605) for i in range(41)],.002,trim)
 # Duvet drapes over mattress edges with real fold topology.
 vs=[];fs=[];NX=20;NY=24
 for j in range(NY+1):
  y=-1.0+1.35*j/NY
  for i in range(NX+1):
   x=-.81+1.62*i/NX;edge=max(0,(abs(x)-.68)/.13);z=.60-.20*edge*edge+.012*sin(x*19+y*8)+.009*sin(y*15+x*4);vs.append((x,y,z))
 for j in range(NY):
  for i in range(NX):a=j*(NX+1)+i;fs.append((a,a+1,a+NX+2,a+NX+1))
 o=mesh('Draped sage duvet',vs,fs,sage);o.modifiers.new('Duvet thickness','SOLIDIFY').thickness=.035;o.modifiers.new('Broad cloth folds','SUBSURF').levels=1
 box('Turned linen sheet',(0,.35,.62),(1.49,.17,.05),linen,.02)
 return c

def room():
 c=begin('Architecture · sealed 180 mm shell')
 surfaces=json.loads((P/'room-layout.json').read_text())['surfaces'];walls={}
 for a in surfaces:walls[a['id']]=box('Shell '+a['id'],a['location'],a['dimensions'],oak if a['id']=='floor' else wallmat,0)
 for op in json.loads((P/'openings.json').read_text())['openings']:
  d=(.6,op['widthMeters'],op['heightMeters']) if op['wall']=='left' else (op['widthMeters'],.6,op['heightMeters'])
  cut=box('Temporary aperture cutter',op['center'],d,None,0);w=walls[op['wall']];mod=w.modifiers.new(op['id']+' Exact Boolean','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cut;bpy.context.view_layer.objects.active=w;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cut,do_unlink=True)
 for side in [-1,1]:box('Back window reveal side',(-2.15+side*.72,2.36,1.8),(.045,.27,1.43),linen,.008)
 for z in [1.10,2.50]:box('Window sill or lintel',(-2.15,2.31,z),(1.52,.32,.055),oak,.012)
 box('Window mullion',(-2.15,2.39,1.80),(.035,.035,1.35),linen,.004)
 box('Window cross rail',(-2.15,2.39,1.76),(1.40,.035,.035),linen,.004)
 for x in [-2.94,-1.36]:
  # Flat draped mesh with genuine folds and top-to-bottom seam.
  v=[];f=[]
  for j in range(13):
   z=1.05+1.55*j/12
   for i in range(17):v.append((x+(i/16-.5)*.30,2.14+.035*sin(i*2*pi/4),z))
  for j in range(12):
   for i in range(16):a=j*17+i;f.append((a,a+1,a+18,a+17))
  o=mesh('Pleated linen curtain',v,f,linen);o.modifiers.new('Curtain cloth thickness','SOLIDIFY').thickness=.003
 curve('Curtain pole',[(-3.15,2.12,2.65),(-1.12,2.12,2.65)],.018,brass)
 for x in [-3.31,3.31]:box('Wall skirting',(x,0,.075),(.025,4.65,.15),linen,.006)
 box('Rear skirting',(0,2.30,.075),(6.6,.025,.15),linen,.006)
 box('Rear picture rail',(0,2.29,2.72),(6.6,.045,.045),oak,.005)
 for i in range(22):box('Floorboard',(-3.27+i*.31,0,.005),(.305,4.70,.012),oak,.003)
 # Complete domestic arrival and backed hall, kept outside camera's visible stage.
 box('Hall apron',(-4.0,-1.2,-.08),(1.2,1.30,.16),oak,0);box('Hall backing',(-4.65,-1.2,1.15),(.18,1.30,2.3),wallmat,0)
 for yy in [-1.67,-.73]:box('Door reveal',(-3.40,yy,1.05),(.23,.035,2.14),linen,.005)
 box('Door lintel',(-3.40,-1.2,2.12),(.23,1.01,.045),linen,.005)
 return c,walls

def dressing():
 begin('Dressing · functional restrained accents')
 # Continuous ellipse rug uses custom mesh and a woven piping seam.
 ell('Woven oval rug',(-.6,-.3,.012),(2.5,1.9,.023),linen)
 curve('Rug binding',[(-.6+1.23*cos(2*pi*i/80),-.3+.93*sin(2*pi*i/80),.022) for i in range(81)],.005,sage)
 box('Nightstand body',(2.98,1.85,.35),(.43,.43,.43),oak,.025)
 for x in [2.82,3.14]:
  for y in [1.69,2.01]:tube('Nightstand leg',[(x,y,.015),(x,y,.19)],[.02,.028],oak)
 box('Nightstand drawer',(2.98,1.619,.36),(.35,.02,.20),linen,.012)
 curve('Nightstand handle',[(2.92,1.60,.36),(3.04,1.60,.36)],.006,brass)
 lathe('Lamp foot',[(.568,.13,.13,0),(.58,.13,.13,0),(.595,.09,.09,0),(.61,.025,.025,0)],brass,40,center=(2.98,1.85))
 curve('Lamp stem',[(2.98,1.85,.60),(2.98,1.85,.91)],.014,brass)
 lathe('Linen lampshade',[(.84,.21,.21,0),(.85,.21,.21,0),(1.06,.13,.13,0),(1.07,.13,.13,0)],linen,48,center=(2.98,1.85))
 # Pot has a rim and soil; leaves have pointed, curved topology and an actual midrib.
 lathe('Terracotta plant pot',[(0,.16,.16,0),(.04,.17,.17,0),(.34,.22,.22,0),(.37,.235,.235,0),(.39,.23,.23,0)],terracotta,40,center=(-2.8,1.4))
 soil=mat('Soil',(.055,.032,.015),1);ell('Potting soil',(-2.8,1.4,.374),(.40,.40,.018),soil)
 for i in range(7):
  a=i*2.399;end=Vector((-2.8+.26*cos(a),1.4+.23*sin(a),.72+(i%3)*.12));base=Vector((-2.8,1.4,.36));curve('Stem',[base,(base+end)/2,end],.007,leafmat)
  tip=end+Vector((.16*cos(a),.16*sin(a),.17));side=Vector((-.07*sin(a),.07*cos(a),0));mid=(end+tip)/2+Vector((0,0,.025));mesh('Pointed folded leaf',[end,mid+side,tip,mid-side,mid+Vector((0,0,.016))],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],leafmat)
 # Clock is small, readable and separate from the hero silhouette.
 box('Clock oak case',(.45,2.24,2.15),(.70,.08,.28),oak,.025);box('Clock dark face',(.45,2.19,2.15),(.64,.014,.22),black,.012)
 bpy.ops.object.text_add(location=(.45,2.178,2.15),rotation=(pi/2,0,0));t=link(bpy.context.object,'23:00 clock lettering',linen);t.data.body='23:00';t.data.align_x='CENTER';t.data.align_y='CENTER';t.data.size=.145;t.data.extrude=.0002
 # Small skincare props with labels; these are unbranded construction placeholders.
 amber=mat('Bottle · amber',(.28,.12,.035),.28);sageglass=mat('Bottle · sage',(.38,.46,.26),.35)
 for x,h,m in [(-1.25,.22,amber),(-1.08,.17,sageglass)]:
  lathe('Generic skincare bottle',[(.815,.035,.035,-.76),(.83,.036,.036,-.76),(.815+h*.8,.036,.036,-.76),(.815+h*.9,.025,.025,-.76),(.815+h,.025,.025,-.76)],m,28,center=(x,0));box('Unbranded cream label',(x,-.797,.815+h*.47),(.052,.003,h*.35),linen,.002)
 box('Folded cotton towel',(-.02,-.83,.83),(.24,.15,.04),linen,.014)
 # Phone is on a sloping stand, physically supported by tabletop.
 tube('Phone support',[(-.06,-.46,.815),(-.06,-.38,.91)],[.012,.012],brass)
 o=box('Phone case',(-.06,-.43,.935),(.077,.014,.15),black,.007);o.rotation_euler[0]=-.2
 screen=mat('Phone screen · green',(.08,.21,.14),.45);o=box('Phone display',(-.06,-.441,.935),(.063,.003,.128),screen,.004);o.rotation_euler[0]=-.2
 begin('Ceiling fixture · explicit supported flush mount')
 lathe('Ceiling rose',[(2.94,.08,.08,0),(3.0,.08,.08,0)],brass,32,center=(0,1.7))
 lathe('Flush lampshade',[(2.84,.28,.28,0),(2.88,.30,.30,0),(2.94,.22,.22,0)],linen,48,center=(0,1.7))

def exterior():
 begin('Exterior · procedural night context')
 box('Night sky backing',(-2.15,4.4,1.80),(3.4,.10,2.8),night,0)
 for i in range(7):box('Night skyline',(-3.4+i*.40,4.20,.74+(i%3)*.10),(.31,.1,.35+(i%3)*.2),black,0)
 glow=mat('Moon · muted glow',(.82,.84,.61),.5);p=glow.node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color'].default_value=(.82,.84,.61,1);p.inputs['Emission Strength'].default_value=.5
 # A crescent assembled from a single closed 2D polygon, not intersecting disks.
 pts=[(-1.8+.17*cos(math.radians(a)),4.13,2.0+.17*sin(math.radians(a))) for a in range(55,306,5)];pts+=[(-1.75+.133*cos(math.radians(a)),4.13,2.0+.133*sin(math.radians(a))) for a in range(305,54,-5)]
 mesh('Crescent moon silhouette',pts,[tuple(range(len(pts)))],glow)
 for i in range(18):ell('Distant star',(-3.3+(i*43%100)*.023,4.10,1.15+(i*37%100)*.017),(.012,.008,.012),glow)

def area(n,pos,target,power,color,size):
 data=bpy.data.lights.new(n,'AREA');data.energy=power;data.color=color;data.shape='DISK';data.size=size;o=bpy.data.objects.new(n,data);S.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
def camera(n,pos,target,fov=40):
 data=bpy.data.cameras.new(n);o=bpy.data.objects.new(n,data);S.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();data.sensor_fit='VERTICAL';data.sensor_height=24;data.lens=24/(2*math.tan(math.radians(fov/2)));return o

# Build individual editable assets, then the approved room arrangement. No accepted-Meshy placeholders.
stand=character('Teacher · standing reference sculpt',(10,0,0),False)
teacher=character('Teacher · seated room sculpt',(-.35,-.05,.01),True)
desk=vanity((-.65,-.7,.01));seat=chair((-.35,0,.01));bedcol=bed((1.95,1.15,.01));architecture,walls=room();dressing();exterior()
fixture_manifest={'schema':'truong-alo.fixture-manifest.v1','fixtures':[
 {'id':'Key · warm vanity bounce','position':[-2.0,-2.5,3.0],'target':[-.35,0,1.0],'watts':280,'color':[1,.80,.61],'size':3.0},
 {'id':'Window · soft blue night fill','position':[-2.0,2.1,2.35],'target':[-.35,0,1.0],'watts':110,'color':[.52,.69,1],'size':1.2},
 {'id':'Camera · restrained face fill','position':[1,-3.0,2.0],'target':[-.35,0,1.15],'watts':95,'color':[1,.91,.78],'size':2.0},
 {'id':'Ceiling · diffuse glow','position':[0,1.7,2.82],'target':[0,.3,0],'watts':28,'color':[1,.83,.65],'size':.45},
 {'id':'Bedside · practical warm pool','position':[2.98,1.85,.9],'target':[2.7,1.7,.15],'watts':12,'color':[1,.60,.31],'size':.20}]}
(P/'lighting-manifest.json').write_text(json.dumps(fixture_manifest,indent=2)+'\n')
for a in fixture_manifest['fixtures']:area(a['id'],a['position'],a['target'],a['watts'],a['color'],a['size'])
S.world.use_nodes=True;S.world.node_tree.nodes.get('Background').inputs[0].default_value=(.12,.16,.22,1);S.world.node_tree.nodes.get('Background').inputs[1].default_value=.22
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=96;S.cycles.use_denoising=False;S.cycles.max_bounces=5;S.cycles.transparent_max_bounces=4
S.render.resolution_x=1600;S.render.resolution_y=900;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.view_settings.view_transform='AgX'
main=camera('Production camera · approved 16x9',[.05,-5.4,2.05],[.05,.2,1.2],33.5);S.camera=main
for o in stand.objects:o.hide_render=True
walls['front'].hide_render=True;walls['ceiling'].hide_render=False
def render(path,cam,w=1600,h=900,samples=96):
 S.camera=cam;S.render.resolution_x=w;S.render.resolution_y=h;S.cycles.samples=samples;S.render.filepath=str(P/path);bpy.ops.render.render(write_still=True)
def triangles(col):
 total=0;deps=bpy.context.evaluated_depsgraph_get()
 for o in col.objects:
  if o.type not in {'MESH','CURVE','FONT'}:continue
  e=o.evaluated_get(deps);m=e.to_mesh();m.calc_loop_triangles();total+=len(m.loop_triangles);e.to_mesh_clear()
 return total
audit={'roomId':'truong-alo-bedroom-v2','generator':'Manual Blender authored topology; no API calls','assets':{},'paidCreditsConsumed':0,'runtimeExported':False}
for name,col in [('teacher-standing',stand),('teacher-seated',teacher),('vanity',desk),('chair',seat),('bed',bedcol)]:
 file=P/'meshes'/f'{name}.blend';bpy.data.libraries.write(str(file),{col},fake_user=True);audit['assets'][name]={'path':str(file.relative_to(P)),'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'evaluatedTriangles':triangles(col)}
bpy.ops.wm.save_as_mainfile(filepath=str(P/'meshes/bedroom-v2.blend'))
audit['roomTrianglesExcludingStandingReference']=sum(triangles(c) for c in S.collection.children if c!=stand)
(P/'meshes/manual-audit.json').write_text(json.dumps(audit,indent=2)+'\n')
print('PRE_RENDER_TRIANGLES',audit['roomTrianglesExcludingStandingReference'],flush=True)
if audit['roomTrianglesExcludingStandingReference']>90000:raise RuntimeError('Room exceeds the declared 90k triangle budget before render')
render('renders/production.png',main)
close=camera('Face and glasses review',[.2,-1.7,1.53],[-.35,-.04,1.29],35)
render('renders/face-closeup.png',close,1000,1000,96)
wide=camera('Wider room review',[-.1,-6.8,2.7],[-.1,.3,1.25],46)
render('renders/wide.png',wide,1000,650,24)
# Seven shell/ceiling review views. Camera-side cutaway is disabled for inside views.
walls['front'].hide_render=False;walls['ceiling'].hide_render=False
corners=[]
for i,(pos,target) in enumerate([((-3.18,-2.18,1.5),(0,.5,1.4)),((3.18,-2.18,1.5),(0,.5,1.4)),((-3.18,2.18,1.5),(0,-.5,1.4)),((3.18,2.18,1.5),(0,-.5,1.4))]):
 cam=camera('Corner QA '+str(i+1),pos,target,120);path=f'renders/corner-{i+1}.png';render(path,cam,640,420,12);corners.append(path)
ceilings=[]
for n,pos,target in [('center-up',(0,.45,1.1),(0,.45,3.0)),('ceiling-oblique-a',(-2.5,-1.7,1.0),(0,.45,2.95)),('ceiling-oblique-b',(2.5,1.7,1.0),(0,.45,2.95))]:
 cam=camera(n,pos,target,95);path=f'renders/{n}.png';render(path,cam,640,420,12);ceilings.append(path)
audit['reviewRenders']={'corners':corners,'ceiling':ceilings};audit['roomTrianglesExcludingStandingReference']=sum(triangles(c) for c in S.collection.children if c!=stand)
audit['notes']=['Native Blender source only; no Unity import or GLB export before Form approval.','Standing reference and seated sculpt share face construction; no automatic rig or animation claimed.','Front wall and ceiling hidden only in main cinematic render; retained for QA views.']
(P/'meshes/manual-audit.json').write_text(json.dumps(audit,indent=2)+'\n')
walls['front'].hide_render=True;walls['ceiling'].hide_render=False;S.camera=main;S.render.resolution_x=1600;S.render.resolution_y=900
bpy.ops.wm.save_as_mainfile(filepath=str(P/'meshes/bedroom-v2.blend'))
print('MANUAL_ROOM_COMPLETE: source, hashes, reference assets and ten actual Blender review renders; no runtime export')
