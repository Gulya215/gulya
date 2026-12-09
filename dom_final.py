import bpy
import bmesh
import math
import random

# 1. Полная очистка сцены
bpy.ops.wm.read_factory_settings(use_empty=True)

scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = 100

def new_mat(name, rgba, rough=0.65):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Roughness"].default_value = rough
    return mat

# Цвета максимально близкие к Рисунку 21
mat_grass = new_mat("Grass", (0.06, 0.32, 0.04, 1.0), 0.75)
mat_path = new_mat("Path", (0.34, 0.14, 0.03, 1.0), 0.85)
mat_wall = new_mat("House_Wall", (0.76, 0.42, 0.43, 1.0), 0.75)
mat_roof = new_mat("House_Roof", (0.25, 0.27, 0.29, 1.0), 0.7)
mat_door = new_mat("House_Door", (0.34, 0.14, 0.03, 1.0), 0.7)
mat_window = new_mat("House_Window", (0.28, 0.30, 0.32, 1.0), 0.5)
mat_leaves = new_mat("Tree_Leaves", (0.25, 0.62, 0.15, 1.0), 0.65)
mat_trunk = new_mat("Tree_Trunk", (0.34, 0.14, 0.03, 1.0), 0.85)
mat_smoke = new_mat("Smoke", (0.92, 0.92, 0.94, 1.0), 0.9)

# 2. ЗЕМЛЯ С ХОЛМАМИ И ТРОПИНКОЙ
bpy.ops.mesh.primitive_cube_add(size=2.0, location=(0.0, 0.0, 0.0))
ground = bpy.context.active_object
ground.name = "Ground"
ground.scale = (10.0, 10.0, 1.2)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='DESELECT')
bpy.ops.mesh.select_mode(type='FACE')

bm = bmesh.from_edit_mesh(ground.data)
for f in bm.faces:
    f.select = (f.normal.z > 0.9)
top_edges = [e for e in bm.edges if any(f.select for f in e.link_faces)]
bmesh.ops.subdivide_edges(bm, edges=top_edges, cuts=18, use_grid_fill=True)

for v in bm.verts:
    if v.co.z > 0.6:
        dist_house = math.hypot(v.co.x, v.co.y - 2.6)
        hill = (math.sin(v.co.x * 0.4) * math.cos(v.co.y * 0.4) + 0.45) * 0.95
        if dist_house < 4.5:
            hill *= 0.1
        v.co.z += hill

bmesh.update_edit_mesh(ground.data)
bpy.ops.object.mode_set(mode='OBJECT')

ground.data.materials.append(mat_grass)
bpy.ops.object.shade_smooth()

# Тропинка от переднего края до входа в дом
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-0.3, -3.6, 1.25))
path = bpy.context.active_object
path.name = "Path"
path.scale = (3.1, 6.8, 0.14)
path.rotation_euler = (0.0, 0.0, math.radians(4.0))
path.data.materials.append(mat_path)

# 3. ДОМ (стены, двускатная крыша, дверь, окно, дымоход)
bpy.ops.mesh.primitive_cube_add(size=4.6, location=(0.0, 2.8, 3.5))
house = bpy.context.active_object
house.name = "House"
house.data.materials.append(mat_wall)

bpy.ops.object.mode_set(mode='EDIT')
bm = bmesh.from_edit_mesh(house.data)
bm.faces.ensure_lookup_table()
top_f = [f for f in bm.faces if f.normal.z > 0.9][0]
x_edges = [e for e in top_f.edges if abs(e.verts[0].co.x - e.verts[1].co.x) > 0.1]
sub = bmesh.ops.subdivide_edges(bm, edges=x_edges, cuts=1, use_grid_fill=True)
for g in sub["geom_inner"]:
    if isinstance(g, bmesh.types.BMVert):
        g.co.z += 2.2
bmesh.update_edit_mesh(house.data)
bpy.ops.object.mode_set(mode='OBJECT')

# Двускатная крыша
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 2.8, 6.8))
roof = bpy.context.active_object
roof.name = "Roof"
roof.scale = (4.72, 4.72, 2.25)
roof.data.materials.append(mat_roof)

bpy.ops.object.mode_set(mode='EDIT')
bm = bmesh.from_edit_mesh(roof.data)
for v in bm.verts:
    if v.co.z > 0 and abs(v.co.x) > 0.1:
        v.co.z = 0.0
bmesh.update_edit_mesh(roof.data)
bpy.ops.object.mode_set(mode='OBJECT')

# Дверь на передней стене
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-0.2, 0.45, 2.35))
door = bpy.context.active_object
door.name = "Door"
door.scale = (1.25, 0.2, 2.2)
door.data.materials.append(mat_door)

# Окно на правой стене
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(2.35, 2.8, 3.6))
win = bpy.context.active_object
win.name = "Window"
win.scale = (0.2, 1.5, 1.5)
win.data.materials.append(mat_window)

# Дымоход с ободком
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(1.1, 2.8, 7.1))
chimney = bpy.context.active_object
chimney.name = "Chimney"
chimney.scale = (0.95, 1.35, 2.0)
chimney.data.materials.append(mat_roof)

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(1.1, 2.8, 8.2))
cap = bpy.context.active_object
cap.name = "Chimney_Cap"
cap.scale = (1.3, 1.7, 0.35)
cap.data.materials.append(mat_roof)

# 4. ЕЛОЧКИ ВОКРУГ ДОМА (как на Рисунке 21)
def make_tree(i, x, y, z, s=1.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(x, y, z + 0.75 * s))
    trunk = bpy.context.active_object
    trunk.name = f"Tree_{i}_Trunk"
    trunk.scale = (0.48 * s, 0.48 * s, 1.5 * s)
    trunk.data.materials.append(mat_trunk)

    for t in range(3):
        bpy.ops.mesh.primitive_cone_add(
            vertices=36,
            radius1=(1.65 - t * 0.25) * s,
            radius2=0.0,
            depth=(2.25 - t * 0.2) * s,
            location=(x, y, z + (2.15 + t * 1.15) * s)
        )
        cone = bpy.context.active_object
        cone.name = f"Tree_{i}_Cone_{t}"
        cone.data.materials.append(mat_leaves)
        bpy.ops.object.shade_smooth()

trees = [
    (-6.8, -2.5, 1.15, 1.05),
    (-4.4, 0.2, 1.25, 1.0),
    (-6.2, 3.2, 1.3, 1.05),
    (-4.2, 5.8, 1.2, 1.0),
    (2.6, -2.2, 1.15, 1.0),
    (5.8, -1.8, 1.2, 1.05),
    (4.6, 1.8, 1.25, 1.0),
    (5.8, 5.2, 1.25, 1.05),
]
for idx, (x, y, z, s) in enumerate(trees, start=1):
    make_tree(idx, x, y, z, s)

# 5. АНИМАЦИЯ ДЫМА (1 - 100 КАДР)
base_pos = (1.1, 2.8, 8.45)
for i in range(5):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.32, location=base_pos)
    sp = bpy.context.active_object
    sp.name = f"Smoke_{i+1}"
    sp.data.materials.append(mat_smoke)
    bpy.ops.object.shade_smooth()

    f1 = 1 + i * 12
    f2 = min(80, f1 + 50)
    f3 = 100

    sp.location = (base_pos[0] + random.uniform(-0.15, 0.15), base_pos[1] + random.uniform(-0.2, 0.2), base_pos[2])
    sp.scale = (0.35, 0.35, 0.35)
    sp.keyframe_insert(data_path="location", frame=f1)
    sp.keyframe_insert(data_path="scale", frame=f1)

    sp.location = (base_pos[0] + random.uniform(0.3, 1.1), base_pos[1] + random.uniform(-0.5, 0.5), base_pos[2] + 3.5 + i * 0.3)
    sp.scale = (1.1, 1.1, 1.1)
    sp.keyframe_insert(data_path="location", frame=f2)
    sp.keyframe_insert(data_path="scale", frame=f2)

    sp.location = (base_pos[0] + random.uniform(0.6, 1.6), base_pos[1] + random.uniform(-0.7, 0.7), base_pos[2] + 5.0 + i * 0.4)
    sp.scale = (0.0, 0.0, 0.0)
    sp.keyframe_insert(data_path="location", frame=f3)
    sp.keyframe_insert(data_path="scale", frame=f3)

# 6. ФОН, СВЕТ И КАМЕРА КАК НА РИСУНКЕ 21
if scene.world and scene.world.use_nodes:
    bg = scene.world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.18, 0.18, 0.18, 1.0)
        bg.inputs["Strength"].default_value = 0.8

bpy.ops.object.light_add(type='SUN', location=(8.0, -8.0, 15.0))
sun = bpy.context.active_object
sun.data.energy = 3.2
sun.rotation_euler = (math.radians(45), math.radians(15), math.radians(35))

bpy.ops.object.camera_add(location=(-10.5, -17.5, 12.5))
cam = bpy.context.active_object
cam.rotation_euler = (math.radians(60), 0.0, math.radians(-28))
scene.camera = cam

for area in bpy.context.screen.areas:
    if area.type == 'VIEW_3D':
        for space in area.spaces:
            if space.type == 'VIEW_3D':
                space.shading.type = 'MATERIAL'
