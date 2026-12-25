import bpy,sys,math
from mathutils import Vector as V
O,S=sys.argv[-2:]
def shot(name,items,cam,look,lens=35,res=(1100,700),floor=True):
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
    for f,loc in items:
        b=set(sc.objects);bpy.ops.import_scene.fbx(filepath=f'{O}/{f}.fbx')
        for o in set(sc.objects)-b:
            if not o.parent:o.location+=V(loc)
    if floor:
        bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.01));m=bpy.data.materials.new('f');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.06,.07,.09,1);bpy.context.object.data.materials.append(m)
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.42,.6,1);w.node_tree.nodes['Background'].inputs[1].default_value=.9
    l=bpy.data.lights.new('s','SUN');l.energy=4;l.angle=.05;l.color=(1,.95,.88);o=bpy.data.objects.new('s',l);o.rotation_euler=(math.radians(50),0,math.radians(-38));sc.collection.objects.link(o)
    c=bpy.data.cameras.new('c');c.lens=lens;k=bpy.data.objects.new('c',c);k.location=cam;k.rotation_euler=(V(look)-V(cam)).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(k);sc.camera=k
    sc.render.engine='BLENDER_EEVEE';sc.render.resolution_x,sc.render.resolution_y=res;sc.view_settings.view_transform='Standard';sc.eevee.taa_render_samples=24
    sc.render.filepath=f'{S}/{name}.png';bpy.ops.render.render(write_still=True)
T=['Rounded','Square','Cross','Obelisk','Broken','Leaning']
shot('v_tombs',[('Tombstone_'+t,((i-2.5)*1.5,0,0)) for i,t in enumerate(T)],(1,-8,2.6),(0,0,.8),40)
P=['Straight','Corner','TJunction','Crossing','End']
shot('v_pave',[('Pavement_'+t,((i-2)*2.4,0,0)) for i,t in enumerate(P)]+[('Ground_Uneven',(-5,8,0)),('Ground_Flat',(5,8,0))],(0,-8,7),(0,2.5,0),32)
shot('v_yard',[('Gate',(0,0,0)),('Fence_Panel',(2,0,0)),('Fence_Pillar',(6,0,0)),('DeadTree_A',(-4.5,1,0)),('DeadTree_B',(8.5,1,0)),('Grave_Mound',(4,-2.5,0))],(1,-13,3),(1.5,0,2),32)
shot('v_church',[('Church',(0,0,0))],(13,-20,5),(0,-1,5.6),32,(900,900))
shot('v_church_back',[('Church',(0,0,0))],(-14,18,9),(0,0,4.5),32,(900,900))
shot('v_inside',[('Church',(0,0,0))],(0,-3.2,2),(0,8,3.4),20)
shot('v_top',[('Graveyard',(0,0,0))],(20,-38,30),(0,-1,0),35,(1300,900),False)
shot('v_eye',[('Graveyard',(0,0,0))],(1.4,-20.5,1.8),(-.5,0,3.6),24,(1300,800),False)
