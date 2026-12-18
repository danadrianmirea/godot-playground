import bpy as b, os, math
from math import sin,cos,pi
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
root=os.getcwd()
mats={}
def mat(name,color,glow=0):
 m=b.data.materials.new(name);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF')
 c=[(v/255)**2.2 for v in bytes.fromhex(color)]+[1]
 p.inputs['Base Color'].default_value=c;m.diffuse_color=c
 if glow:
  p.inputs['Emission Color'].default_value=c;p.inputs['Emission Strength'].default_value=glow
 mats[name]=m
 return name
wall=mat('Plaster','e3e1d4');black=mat('Graphite','273439');steel=mat('Steel','647377')
oak=mat('Beech','c58b54');light=mat('Ash','dca66c');dark=mat('Walnut','895537')
blue=mat('Petrol','206065');pad=mat('Padding','32767a');white=mat('Enamel','f5f4e9')
red=mat('Vermilion','df4522');glass=mat('Daylight','cdeaff',2);lamp=mat('Light','fff7de',4)
floor=mat('Maple','ffffff')
n=mats[floor].node_tree;tex=n.nodes.new('ShaderNodeTexImage');tex.image=b.data.images.load(root+'/source/maple.jpg')
p=n.nodes.get('Principled BSDF');n.links.new(tex.outputs[0],p.inputs[0]);p.inputs['Roughness'].default_value=.34
V=[];F=[];M=[]
def geo(v,f,m):
 i=len(V);V.extend(v);F.extend([[i+j for j in face] for face in f]);M.extend([m]*len(f))
def box(x,y,z,a,d,h,m):
 geo([(x+i*a/2,y+j*d/2,z+k*h/2) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
def rod(a,d,r,m,q=8):
 a,d=Vector(a),Vector(d);w=(d-a).normalized();u=w.orthogonal().normalized()*r;v=w.cross(u)
 geo([p+u*cos(i*2*pi/q)+v*sin(i*2*pi/q) for p in (a,d) for i in range(q)], [list(reversed(range(q))),list(range(q,2*q))]+[(i,(i+1)%q,(i+1)%q+q,i+q) for i in range(q)],m)
def module(name,poses=[(0,0,0)]):
 mesh=b.data.meshes.new(name);mesh.from_pydata(V,[],F)
 keys=list(dict.fromkeys(M))
 for k in keys:mesh.materials.append(mats[k])
 for f,m in zip(mesh.polygons,M):f.material_index=keys.index(m)
 if name=='Court':
  uv=mesh.uv_layers.new()
  for l in mesh.loops:
   x,y,z=V[l.vertex_index];uv.data[l.index].uv=(x/34+.5,y/20+.5)
 for x,y,t in poses:
  ob=b.data.objects.new(name,mesh);S.collection.objects.link(ob);ob.location=(x,y,0);ob.rotation_euler.z=t
 V.clear();F.clear();M.clear()
box(0,0,-.08,34,20,.16,floor);module('Court')
bays=[(x,-10,0) for x in range(-15,16,2)]
back=[(x,10,pi) for x in range(-15,16,2)]
ends=[(s*17,y,s*pi/2) for s in [-1,1] for y in range(-9,10,2)]
box(0,-.11,1.8,2,.22,3.6,wall)
box(0,-.11,8.35,2,.22,1.3,wall)
box(0,.01,1.13,2,.03,2.26,dark)
for i in range(16):box(-.9375+i*.125,.039,1.15,.121,.04,2.18,[oak,light,oak,oak][i%4])
box(0,.06,.065,2,.06,.13,black);box(0,.06,2.245,2,.06,.08,dark)
box(0,.01,2.48,2,.03,.38,blue)
module('Wainscot',bays+back+ends+[(x,y,t) for y,t in [(-10,0),(10,pi)] for x in [-16,16]])
box(0,-.1,5.65,2,.2,4.1,wall);module('UpperWall',back+ends+[(x,y,t) for y,t in [(-10,0),(10,pi)] for x in [-16,16]])
box(0,-.12,5.65,2,.03,4.1,glass);module('WindowPane',bays)
for x in [-.96,0,.96]:box(x,0,5.65,.075,.18,4.1,steel)
for z in [3.62,5,6.35,7.68]:box(0,0,z,2,.2,.08,white)
box(0,.09,3.55,2,.35,.1,wall);module('Mullions',bays)
box(0,0,9.12,34.4,20.4,.24,dark)
for i in range(100):box(0,i*.2-9.9,8.99,34,.185,.05,oak if i%3 else light)
module('Ceiling')
for s in [-1,1]:
 box(0,9.83*s,5.83,.32,.34,6.34,wall)
box(0,0,8.56,.23,20,.82,oak)
box(0,0,8.16,.24,20,.055,dark)
module('Glulam',[(x,0,0) for x in range(-16,17,4)])
for y in [-6,-2,2,6]:
 box(0,y,8.09,34,.13,.14,steel)
 for x in range(-14,15,4):box(x,y,8,2.8,.24,.055,lamp)
module('Lighting')
for x in [-1.12,0,1.12]:
 for s in [-1,1]:
  rod((x,s*.19,.04),(x,s*.13,.42),.023,blue)
  box(x,s*.19,.028,.08,.08,.055,black)
 box(x,0,.395,.06,.36,.045,blue)
box(0,0,.28,2.26,.05,.07,blue)
for y in [-.12,0,.12]:box(0,y,.443,2.9,.112,.05,light)
module('Bench',[(x,s*9.34,0) for s in [-1,1] for x in ([-10,-6,-2,2,6,10] if s<0 else [-10,-6,6,10])])
for x in [-.46,.46]:box(x,0,1.49,.062,.14,2.94,oak)
for i in range(13):
 y=-.13 if i==12 else 0
 rod((-.46,y,.22+i*.217),(.46,y,.22+i*.217),.019,light)
for x in [-.46,.46]:box(x,0,2.83,.062,.34,.12,oak)
module('WallBars',[(i+.5,9.73,0) for i in range(-4,4)])
for x in [-.5,.5]:
 box(x,.09,1.12,.99,.1,2.24,blue);box(x,.15,1.1,.89,.03,2.1,pad)
 box(x,.17,1.64,.34,.03,.49,black);box(x,.19,1.64,.29,.02,.44,glass)
 box(x*.35,.22,1,.21,.08,.035,steel)
box(0,.11,2.27,2.08,.14,.08,black)
module('Doors',[(x,s*10,pi if s>0 else 0) for s in [-1,1] for x in [-14,14]])
for i in range(-3,3):box(i+.5,.14,1.08,.986,.2,2.16,pad)
for s in [-1,1]:
 for z in [3.25,5.55]:
  rod((s*.7,0,z),(s*.7,4.14,3.54),.046,steel)
  box(s*.7,.05,z,.22,.11,.4,black)
box(0,4.16,3.425,1.8,.08,1.05,white)
for w,h,z in [(1.74,1,3.425),(.59,.45,3.3)]:
 for s in [-1,1]:
  box(s*w/2,4.205,z,.04,.012,h,black);box(0,4.205,z+s*h/2,w,.012,.04,black)
box(0,4.28,3.025,.15,.2,.05,red)
def hoop(i,j):
 a=i*pi/8;r=[.23,.17,.14,.15][j]
 return (r*cos(a),4.575+r*sin(a),3.05-j*.14)
for i in range(16):
 rod(hoop(i,0),hoop(i+1,0),.012,red)
 for j in range(3):
  for s in [-1,1]:rod(hoop(i,j),hoop(i+s,j+1),.0035,white,4)
module('Basket',[(-17,0,-pi/2),(17,0,pi/2)])
print('Triangles',sum(len(f.vertices)-2 for o in S.objects for f in o.data.polygons))
b.ops.export_scene.gltf(filepath=root+'/Hall.glb',export_format='GLB',export_image_format='AUTO')
for o in S.objects:
 if o.name.startswith('WindowPane'):o.visible_shadow=False
b.ops.object.camera_add(location=(-14.6,-7.95,2.15))
cam=b.context.object;cam.rotation_euler=(Vector((2,1.8,2.85))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=21;S.camera=cam
b.ops.object.light_add(type='SUN');sun=b.context.object;sun.rotation_euler=Vector((.44,1,-.77)).to_track_quat('-Z','Y').to_euler();sun.data.energy=5;sun.data.angle=.045
for y in [-5,5]:
 b.ops.object.light_add(type='AREA',location=(0,y,7.8));l=b.context.object.data;l.shape='RECTANGLE';l.size=29;l.size_y=8;l.energy=2800
S.world=b.data.worlds.new('Sky');S.world.color=(.5,.6,.7)
S.render.engine='CYCLES';S.cycles.samples=6;S.cycles.use_denoising=False;S.render.resolution_percentage=100;S.render.resolution_x=1120;S.render.resolution_y=630
b.ops.file.pack_all();b.ops.wm.save_as_mainfile(filepath=root+'/source/Gym.blend')
S.render.filepath='/tmp/gym.png';b.ops.render.render(write_still=True)
