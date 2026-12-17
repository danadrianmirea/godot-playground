import bpy as b, math, random, os
from math import pi,sin,cos
from mathutils import Vector
os.chdir(os.path.dirname(os.path.abspath(__file__)))
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
random.seed(8)
M={}
for k,h in zip('cream white sage deep gold oak wood dark coal blue sky rose rust sand leaf mint tile grout peach'.split(),'f5ead5 fffbf1 779e91 245458 ebb551 d49a62 925537 542f26 252f36 347481 b5e1e9 eda08a c85232 eac799 357157 92be76 b9d3c9 708b88 e6ad88'.split()):
 m=M[k]=b.data.materials.new(k);m.use_nodes=True
 m.diffuse_color=(*( ((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4)),1)
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs[0].default_value=m.diffuse_color
 p.inputs['Roughness'].default_value=.39 if k in ['white','tile','coal'] else .73
parts=[];mods=[]
def finish():
 if not parts:return
 b.ops.object.select_all(action='DESELECT')
 for o in parts:o.select_set(True)
 b.context.view_layer.objects.active=parts[0]
 if len(parts)>1:b.ops.object.join()
 o=parts[0];o.name=name+('-col' if solid else '')
 s.cursor.location=pivot;b.ops.object.origin_set(type='ORIGIN_CURSOR')
 mods.append(o);parts.clear()
def group(n,x,y,z=0,c=True):
 global name,pivot,solid
 finish();name=n;pivot=(x,y,z);solid=c
def shape(k,x,y,z,a,d,h,r=0,t=0):
 if r==-1:b.ops.mesh.primitive_cylinder_add(vertices=32,radius=.5,depth=1)
 elif r==-2:b.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,radius=.5)
 else:b.ops.mesh.primitive_cube_add(size=1)
 o=b.context.object;o.location=(x,y,z);o.data.materials.append(M[k])
 for v in o.data.vertices:v.co.x*=a;v.co.y*=d;v.co.z*=h
 if r>0:
  f=o.modifiers.new('Soft','BEVEL');f.width=r;f.segments=3
  b.ops.object.modifier_apply(modifier=f.name)
 if r==-2:
  for f in o.data.polygons:f.use_smooth=True
 o.rotation_euler=t if isinstance(t,tuple) else (0,0,t);parts.append(o);return o
B=shape
def C(k,x,y,z,w,h):return B(k,x,y,z,w,w,h,-1)
def E(k,x,y,z,w,d,h,t=0):return B(k,x,y,z,w,d,h,-2,t)
def legs(x,y,a,d,h,k='wood'):
 for i in [-1,1]:
  for j in [-1,1]:C(k,x+i*a,y+j*d,h/2,.055,h)
def pot(n,x,y,z,q):
 group(n,x,y,z,False)
 C('rust',x,y,z+.17*q,.37*q,.34*q);C('peach',x,y,z+.32*q,.41*q,.07*q);C('dark',x,y,z+.36*q,.34*q,.02*q)
 for i in range(13):
  u=i*2.4;v=.18*(i%4)
  E(['leaf','sage','mint'][i%3],x+.32*q*sin(v)*cos(u),y+.32*q*sin(v)*sin(u),z+q*(.7-v*.32),.15*q,.055*q,.78*q,(0,v*2,u))
group('Foundation',4,3)
B('wood',4,3,-.13,8.28,6.28,.2)
group('Parquet',0,0,0,False)
for j in range(25):
 x=0
 while x<7.999:
  w=min(8-x,1.6 if x else [.55,1.1,1.6][j%3])
  B(random.choice(['oak']*5+['sand','peach']),x+w/2,j*.24+.12,-.015,w-.004,.237,.03)
  x+=w
for n,x,y,a,d in [('West',-.07,3,.14,6),('East',8.07,3,.14,6)]:
 group(n,x,y);B('cream',x,y,1.4,a,d,2.8);B('white',x,y,.06,.2,d,.12)
group('North',4,6)
for l,r in [(-.14,.65),(3.8,5.25),(6.85,8.14)]:B('cream',(l+r)/2,6.07,1.4,r-l,.14,2.8)
for l,r in [(.65,3.8),(5.25,6.85)]:
 x=(l+r)/2;w=r-l
 for z,h in [(.53,1.06),(2.62,.36)]:B('cream',x,6.07,z,w,.14,h)
 B('sky',x,6.12,1.75,w,.02,1.38)
 for i in range(4):B('white',l+.03+i*(w-.06)/3,6.04,1.75,.06,.11,1.38)
 for z in [1.09,2.41]:B('white',x,6.04,z,w,.12,.06)
 B('oak',x,5.97,1.05,w+.12,.32,.055,.01)
group('South',4,0)
for x,w in [(1.48,3.24),(6.27,3.74)]:B('cream',x,-.07,1.4,w,.14,2.8)
B('cream',3.75,-.07,2.53,1.3,.14,.54)
group('Entry',3.1,0);B('wood',3.75,-.06,1.13,1.3,.09,2.26)
for z in [.55,1.62]:B('oak',3.75,-.005,z,1.1,.035,.92,.02)
B('gold',4.22,.06,1,.2,.08,.04,.01)
group('Roof',4,3,2.8);B('cream',4,3,2.89,8.28,6.28,.18)
group('Divider',4.8,0)
for l,r in [(0,.72),(2.04,3.05),(4.45,6)]:B('cream',4.8,(l+r)/2,1.4,.14,r-l,2.8)
for l,r in [(.72,2.04),(3.05,4.45)]:
 B('cream',4.8,(l+r)/2,2.54,.14,r-l,.52)
 for y in [l,r]:B('oak',4.8,y,1.15,.18,.055,2.3)
 B('oak',4.8,(l+r)/2,2.28,.18,r-l+.06,.07)
group('WetWall',4.87,2.6);B('sage',6.435,2.6,1.4,3.13,.14,2.8)
group('BathSlidingDoor',4.68,2.04);B('deep',4.68,2.72,1.13,.065,1.36,2.26)
B('gold',4.63,2.16,1,.04,.04,.28)
# lounge
group('Daybed',.72,4.23);legs(.72,4.23,.49,1,.26)
B('dark',.72,4.23,.27,1.32,2.35,.18,.045)
B('deep',.15,4.23,.72,.21,2.34,1,.09)
for y in [3.13,5.33]:B('deep',.72,y,.52,1.31,.16,.68,.07)
B('blue',.8,4.23,.49,1.16,2.04,.3,.12)
for i,k in enumerate(['gold','sage','white']):B(k,.42,3.55+.67*i,.89,.26,.66,.64,.12,(0,-.22,0))
B('white',.9,4.98,.75,.9,.42,.21,.095)
B('rust',1,3.66,.643,.85,.66,.055,.025);B('rust',1.405,3.66,.45,.055,.66,.41,.023)
for y in [3.4,3.47,3.86]:B('sand',1,y,.674,.85,.023,.008)
group('Rug',2.52,4.1,0,False)
B('cream',2.52,4.1,.009,2.1,2.83,.018,.009)
for i in [-1,1]:
 for j in range(3):B('rust',2.52,4.1+i*(1.17+.08*j),.02,2.08,.035,.005)
 for j in range(4):B('sand',2.52+i*.81,3.31+j*.53,.02,.28,.28,.005,0,.785)
group('CoffeeTable',2.24,4.15)
for i in range(3):C('dark',2.24+.29*cos(i*2.094),4.15+.29*sin(i*2.094),.21,.06,.42)
C('wood',2.24,4.15,.435,.94,.06)
B('cream',2.31,4,.49,.21,.29,.05,.01,.3);C('gold',2.05,4.22,.53,.105,.13);C('dark',2.05,4.22,.598,.085,.005)
pot('Fern',.52,2.57,0,1.23)
group('Media',4.47,5.27);legs(4.47,5.27,.14,.53,.2)
B('wood',4.47,5.27,.37,.45,1.32,.42,.02)
for y in [4.95,5.59]:B('oak',4.23,y,.37,.04,.61,.35,.01)
B('coal',4.49,5.27,1.03,.07,1.17,.73,.02);B('deep',4.45,5.27,1.03,.015,1.1,.66)
B('coal',4.49,5.27,.63,.24,.34,.1)
group('Bookcase',.23,1.14)
for y in [.42,1.86]:B('wood',.23,y,.96,.43,.06,1.92)
for i in range(5):
 z=.12+i*.45;B('oak',.23,1.14,z,.44,1.46,.05)
 if i<4:
  for j in range(9):
   h=random.uniform(.22,.38);B(random.choice(['rust','blue','deep','sand','cream']),.25,.51+.11*j,z+.03+h/2,.27,.098,h,.007)
pot('Ivy',.23,1.42,1.95,.58)
group('Print',0,4.25,1.92,False)
B('wood',.032,4.25,1.92,.06,1.4,.93);B('sand',.069,4.25,1.92,.02,1.31,.84)
E('rust',.083,4.5,2,.014,.53,.53)
for i in range(4):B('deep',.092,3.94+i*.09,1.9,.015,.045,.58-.08*i)
group('FloorLamp',1.78,5.63);C('coal',1.78,5.63,.04,.38,.08);C('gold',1.78,5.63,.86,.036,1.65);C('gold',1.78,5.63,1.65,.46,.36)
# kitchen
for i,k in enumerate(['Sink','Prep','Hob']):
 x=5.39+i*.85
 group(k,x,5.62);B('deep',x,5.62,.45,.845,.7,.87,.012)
 B('cream',x,5.62,.91,.85,.76,.07,.012)
 for z in [.31,.69]:
  B('sage',x,5.25,z,.81,.05,.355,.012);B('gold',x,5.208,z+.1,.32,.045,.026,.008)
 if i==0:
  B('coal',x,5.58,.95,.62,.45,.02,.01);B('grout',x,5.58,.964,.55,.39,.01)
  C('coal',x,5.84,1.1,.04,.32);B('coal',x,5.73,1.25,.04,.26,.04)
 if i==1:
  B('wood',x,5.55,.965,.45,.32,.04,.015,.16)
  for j in range(3):E(['rust','gold','mint'][j],x-.12+j*.12,5.55,1.048,.13,.13,.13)
 if i==2:
  B('coal',x,5.59,.96,.7,.57,.03,.01)
  for a in [-.16,.16]:
   for d in [-.135,.135]:
    C('grout',x+a,5.59+d,.98,.218,.01);C('coal',x+a,5.59+d,.987,.195,.01)
  B('coal',x,5.19,.47,.69,.04,.53,.02);B('gold',x,5.14,.65,.56,.05,.035)
group('Fridge',7.62,4.78)
B('white',7.62,4.78,1,.74,.83,2,.05)
for z,h in [(.65,1.26),(1.65,.69)]:
 B('tile',7.22,4.78,z,.09,.81,h,.035);B('coal',7.15,4.48,z,.045,.046,.37,.015)
group('Breakfast',6.44,3.38);C('dark',6.44,3.38,.38,.14,.76);C('wood',6.44,3.38,.765,1.08,.07)
pot('Herbs',6.44,3.38,.8,.42)
for i in [-1,1]:
 x=6.44+i*.77;group('Chair'+str(i),x,3.38);legs(x,3.38,.16,.16,.44)
 B('gold',x,3.38,.46,.46,.47,.09,.04);B('gold',x+i*.21,3.38,.71,.06,.47,.52,.025)
# bath
group('Mosaic',4.87,0,0,False)
B('grout',6.435,1.265,.01,3.13,2.53,.02)
for i in range(10):
 for j in range(8):B(['tile','white'][(i+j)%2],5.0265+i*.313,.158+j*.316,.023,.306,.309,.01)
group('Shower',7.41,1.89)
B('white',7.41,1.89,.09,1.15,1.24,.14,.04);C('coal',7.45,2,.165,.13,.01)
B('deep',7.41,1.27,.99,1.15,.08,1.95);B('oak',7.41,1.27,1.98,1.17,.1,.05)
C('gold',7.46,2.43,1.5,.04,1.46);B('gold',7.46,2.19,2.22,.04,.51,.04);C('coal',7.46,1.96,2.18,.32,.06)
B('gold',7.46,2.42,1.1,.33,.09,.07)
group('Toilet',7.52,.62);B('white',7.85,.62,.47,.26,.52,.89,.07)
E('white',7.49,.62,.26,.71,.44,.49);E('white',7.46,.62,.47,.69,.5,.1);C('gold',7.85,.62,.92,.07,.02)
group('Vanity',5.81,2.22);B('wood',5.81,2.22,.52,1.02,.54,.69,.03)
B('white',5.81,2.22,.88,1.08,.59,.07,.02)
E('white',5.81,2.17,.94,.71,.42,.23);E('tile',5.81,2.17,1.03,.51,.32,.06)
C('gold',5.81,2.42,1.06,.04,.31);B('gold',5.81,2.33,1.2,.04,.2,.04)
E('gold',5.81,2.49,1.73,.86,.06,.86);E('sky',5.81,2.45,1.73,.79,.04,.79)
finish()
s.cursor.location=(0,0,0)
b.ops.object.select_all(action='SELECT')
b.ops.export_scene.gltf(filepath='../Studio.glb',use_selection=True)
b.ops.object.select_all(action='DESELECT')
for o in mods:
 if o.name.split('-')[0] in ['Roof','South','Entry','West','Print']:o.hide_render=True;o.hide_set(True)
b.ops.object.camera_add(location=(0,-8,24))
cam=s.camera=b.context.object;cam.rotation_euler=(Vector((4,3,.8))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=11.6
s.world=b.data.worlds.new('Softbox');s.world.color=(.72,.79,.88)
b.ops.object.light_add(type='AREA',location=(2,-1,9));b.context.object.data.energy=1250;b.context.object.data.shape='DISK';b.context.object.data.size=6
s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=False;s.render.resolution_x=1100;s.render.resolution_y=970
s.render.filepath='//Preview.png'
for a in b.context.screen.areas:
 if a.type=='VIEW_3D':a.spaces.active.region_3d.view_perspective='CAMERA';a.spaces.active.overlay.show_overlays=False;a.spaces.active.shading.color_type='MATERIAL'
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Studio.blend'))
b.ops.render.render(write_still=True)
