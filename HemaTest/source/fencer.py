import bpy as b, os, math
from math import sin,cos,pi,sqrt
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
materials={}
for entry in 'skin:b67b5e lip:924f41 hair:30231e eye:ded4bd iris:43372e shirt:42637b seam:243f54 shorts:243040 sock:d5d6cc sole:ece8de rubber:222329 padded:262b34 quilt:383f4a piping:a43e29 plate:424b57 rim:11151b steel:9aa8b6 edge:d4dbe1 mesh:59626b grip:713328'.split():
 name,c=entry.split(':');m=b.data.materials.new(name);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');m.diffuse_color=p.inputs[0].default_value=[(n/255)**2.2 for n in bytes.fromhex(c)]+[1]
 p.inputs['Roughness'].default_value=.31 if name in ('steel','edge','plate') else .76
 if name in ('steel','edge'):p.inputs['Metallic'].default_value=.48
 materials[name]=m
V=[];F=[];M=[];orig={}
def emit(v,f,m):
 n=len(V);V.extend(v);F.extend([[i+n for i in face] for face in f]);M.extend([m]*len(f))
def node(name,parent=None,pos=None):
 pos=Vector(pos) if pos!=None else orig.get(parent,Vector())
 mesh=None
 if V:
  mesh=b.data.meshes.new(name);mesh.from_pydata([Vector(v)-pos for v in V],[],F)
  keys=list(dict.fromkeys(M))
  for k in keys:mesh.materials.append(materials[k])
  for f,k in zip(mesh.polygons,M):f.material_index=keys.index(k);f.use_smooth=len(f.vertices)<=4 and name!='Feder'
  V.clear();F.clear();M.clear()
 o=b.data.objects.new(name,mesh);S.collection.objects.link(o);orig[o]=pos
 o.parent=parent;o.location=pos-orig.get(parent,Vector())
 return o
def rings(rows,m):
 n=len(rows[0]);k=(len(rows)-1)*n
 emit(sum(rows,[]),[list(reversed(range(n))),list(range(k,k+n))]+[(j+i,j+(i+1)%n,j+n+(i+1)%n,j+n+i) for j in range(0,k,n) for i in range(n)],m)
def loft(m,profile,x=0,y=0,n=20):
 rows=[]
 for z,w,d,*off in profile:
  a,h=(off+[0,0])[:2]
  rows.append([(x+a+w*cos(i*2*pi/n),y+h+d*sin(i*2*pi/n),z) for i in range(n)])
 rings(rows,m)
def bulb(m,x,y,z,w,d,h,n=12):
 loft(m,[(z+h*sin(t),w*cos(t),d*cos(t)) for t in [-1.52,-1.15,-.78,-.39,0,.39,.78,1.15,1.52]],x,y,n)
def tube(m,a,c,r,n=7):
 a,c=Vector(a),Vector(c);w=(c-a).normalized();u=w.orthogonal().normalized()*r;v=w.cross(u)
 rings([[p+u*cos(2*pi*i/n)+v*sin(2*pi*i/n) for i in range(n)] for p in (a,c)],m)
def band(m,z,w,d,h,x=0,y=0):
 loft(m,[(z,w,d),(z+h,w,d)],x,y)
body=node('Torso',None,(0,0,.96))
# Adapt the anatomical face, ears and neck from the CC0 MakeHuman base.
vs=[];g=''
for l in open('source/base.obj'):
 if l.startswith('v '):vs.append(tuple(map(float,l.split()[1:])))
 if l.startswith('g '):g=l.strip()
 if g=='g body' and l.startswith('f '):
  vsf=[vs[int(i.split('/')[0])-1] for i in l.split()[1:]]
  if min(a[1] for a in vsf)<5.69:continue
  x,z,y=[sum(a)/len(a) for a in zip(*vsf)]
  hair=z>7.85-.24*abs(x)-max(0,1.2-y)*.96 or (y<.14 and z>6.56)
  k='hair' if hair else 'lip' if 6.44<z<6.51 and y>1.47 and abs(x)<.245 else 'skin'
  emit([(a*.108,(.49-c)*.104,1.826+(h-8.49)*.104) for a,h,c in vsf],[range(len(vsf))],k)
for s in [-1,1]:
 bulb('eye',s*.033,-.079,1.701,.014,.014,.013)
 bulb('iris',s*.033,-.092,1.701,.005,.002,.005)
 tube('hair',(s*.015,-.102,1.72),(s*.052,-.09,1.718),.003)

head=node('Face',body)
import bmesh
bm=bmesh.new();bm.from_mesh(head.data);bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.00001);# Trim the uneven shoulder remnants and continue the actual neck edge into the collar.
cut=1.568-.96
bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,cut),plane_no=(0,0,1),clear_inner=True,dist=.000001)
edges=[e for e in bm.edges if e.is_boundary and all(abs(v.co.z-cut)<.00001 for v in e.verts)]
# Ease the original neck into a centered cross-section at the seam.
for v in bm.verts:
 t=max(0.0,1.0-(v.co.z-cut)/.036)
 if t>0:
  angle=math.atan2(v.co.y-.016,v.co.x)
  v.co.x += t*(.051*cos(angle)-v.co.x)
  v.co.y += t*(.055*sin(angle)+.016-v.co.y)
for height,width,depth in [(1.548,.053,.056),(1.534,.058,.06),(1.52,.066,.067),(1.503,.079,.077)]:
 result=bmesh.ops.extrude_edge_only(bm,edges=edges)
 verts=[v for v in result['geom'] if isinstance(v,bmesh.types.BMVert)]
 for v in verts:
  a=math.atan2(v.co.y-.016,v.co.x)
  v.co=(width*cos(a),depth*sin(a)+(height-1.503)*.22,height-.96)
 edges=[e for e in result['geom'] if isinstance(e,bmesh.types.BMEdge) and all(v in verts for v in e.verts)]
bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
for f in bm.faces:f.smooth=True
bm.to_mesh(head.data);bm.free()
loft('shirt',[(.906,.213,.162),(.94,.211,.158),(.98,.201,.154),(1.01,.178,.13),(1.09,.161,.111),(1.21,.17,.12),(1.34,.206,.139),(1.42,.22,.123),(1.47,.208,.102),(1.512,.086,.084),(1.52,.066,.072)])
band('seam',1.509,.088,.085,.011);band('seam',.906,.214,.163,.009)
node('Tee',body)
loft('padded',[(.89,.223,.171),(.916,.224,.172),(1.06,.181,.137),(1.12,.182,.139),(1.32,.232,.164),(1.44,.242,.15),(1.496,.212,.12),(1.536,.099,.098)])
band('quilt',1.516,.103,.101,.054);band('piping',1.564,.104,.102,.008)
for i in range(7):
 z=1.12+.043*i;w=min(.238,.184+(z-1.12)*.253);d=min(.165,.141+(z-1.12)*.125)
 band('quilt',z,w,d,.005)
for y in [-1,1]:
 for z,h,d,e in [(.9,1.09,.151,.139),(1.09,1.33,.139,.166),(1.33,1.46,.166,.148)]:
  tube('rim',(0,d*y,z),(0,e*y,h),.006)
band('rim',1.025,.195,.145,.036);band('piping',.899,.225,.173,.008)
node('Jacket',body)
loft('rim',[(1.446,.157,.142),(1.49,.164,.153),(1.6,.118,.128),(1.73,.116,.14),(1.826,.097,.116),(1.864,.053,.063),(1.87,.01,.01)],0,-.013)
bulb('plate',0,-.075,1.712,.109,.119,.149,24)
for i in range(-10,11):
 t=i/11;r=sqrt(1-t*t)
 for axis in (0,1):
  def pt(j):
   a=j*pi/14
   u,v=(t,r*sin(a)) if axis else (r*sin(a),t)
   return (.11*u,-.075-.121*r*cos(a),1.712+.15*v)
  for j in range(-6,6):tube('mesh',pt(j),pt(j+1),.00085,4)
for s in [-1,1]:
 tube('quilt',(s*.109,-.061,1.715),(s*.096,.078,1.733),.018)
tube('quilt',(-.095,.079,1.733),(.095,.079,1.733),.017)
band('piping',1.471,.164,.152,.01,0,-.013)
node('Mask',body)
for s,side in [(-1,'R'),(1,'L')]:
 x=s*.102
 leg=node('Thigh'+side,None,(x,0,.945))
 shin=node('Shin'+side,leg,(x,-.018,.52))
 loft('skin',[(.465,.058,.06),(.51,.064,.071),(.59,.069,.074),(.73,.09,.104),(.82,.094,.109)],x,-.012)
 loft('shorts',[(.616,.099,.109),(.627,.102,.11),(.79,.107,.128),(.87,.111,.14,-s*.026),(.947,.095,.123,-s*.023)],x)
 band('seam',.622,.103,.112,.014,x)
 tube('shirt',(x+s*.101,0,.64),(x+s*.107,0,.798),.006)
 node('Shorts'+side,leg)
 loft('skin',[(.078,.032,.04),(.16,.031,.039),(.23,.036,.047,0,.011),(.34,.056,.069,0,.019),(.404,.06,.073,0,.016),(.48,.05,.058,0,-.01),(.544,.061,.061,0,-.018)],x)
 node('Calf'+side,shin)
 loft('padded',[(.457,.066,.076,0,-.017),(.52,.079,.087,0,-.016),(.558,.078,.093),(.6,.098,.113),(.63,.097,.115),(.78,.117,.138),(.86,.119,.145,-s*.023),(.946,.104,.137,-s*.027)],x)
 band('quilt',.556,.088,.097,.02,x)
 tube('piping',(x+s*.099,0,.61),(x+s*.116,0,.791),.005)
 node('Breeches'+side,leg)
 loft('rim',[(.105,.043,.051),(.23,.043,.055,0,.01),(.36,.064,.079,0,.017),(.46,.065,.076,0,-.01),(.536,.068,.079,0,-.018)],x)
 node('Stocking'+side,shin)
 for z in [.424,.489]:band('quilt',z,.074,.09,.03,x,-.013)
 bulb('rim',x,-.094,.51,.084,.049,.107)
 bulb('plate',x,-.116,.514,.077,.038,.086)
 tube('piping',(x-.041,-.146,.496),(x+.041,-.146,.496),.004)
 node('Knee'+side,shin)
 band('sock',.09,.039,.049,.094,x);band('seam',.166,.04,.05,.008,x)
 node('Sock'+side,shin)
 loft('rubber',[(.002,.053,.138),(.013,.058,.144)],x,-.067)
 loft('sole',[(.013,.058,.144),(.035,.061,.146),(.045,.058,.142)],x,-.067)
 loft('seam',[(.041,.059,.142,0,-.067),(.067,.058,.136,0,-.064),(.085,.055,.094,0,-.025),(.124,.047,.061,0,.003)],x)
 for j in range(5):tube('sole',(x-.03,-.131+j*.017,.084+j*.008),(x+.03,-.131+j*.017,.084+j*.008),.003)
 tube('piping',(x+s*.056,-.103,.055),(x+s*.047,.01,.092),.006)
 node('Trainer'+side,shin,(x,0,.097))
 x=s*.252
 arm=node('Arm'+side,body,(s*.208,0,1.416))
 fore=node('Fore'+side,arm,(x,0,1.126))
 loft('skin',[(1.084,.04,.043),(1.122,.046,.048),(1.18,.05,.058,-s*.01),(1.29,.061,.071,-s*.026),(1.365,.061,.072,-s*.035)],x)
 loft('shirt',[(1.264,.073,.082,-s*.024),(1.38,.078,.092,-s*.04),(1.44,.069,.081,-s*.051),(1.478,.041,.057,-s*.065)],x)
 band('seam',1.265,.074,.083,.012,x-s*.024)
 node('Sleeve'+side,arm)
 loft('skin',[(.847,.029,.035,0,-.074),(.91,.033,.039,0,-.06),(1.023,.049,.057,0,-.025),(1.068,.05,.055,0,-.014),(1.126,.044,.047)],x)
 node('Forearm'+side,fore)
 loft('padded',[(1.074,.054,.059),(1.16,.065,.072,-s*.006),(1.34,.084,.093,-s*.026),(1.422,.089,.1,-s*.042),(1.484,.068,.078,-s*.063),(1.506,.036,.048,-s*.075)],x)
 band('quilt',1.312,.086,.096,.014,x-s*.024)
 node('UpperPad'+side,arm)
 loft('padded',[(.843,.045,.054,0,-.074),(.998,.061,.067,0,-.034),(1.06,.062,.073,0,-.018),(1.147,.056,.064)],x)
 node('LowerPad'+side,fore)
 bulb('rim',x+s*.031,.035,1.124,.069,.068,.087)
 bulb('plate',x+s*.047,.048,1.124,.061,.061,.077)
 band('rim',1.049,.069,.079,.031,x,-.021)
 node('Elbow'+side,fore)
 bulb('skin',x,-.088,.821,.034,.045,.068)
 for i in range(4):bulb('skin',x,-.124+i*.021,.77+.004*abs(i-1),.029,.012,.033,8)
 bulb('skin',x-s*.024,-.122,.804,.017,.021,.039)
 node('Hand'+side,fore)
 loft('rim',[(.831,.054,.065,0,-.074),(.858,.056,.064,0,-.074),(.952,.076,.086,0,-.051)],x)
 band('piping',.928,.075,.085,.008,x,-.056)
 bulb('rim',x,-.09,.795,.055,.073,.083)
 for i in range(3):bulb('plate',x+s*.019,-.096,.755+i*.036,.046,.072,.032)
 bulb('quilt',x-s*.039,-.14,.802,.028,.034,.055)
 node('Glove'+side,fore)
# Sword modeled upright around grip, then angled forward for transport.
loft('grip',[(-.21,.016,.013),(-.14,.014,.011),(.047,.017,.014),(.075,.019,.016)])
for i in range(27):band('rim',-.201+i*.01,.016,.013,.002)
loft('steel',[(-.26,.012,.012),(-.25,.022,.022),(-.223,.025,.025),(-.201,.016,.016)])
tube('steel',(-.125,0,.08),(.125,0,.08),.009,12)
for j in [-1,1]:bulb('edge',j*.123,0,.08,.008,.012,.012)
rings([[(-w,0,z),(0,-d,z),(w,0,z),(0,d,z)] for z,w,d in [(.084,.018,.006),(.154,.033,.005),(.168,.013,.004),(.44,.012,.003),(.99,.007,.002),(1.08,.005,.002)]],'edge')
tube('steel',(0,.003,1.058),(0,.003,1.08),.004)
sword=node('Feder',None,(0,0,0));sword.parent=b.data.objects['ForeR']
# local Blender coordinates relative to elbow
sword.location=(0,-.095,-.326);sword.rotation_euler.x=1.94
# Keep the starting outfit visible in Blender, all stages available for export.
for o in S.objects:
 if o.name.startswith(('Breeches','Stocking','Knee','Jacket','UpperPad','LowerPad','Elbow','Glove','Mask','Feder')):
  o.hide_set(True)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('source/Fencer.blend'))
b.ops.export_scene.gltf(filepath=os.path.abspath('Fencer.glb'),export_format='GLB',export_yup=True)
# Freestanding kit rail. Each pickup is one mesh with its own local origin.
b.context.view_layer.update()
pieces=[]
def copy_part(name,dx,dy,dz,flip=False):
 o=b.data.objects[name]
 for f in o.data.polygons:
  pts=[]
  for i in f.vertices:
   x,y,z=o.matrix_world @ o.data.vertices[i].co
   pts.append((dx+x,dy+(-y if flip else y),dz+(-z if flip else z)))
  emit(pts,[range(len(pts))],o.data.materials[f.material_index].name)
def finish(name,x):
 o=node(name,None,(x,0,0));pieces.append(o)
 return o
def bar(a,c,r=.018,m='steel'):tube(m,a,c,r,10)
for x in [-2.68,0,2.68]:
 bar((x,.2,.04),(x,.2,1.95),.034,'seam')
 bar((x,-.32,.04),(x,.4,.04),.037,'rim')
for z in [.18,1.91]:bar((-2.68,.2,z),(2.68,.2,z),.033,'seam')
for i,name in enumerate(['Pants','Knees','Gambeson','Elbows','Gloves','Headgear','Sword']):
 x=(i-3)*.76
 z=[1.54,1.27,1.65,1.27,1.32,1.41,1.59][i]
 bar((x,.2,1.92),(x,.2,z),.011)
 bar((x,.2,z),(x,0,z),.012)
 if i in (0,1,2,3,4):bar((x-.19,0,z),(x+.19,0,z),.012)
finish('Rail',0)
for i,name in enumerate(['Pants','Knees','Gambeson','Elbows','Gloves','Headgear','Sword']):
 x=(i-3)*.76
 for s,k in [(-1,'R'),(1,'L')]:
  if i==0:
   for part in ['Breeches','Stocking']:copy_part(part+k,x,0,.61)
  if i==1:copy_part('Knee'+k,x+.04*s,0,.76)
  if i==2:
   for part in ['UpperPad','LowerPad']:copy_part(part+k,x,0,.2)
  if i==3:copy_part('Elbow'+k,x-.15*s,0,.145)
  if i==4:copy_part('Glove'+k,x-.145*s,.065,.445)
 if i==2:copy_part('Jacket',x,0,.2)
 if i==5:copy_part('Mask',x,0,-.27)
 if i==6:
  sword.parent=None;sword.location=(0,0,0);sword.rotation_euler.x=0
  b.context.view_layer.update()
  copy_part('Feder',x,0,1.67,True)
 finish(name,x)
for o in list(S.objects):
 if o not in pieces:b.data.objects.remove(o,do_unlink=True)
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('source/GearRack.blend'))
b.ops.export_scene.gltf(filepath=os.path.abspath('GearRack.glb'),export_format='GLB',export_yup=True)
