# Estrelas douradas soltas (Blender/Cycles, bpy==4.5.18) -> estrela-1.png, -2, -3 com fundo transparente
import bpy, math, os
from mathutils import Vector
A=os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; C=sc.collection
m=bpy.data.materials.new('o'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
b.inputs['Base Color'].default_value=(.74,.54,.29,1); b.inputs['Metallic'].default_value=.85; b.inputs['Roughness'].default_value=.38
v=[(0,0,.42),(0,0,-.42)]+[((1 if i%2==0 else .45)*math.sin(i*math.pi/5),(1 if i%2==0 else .45)*math.cos(i*math.pi/5),0) for i in range(10)]
f=[(0,2+(i+1)%10,2+i) for i in range(10)]+[(1,2+i,2+(i+1)%10) for i in range(10)]
me=bpy.data.meshes.new('e'); me.from_pydata(v,[],f); me.materials.append(m); e=bpy.data.objects.new('e',me); C.objects.link(e)
bv=e.modifiers.new('b','BEVEL'); bv.width=.02; bv.segments=3
for loc,t,en in (((-4,5,5),3,210),((5,1,4),4,130),((0,-5,4),4,110)):
    l=bpy.data.lights.new('l','AREA'); l.size=t; l.energy=en; l.color=(1,.97,.92); o=bpy.data.objects.new('l',l); C.objects.link(o)
    o.location=loc; o.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler()
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,.95,.87,1); w.node_tree.nodes['Background'].inputs[1].default_value=.7
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=2.3; o=bpy.data.objects.new('c',c); o.location=(0,0,8); C.objects.link(o); sc.camera=o
sc.render.engine='CYCLES'; sc.cycles.samples=48; sc.cycles.use_denoising=True; sc.render.film_transparent=True
sc.view_settings.view_transform='Standard'; sc.render.resolution_x=sc.render.resolution_y=480
for i,r in enumerate(((.35,-.3,.3),(-.3,.4,-.25),(.2,.45,.6)),1):
    e.rotation_euler=r; sc.render.filepath=os.path.join(A,f'estrela-{i}.png'); bpy.ops.render.render(write_still=True)
