# Blender offline render: original concept visualization, not a photograph.
import bpy, math, sys, random
from mathutils import Vector, noise
from pathlib import Path
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=True
s.render.resolution_x=1440;s.render.resolution_y=2560;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath=str(out/'terrain.png')
s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.42,.19,.075,1);bg.inputs[1].default_value=.65
s.view_settings.view_transform='AgX'
def mat(name,c):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True;return m
rock=mat('Weathered basalt',(.22,.105,.055));n=rock.node_tree.nodes;l=rock.node_tree.links;p=n.get('Principled BSDF');p.inputs['Roughness'].default_value=.92
tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=5;tex.inputs['Detail'].default_value=5;tex.inputs['Roughness'].default_value=.72
r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.2;r.color_ramp.elements[0].color=(.055,.028,.018,1);r.color_ramp.elements[1].position=.82;r.color_ramp.elements[1].color=(.48,.26,.115,1)
l.new(tex.outputs['Fac'],r.inputs[0]);l.new(r.outputs[0],p.inputs['Base Color'])
b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.55;b.inputs['Distance'].default_value=.18;l.new(tex.outputs['Fac'],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal'])
# Broad volcanic plains and distant hills. Layered noise, deterministic.
N=220; extent=210; verts=[]; faces=[]
for j in range(N+1):
 y=(j/N-.22)*extent
 for i in range(N+1):
  x=(i/N-.5)*extent
  h=noise.fractal(Vector((x*.045,y*.045,4.7)),1.0,2.1,5)*2.1
  h+=noise.noise_vector(Vector((x*.014,y*.014,7.2)))[0]*5.5
  h+=max(0,(y-25)/80)*noise.fractal(Vector((x*.021,y*.018,11.4)),1,2.0,3)*14
  verts.append((x,y,h))
for j in range(N):
 for i in range(N):
  a=j*(N+1)+i;faces.append((a,a+1,a+N+2,a+N+1))
mesh=bpy.data.meshes.new('Terrain');mesh.from_pydata(verts,[],faces);mesh.update();ob=bpy.data.objects.new('Terrain',mesh);s.collection.objects.link(ob);ob.data.materials.append(rock)
for f in mesh.polygons:f.use_smooth=True
random.seed(81)
for i in range(75):
 x=random.uniform(-25,25);y=random.uniform(-1,37);q=random.uniform(.09,.75)
 h=noise.fractal(Vector((x*.045,y*.045,4.7)),1.0,2.1,5)*2.1+noise.noise_vector(Vector((x*.014,y*.014,7.2)))[0]*5.5
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=q,location=(x,y,h+.12*q));o=bpy.context.object;o.scale=(random.uniform(.9,1.8),random.uniform(.7,1.4),random.uniform(.4,.8));o.rotation_euler=(random.random(),random.random(),random.random());o.data.materials.append(rock)
bpy.ops.object.light_add(type='AREA',location=(-24,-5,35));light=bpy.context.object;light.data.energy=4300;light.data.color=(1,.65,.36);light.data.shape='DISK';light.data.size=38;light.rotation_euler=(Vector((0,20,0))-light.location).to_track_quat('-Z','Y').to_euler()
# Diffuse atmospheric illumination; no invented exposed solar disk.
bpy.ops.object.camera_add(location=(0,-6,3.8));cam=bpy.context.object;cam.rotation_euler=(Vector((0,43,4.5))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=25;s.camera=cam
# Mist pass blended into a warm sky, avoids expensive volume render.
s.view_layers[0].use_pass_mist=True;s.world.mist_settings.start=9;s.world.mist_settings.depth=100;s.world.mist_settings.falloff='QUADRATIC'
if bpy.app.version >= (5,0,0):
 tree=bpy.data.node_groups.new('Venus atmosphere','CompositorNodeTree')
 s.compositing_node_group=tree
 tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
 rl=tree.nodes.new('CompositorNodeRLayers')
 mix=tree.nodes.new('ShaderNodeMix');mix.data_type='RGBA';mix.blend_type='MIX'
 mix.inputs[7].default_value=(.46,.21,.085,1)
 tree.links.new(rl.outputs['Mist'],mix.inputs[0])
 tree.links.new(rl.outputs['Image'],mix.inputs[6])
 comp=tree.nodes.new('NodeGroupOutput')
 tree.links.new(mix.outputs[2],comp.inputs['Image'])
else:
 s.use_nodes=True;tree=s.node_tree;tree.nodes.clear()
 rl=tree.nodes.new('CompositorNodeRLayers')
 mix=tree.nodes.new('CompositorNodeMixRGB');mix.blend_type='MIX'
 mix.inputs[2].default_value=(.46,.21,.085,1)
 tree.links.new(rl.outputs['Mist'],mix.inputs[0])
 tree.links.new(rl.outputs['Image'],mix.inputs[1])
 comp=tree.nodes.new('CompositorNodeComposite');tree.links.new(mix.outputs[0],comp.inputs[0])
bpy.ops.wm.save_as_mainfile(filepath=str(out/'terrain.blend'));bpy.ops.render.render(write_still=True)
