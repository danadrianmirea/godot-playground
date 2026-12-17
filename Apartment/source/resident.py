"""Run with blender -b -P source/resident.py"""
from mathutils import Vector
import bpy as b, os, math
from mathutils import Matrix
from math import sin,cos,pi,radians
os.chdir(os.path.dirname(os.path.abspath(__file__)))
b.ops.wm.read_factory_settings(use_empty=True)
scene=b.context.scene
scene.render.fps=30
palette={}
for key,color in dict(skin='bf7857',hair='302338',curl='483047',ink='201a29',cream='fff1cc',pants='30445b',denim='415973',coat='d95a36',rib='ac3829',trim='ffba52',shoe='207878',lip='883e39').items():
    mat=b.data.materials.new(key)
    mat.diffuse_color=(*(pow(int(color[i:i+2],16)/255,2.2) for i in (0,2,4)),1)
    mat.use_nodes=True
    shader=mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs[0].default_value=mat.diffuse_color
    shader.inputs['Roughness'].default_value=.78
    palette[key]=mat
b.ops.object.armature_add(enter_editmode=True)
rig=b.context.object
rig.name='Resident'
bones=rig.data.edit_bones
bones.remove(bones[0])
def joint(name,parent,x,z):
    bone=bones.new(name)
    bone.head=(x,0,z)
    bone.tail=(x,0,z+.1)
    if parent: bone.parent=bones[parent]
joint('Hips',None,0,.92)
joint('Spine','Hips',0,1.02)
joint('Head','Spine',0,1.46)
for s in (-1,1):
    side='L' if s>0 else 'R'
    joint('Thigh'+side,'Hips',s*.105,.92)
    joint('Shin'+side,'Thigh'+side,s*.105,.5)
    joint('Foot'+side,'Shin'+side,s*.105,.095)
    joint('Arm'+side,'Spine',s*.235,1.355)
    joint('Wrist'+side,'Arm'+side,s*.235,1.075)
b.ops.object.mode_set(mode='OBJECT')
pieces=[]
def oval(color,x,y,z,w,d,h,tilt=0):
    b.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=.5)
    o=b.context.object
    o.location=x,y,z
    o.scale=w,d,h
    o.rotation_euler.x=radians(tilt)
    o.data.materials.append(palette[color])
    for p in o.data.polygons:p.use_smooth=True
    o.vertex_groups.new(name=part).add(list(range(len(o.data.vertices))),1,'REPLACE')
    pieces.append(o)
part='Hips'
oval('pants',0,0,.92,.405,.326,.276)
part='Spine'
oval('coat',0,0,1.19,.46,.344,.56)
oval('rib',0,0,1,.42,.31,.116)
oval('coat',0,-.014,1.045,.445,.325,.18)
oval('rib',0,.106,1.36,.404,.22,.26,30)
oval('coat',0,.122,1.39,.42,.226,.217,32)
oval('trim',0,0,1.434,.33,.31,.084)
oval('skin',0,0,1.48,.154,.15,.19)
part='Head'
oval('skin',0,-.02,1.625,.332,.32,.382)
oval('hair',0,.028,1.69,.374,.358,.355)
oval('hair',0,.158,1.775,.215,.208,.213)
oval('curl',0,.184,1.816,.175,.157,.15)
oval('skin',0,-.18,1.602,.047,.044,.043)
oval('lip',0,-.163,1.552,.068,.015,.013)
for s in (-1,1):
    part='Head'
    oval('skin',s*.165,0,1.604,.052,.054,.083)
    oval('trim',s*.17,-.017,1.574,.029,.03,.03)
    oval('ink',s*.062,-.169,1.635,.028,.021,.043)
    oval('cream',s*.059,-.18,1.642,.009,.006,.011)
    oval('hair',s*.065,-.16,1.68,.065,.021,.016)
    oval('hair',s*.145,-.079,1.707,.072,.126,.184)
    oval('curl',s*.079,-.108,1.779,.206,.145,.145)
    part='Spine'
    oval('cream',s*.046,-.158,1.335,.012,.022,.154,-20)
    side='L' if s>0 else 'R'
    x=s*.105
    part='Thigh'+side
    oval('pants',x,0,.731,.204,.233,.572)
    part='Shin'+side
    oval('pants',x,0,.475,.165,.178,.176)
    oval('denim',x,.006,.313,.163,.182,.474)
    oval('pants',x,0,.146,.151,.157,.106)
    part='Foot'+side
    oval('shoe',x,-.053,.086,.173,.307,.157)
    oval('cream',x,-.056,.035,.18,.324,.07)
    oval('cream',x,-.102,.15,.118,.068,.024,12)
    x=s*.235
    part='Arm'+side
    oval('coat',x,0,1.237,.176,.196,.411)
    oval('trim',x,0,1.203,.176,.195,.063)
    part='Wrist'+side
    oval('coat',x,0,.98,.158,.17,.34)
    oval('rib',x,0,.853,.141,.15,.095)
    oval('skin',x,0,.757,.107,.136,.19)
    oval('skin',x-s*.034,-.056,.78,.06,.062,.105)
b.ops.object.select_all(action='DESELECT')
for o in pieces:o.select_set(True)
b.context.view_layer.objects.active=pieces[0]
b.ops.object.join()
mesh=b.context.object
mesh.name='Rowan'
b.ops.object.transform_apply(location=True,rotation=True,scale=True)
mesh.parent=rig
mesh.modifiers.new('Skin','ARMATURE').object=rig
rig.animation_data_create()
def pose(name,pitch=0,twist=0,lift=0,spread=0):
    p=rig.pose.bones[name]
    basis=p.bone.matrix_local.to_3x3()
    rot=Matrix.Rotation(radians(twist),3,'Z') @ Matrix.Rotation(radians(pitch),3,'X') @ Matrix.Rotation(radians(spread),3,'Y')
    p.rotation_quaternion=(basis.inverted() @ rot @ basis).to_quaternion()
    p.location=basis.inverted() @ Vector((0,0,lift))
    for prop in ['location','rotation_quaternion']:p.keyframe_insert(prop,frame=frame)
for clip,length in [('Idle',72),('Walk',32),('Run',22),('Sit',60)]:
    action=b.data.actions.new(clip)
    action.use_fake_user=True
    rig.animation_data.action=action
    run=clip=='Run'
    sit=clip=='Sit'
    moving=clip in ('Run','Walk')
    for frame in range(1,length+2):
        t=2*pi*(frame-1)/length
        swing=cos(t) if moving else 0
        bounce=(.069 if run else .03)*sin(t)**2 if moving else .005*sin(t)
        pose('Hips',0,0,-.315 if sit else bounce-(.039 if moving else 0))
        pose('Spine',(-13 if run else -3)+sin(t),6*swing)
        pose('Head',8 if run else 2,-5*swing)
        for side,s in [('L',1),('R',-1)]:
            v=s*swing
            bend=(85 if run else 49)*max(0,-s*sin(t))**2 if moving else 0
            thigh=-90 if sit else -(45 if run else 27)*v-bend*.42
            knee=90 if sit else bend
            pose('Thigh'+side,thigh)
            pose('Shin'+side,knee)
            pose('Foot'+side,-thigh-knee*.75)
            pose('Arm'+side,-21 if sit else (45 if run else 25)*v+(29 if run else 6),0,0,-s*5)
            pose('Wrist'+side,-53 if sit else (-78 if run else -12))
rig.animation_data.action=b.data.actions['Idle']
scene.frame_end=73
scene.frame_set(1)
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Resident.blend'))
b.ops.export_scene.gltf(filepath='../Resident.glb',export_animation_mode='ACTIONS',export_frame_range=False)
