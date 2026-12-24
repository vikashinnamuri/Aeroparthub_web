"""Six original application scenes, built and rendered from code. Scene units are metres.

    python tools/blender/render_industries.py [name ...]

They are illustrations of applications, not photographs of any AeroPartHub deployment.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Matrix, Vector, noise

import kit
import parts
from kit import B, box, cyl, empty, lathe, mat, mesh, plate, rounded_rect, circle, tube

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../.build/renders")
os.makedirs(OUT, exist_ok=True)
W, H = 1600, 1000


# ------------------------------------------------------------------ shared
def setup(samples=40):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 5
    scene.render.resolution_x, scene.render.resolution_y = W, H
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"


def sky(horizon, zenith, strength=1.0):
    world = bpy.data.worlds.new("sky")
    bpy.context.scene.world = world
    world.use_nodes = True
    t = world.node_tree
    coord = t.nodes.new("ShaderNodeTexCoord")
    sep = t.nodes.new("ShaderNodeSeparateXYZ")
    ramp = t.nodes.new("ShaderNodeValToRGB")
    clouds = t.nodes.new("ShaderNodeTexNoise")
    stretch = t.nodes.new("ShaderNodeMapping")
    mix = t.nodes.new("ShaderNodeMix")
    soft = t.nodes.new("ShaderNodeMapRange")
    mix.data_type = "RGBA"
    t.links.new(coord.outputs["Generated"], sep.inputs[0])
    t.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, kit.srgb(horizon)
    e[1].position, e[1].color = 0.45, kit.srgb(zenith)
    stretch.inputs["Scale"].default_value = (1.0, 1.0, 3.5)
    t.links.new(coord.outputs["Generated"], stretch.inputs["Vector"])
    t.links.new(stretch.outputs[0], clouds.inputs["Vector"])
    clouds.inputs["Scale"].default_value = 2.2
    clouds.inputs["Detail"].default_value = 9
    clouds.inputs["Roughness"].default_value = 0.62
    soft.inputs["From Min"].default_value, soft.inputs["From Max"].default_value = 0.5, 0.75
    t.links.new(clouds.outputs["Fac"], soft.inputs["Value"])
    t.links.new(soft.outputs[0], mix.inputs["Factor"])
    t.links.new(ramp.outputs["Color"], mix.inputs[6])
    mix.inputs[7].default_value = kit.srgb("#ffffff")
    bg = t.nodes["Background"]
    t.links.new(mix.outputs[2], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength


def interior(colour="#c9d2e6", strength=0.35):
    world = bpy.data.worlds.new("room")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = kit.srgb(colour)
    bg.inputs["Strength"].default_value = strength


def sun(direction, energy=3.5, colour="#fff2dc", angle=2.0):
    data = bpy.data.lights.new("sun", "SUN")
    data.energy, data.angle = energy, math.radians(angle)
    data.color = kit.srgb(colour)[:3]
    o = bpy.data.objects.new("sun", data)
    bpy.context.collection.objects.link(o)
    o.rotation_euler = (-B(direction)).to_track_quat("-Z", "Y").to_euler()


def area(at, energy, size, colour="#ffffff", target=None):
    data = bpy.data.lights.new("area", "AREA")
    data.energy, data.size = energy, size
    data.color = kit.srgb(colour)[:3]
    o = bpy.data.objects.new("area", data)
    bpy.context.collection.objects.link(o)
    o.location = B(at)
    t = Vector(target) if target else Vector((at[0], 0, at[2]))
    o.rotation_euler = (B(t) - o.location).to_track_quat("-Z", "Y").to_euler()


def camera(at, target, lens=45, focus=None, fstop=2.8):
    data = bpy.data.cameras.new("cam")
    data.lens = lens
    if focus is not None:
        data.dof.use_dof = True
        data.dof.focus_distance = (Vector(focus) - Vector(at)).length
        data.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new("cam", data)
    bpy.context.collection.objects.link(cam)
    cam.location = B(at)
    cam.rotation_euler = (B(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam


def aircraft(at, yaw=0.0, tilt=0.0, scale=0.11, camera_gimbal=True):
    """The same aircraft the website assembles, placed in a scene."""
    group = empty("aircraft")
    roots = parts.drone()
    pack = parts.battery()
    pack.rotation_euler = (math.radians(-90), 0, 0)
    pack.location = B((0, parts.BATTERY_MOUNT_Y, 0))
    for c in pack.children:
        if c.name.startswith("batt_strap"):
            c.scale = (1, 1, 0.16)
        if c.name.startswith("batt_lead_show"):
            for o in [c, *c.children_recursive]:
                o.hide_render = True
    for r in roots + [pack]:
        r.parent = group
    group.location = B(at)
    group.scale = (scale,) * 3
    group.rotation_euler = (tilt, 0, yaw)
    return group


def instance(source, at, scale=1.0, yaw=0.0):
    o = bpy.data.objects.new(source.name, source.data)
    bpy.context.collection.objects.link(o)
    o.location = B(at)
    o.scale = (scale,) * 3
    o.rotation_euler = (0, 0, yaw)
    return o


def heightfield(name, size, n, height, material, centre=(0, 0)):
    cx, cz = centre
    verts, faces = [], []
    for j in range(n + 1):
        for i in range(n + 1):
            x, z = cx - size / 2 + size * i / n, cz - size / 2 + size * j / n
            verts.append((x, height(x, z), z))
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i
            faces.append([a, a + 1, a + n + 2, a + n + 1])
    return mesh(name, verts, faces, material, sharp=60)


def fbm(x, z, scale, octaves=5):
    return noise.fractal(Vector((x * scale, z * scale, 0.37)), 0.9, 2.1, octaves)


def blob(name, material, r=1.0, rough=0.35, sub=3):
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    for v in bm.verts:
        v.co *= 1 + rough * noise.noise(v.co * 2.3 / r)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(material)
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    return o


def hide_source(o):
    o.location = B((0, -500, 0))


def render(name):
    bpy.context.scene.render.filepath = os.path.join(OUT, f"ind-{name}.png")
    bpy.ops.render.render(write_still=True)


# ------------------------------------------------------------------ 1. agriculture
def agriculture():
    random.seed(3)
    sky("#f3e4c8", "#6d9bd9", 1.0)
    sun((-0.7, 0.42, 0.35), 4.2, "#ffe2b0", 1.0)
    soil = mat("soil", "#6b4a2e", rough=0.95)
    ground = lambda x, z: 1.6 * fbm(x, z, 0.012, 3) * min(1, max(0, (-z - 25) / 60))
    heightfield("ground", 420, 140, ground, soil, centre=(0, -150))

    greens = ["#4f7d25", "#6a9a2c", "#86ad35"]
    plants = []
    for k, g in enumerate(greens):
        leaf = mat(f"leaf{k}", g, rough=0.6)
        verts, faces = [], []
        for i in range(11):
            a = i / 11 * math.tau + random.random()
            lean, h, w = 0.12 + random.random() * 0.22, 0.28 + random.random() * 0.22, 0.035
            d = Vector((math.cos(a), 0, math.sin(a)))
            s = Vector((-d.z, 0, d.x))
            base = len(verts)
            mid = d * (lean * 0.45) + Vector((0, h * 0.8, 0))
            tip = d * lean * 1.4 + Vector((0, h, 0))
            verts += [tuple(s * w * 0.4), tuple(-s * w * 0.4), tuple(mid - s * w), tuple(mid + s * w), tuple(tip)]
            faces += [[base, base + 1, base + 2, base + 3], [base + 3, base + 2, base + 4]]
        o = mesh(f"plant{k}", verts, faces, leaf, flat=True)
        hide_source(o)
        plants.append(o)
    z = 6.0
    while z > -95:
        step = 0.3 if z > -25 else 0.75
        for row in range(-44, 45):
            x = row * 0.85
            if abs(x) > 12 - z * 0.75:
                continue
            instance(random.choice(plants), (x + random.uniform(-0.05, 0.05), ground(x, z), z + random.uniform(-0.1, 0.1)),
                     random.uniform(0.75, 1.15) * (1 if z > -25 else 1.35), random.random() * 6.3)
        z -= step

    tree = blob("tree", mat("tree", "#35561f", rough=0.9), 2.4, 0.5)
    hide_source(tree)
    for i in range(150):
        x = random.uniform(-150, 150)
        zz = -105 - random.random() * 30 - 8 * math.sin(x * 0.05)
        instance(tree, (x, ground(x, zz) + 1.4, zz), random.uniform(0.6, 1.5), random.random() * 6)

    at = (1.25, 2.15, -1.2)
    a = aircraft(at, yaw=math.radians(-24), tilt=math.radians(6), scale=0.15)
    tank = mat("tank", "#e9edf4", rough=0.3, coat=0.4)
    lathe("tank", [(0.001, -0.2), (0.14, -0.19), (0.2, -0.1), (0.2, 0.08), (0.12, 0.15), (0.001, 0.16)],
          (at[0], at[1] - 0.24, at[2]), tank)
    cyl("tank_band", 0.204, 0.035, (at[0], at[1] - 0.27, at[2]), mat("band", "#075cea", rough=0.3, metal=0.5))
    drop = blob("drop", mat("mist", "#ffffff", rough=0.2, emission=("#ffffff", 0.35), alpha=0.45), 0.006, 0, 1)
    hide_source(drop)
    for nx in (-0.62, 0.62):
        nozzle = (at[0] + nx * math.cos(math.radians(24)), at[1] - 0.32, at[2] + nx * math.sin(math.radians(24)))
        tube("boom", [(at[0], at[1] - 0.3, at[2]), nozzle], 0.014, mat("boom", "#20232b", rough=0.4), samples=4)
        for i in range(2600):
            t = random.random() ** 0.8
            spread = 0.05 + t * 0.5
            p = (nozzle[0] + random.gauss(0, spread * 0.4) - t * 0.15, nozzle[1] - t * 1.6,
                 nozzle[2] + random.gauss(0, spread * 0.4) - t * 0.2)
            instance(drop, p, random.uniform(0.5, 1.6) * (1 - t * 0.4))
    camera((-0.7, 2.35, 3.6), (0.15, 1.55, -2.0), lens=38, focus=at, fstop=1.6)


# ------------------------------------------------------------------ 2. inspection
def turbine(at, scale, phase, yaw):
    white = mat("turbine", "#e7eaf0", rough=0.35)
    x, y, z = at
    hub_h = 40 * scale
    lathe("tower", [(1.5 * scale, 0), (0.85 * scale, hub_h)], at, white, seg=32)
    R = Matrix.Rotation(yaw, 3, "Y")
    fwd = R @ Vector((0, 0, 1))
    top = Vector((x, y + hub_h + 0.5 * scale, z))
    box("nacelle", (2.0 * scale, 1.9 * scale, 4.6 * scale), tuple(top - fwd * 0.6 * scale), white, radius=0.7 * scale,
        rot=R)
    hub = top + fwd * 2.2 * scale
    lathe("spinner", [(0.95 * scale, 0), (0.75 * scale, 0.7 * scale), (0.001, 1.3 * scale)], tuple(hub - fwd * 0.3 * scale),
          white, axis=tuple(fwd), seg=24)
    side = R @ Vector((1, 0, 0))
    up = Vector((0, 1, 0))
    for k in range(3):
        a = phase + k * math.tau / 3
        d = side * math.cos(a) + up * math.sin(a)
        t = fwd.cross(d)
        verts, faces = [], []
        N, M = 24, 12
        for i in range(N + 1):
            f = i / N
            r = (0.8 + 20 * f) * scale
            chord = (0.9 + 1.9 * math.sin(min(1, f * 2.6) * math.pi / 2) * (1 - f) ** 0.8) * scale
            if f > 0.96:
                chord *= 0.4
            thick = chord * (0.5 - 0.42 * min(1, f * 3))
            for m in range(M):
                an = m / M * math.tau
                p = hub + d * r + t * (math.cos(an) * chord / 2) + fwd * (math.sin(an) * thick / 2)
                verts.append(tuple(p))
        for i in range(N):
            for m in range(M):
                q, w = i * M + m, i * M + (m + 1) % M
                faces.append([q, w, w + M, q + M])
        faces.append([N * M + m for m in range(M)])
        mesh("blade", verts, faces, white, sharp=50)
    return tuple(hub)


def inspection():
    random.seed(11)
    sky("#dde7f4", "#4f7fc4", 1.05)
    sun((0.55, 0.5, 0.55), 3.6, "#fff0d6", 1.0)
    hill = lambda x, z: 7 * fbm(x, z, 0.008, 4) - 2
    grass = mat("grass", "#5d7a3a", rough=0.95)
    heightfield("ground", 900, 220, hill, grass, centre=(0, -380))
    bush = blob("bush", mat("bush", "#3d5a27", rough=0.95), 1.0, 0.6, 2)
    hide_source(bush)
    for i in range(1400):
        x, z = random.uniform(-160, 160), random.uniform(-260, -15)
        instance(bush, (x, hill(x, z) + 0.2, z), random.uniform(0.3, 1.4), random.random() * 6)
    hub = turbine((11, hill(11, -46), -46), 0.9, math.radians(88), math.radians(-28))
    for x, z, s, p in ((46, -120, 0.9, 0.3), (-20, -190, 0.9, 1.4), (80, -230, 0.9, 0.9), (-75, -300, 0.9, 0.5)):
        turbine((x, hill(x, z), z), s, p, math.radians(-28))
    at = (3.0, 27.0, -14.0)
    cam_at = (-2.0, 26.0, 4.0)
    aircraft(at, yaw=math.radians(148), tilt=math.radians(-5), scale=0.34)
    camera(cam_at, (2.2, 28.6, -20), lens=40, focus=at, fstop=1.4)


# ------------------------------------------------------------------ 3. robotics
def rack(x, z, levels=4, bays=4, yaw=0.0):
    steel = mat("rack", "#1d4fb8", rough=0.45, metal=0.5)
    beam = mat("beam", "#e8701c", rough=0.5, metal=0.3)
    cartons = [mat("carton_a", "#b98a58", rough=0.85), mat("carton_b", "#a9784a", rough=0.85),
               mat("carton_c", "#c79c69", rough=0.85), mat("tote", "#31415f", rough=0.55)]
    R = Matrix.Rotation(yaw, 3, "Y")
    at = lambda lx, ly, lz: tuple(R @ Vector((lx, 0, lz)) + Vector((x, ly, z)))
    bw = 2.6
    for b in range(bays + 1):
        for dz in (-0.5, 0.5):
            box("upright", (0.09, levels * 1.5, 0.09), at(b * bw - bays * bw / 2, levels * 0.75, dz), steel, radius=0.01,
                rot=R)
    for lv in range(levels):
        y = 0.25 + lv * 1.5
        for dz in (-0.5, 0.5):
            box("rail", (bays * bw, 0.11, 0.06), at(0, y, dz), beam, radius=0.01, rot=R)
        for b in range(bays):
            px = b * bw - bays * bw / 2 + 0.25
            while px < (b + 1) * bw - bays * bw / 2 - 0.45:
                w, h = random.uniform(0.45, 0.85), random.uniform(0.35, 1.05)
                if random.random() < 0.85:
                    box("carton", (w, h, 0.85), at(px + w / 2 - 0.1, y + 0.06 + h / 2, 0), random.choice(cartons),
                        radius=0.025, rot=R)
                px += w + 0.07


def amr(at, yaw, load=True):
    x, y, z = at
    R = Matrix.Rotation(yaw, 3, "Y")
    P = lambda lx, ly, lz: tuple(R @ Vector((lx, 0, lz)) + Vector((x, y + ly, z)))
    shell = mat("amr_shell", "#eef1f7", rough=0.28, coat=0.5)
    dark = mat("amr_dark", "#161a24", rough=0.45)
    box("base", (1.3, 0.16, 0.92), P(0, 0.16, 0), dark, radius=0.08, rot=R)
    box("body", (1.36, 0.27, 0.98), P(0, 0.37, 0), shell, radius=0.13, rot=R)
    box("strip", (1.37, 0.035, 0.99), P(0, 0.29, 0), mat("glow", "#2f8bff", emission=("#2f8bff", 5.0)), radius=0.01, rot=R)
    box("deck", (1.14, 0.06, 0.8), P(0, 0.53, 0), mat("amr_navy", "#0b2260", rough=0.35, metal=0.4), radius=0.025, rot=R)
    box("bumper", (0.06, 0.09, 0.8), P(0.7, 0.3, 0), mat("amr_orange", "#f47721", rough=0.4), radius=0.02, rot=R)
    for lx in (-0.45, 0.45):
        for lz in (-0.47, 0.47):
            cyl("wheel", 0.12, 0.09, P(lx, 0.12, lz), dark, axis=tuple(R @ Vector((0, 0, 1))), seg=24, bevel=0.02)
    cyl("lidar", 0.1, 0.09, P(0.52, 0.6, 0.3), dark, seg=32, bevel=0.02)
    cyl("lidar_ring", 0.102, 0.018, P(0.52, 0.6, 0.3), mat("glow", "#2f8bff"), seg=32)
    if load:
        box("crate", (0.82, 0.42, 0.62), P(-0.08, 0.77, 0), mat("crate", "#075cea", rough=0.42), radius=0.05, rot=R)
        box("crate_lip", (0.86, 0.05, 0.66), P(-0.08, 0.99, 0), dark, radius=0.015, rot=R)
        box("crate_tag", (0.3, 0.16, 0.012), P(-0.08, 0.76, 0.315), shell, radius=0.003, rot=R)


def warehouse_shell():
    floor = mat("floor", "#8d939f", rough=0.28)
    box("floor", (60, 0.2, 60), (0, -0.1, -12), floor, radius=0)
    lane = mat("lane", "#f2b21c", rough=0.4)
    for x in (-1.9, 2.3):
        box("line", (0.1, 0.004, 40), (x, 0.003, -10), lane, radius=0)
    box("wall", (60, 12, 0.3), (0, 6, -26), mat("wall", "#c3cbdb", rough=0.9), radius=0)
    lamp = mat("lamp", "#ffffff", emission=("#eef4ff", 7.0))
    for z in (-2, -8, -14, -20):
        for x in (-5.5, 0.2, 6):
            box("tube", (2.2, 0.06, 0.2), (x, 6.6, z), lamp, radius=0.01)


def robot_arm(at, yaw):
    x, y, z = at
    orange = mat("arm_orange", "#f47721", rough=0.35, coat=0.4)
    dark = mat("amr_dark", "#161a24", rough=0.45)
    R = Matrix.Rotation(yaw, 3, "Y")
    P = lambda lx, ly, lz=0: Vector((x, y, z)) + R @ Vector((lx, 0, lz)) + Vector((0, ly, 0))
    cyl("plinth", 0.42, 0.3, tuple(P(0, 0.15)), dark, seg=40)
    cyl("turret", 0.3, 0.4, tuple(P(0, 0.5)), orange, seg=40, bevel=0.06)
    joints = [P(0, 0.7), P(-0.45, 1.75), P(0.55, 2.15), P(0.95, 1.75)]
    side = tuple(R @ Vector((0, 0, 1)))
    for i in range(3):
        a, b = joints[i], joints[i + 1]
        cyl("link", 0.14 - i * 0.025, (b - a).length, tuple((a + b) / 2), orange, axis=tuple(b - a), seg=28, bevel=0.04)
    for i, j in enumerate(joints[:3]):
        cyl("joint", 0.21 - i * 0.035, 0.42 - i * 0.05, tuple(j), dark, axis=side, seg=32, bevel=0.04)
    for d in (-0.09, 0.09):
        box("finger", (0.05, 0.25, 0.05), tuple(joints[3] + Vector((0, -0.15, 0)) + R @ Vector((d, 0, 0))), dark,
            radius=0.012)


def robotics():
    random.seed(5)
    interior("#aab6d0", 0.45)
    warehouse_shell()
    for z in (-7, -13):
        rack(-9.0, z, 4, 4)
        rack(9.6, z, 4, 4)
    rack(1.5, -22, 4, 6)
    amr((0.85, 0, -0.3), math.radians(-32))
    amr((-1.0, 0, -5.4), math.radians(78))
    amr((0.6, 0, -11.5), math.radians(94), load=False)
    robot_arm((3.6, 0, -3.6), math.radians(160))
    area((-3, 5, 2), 260, 3.0, "#ffffff", (0.5, 0, -1))
    area((5, 4, -4), 200, 2.0, "#bcd3ff", (0, 0, -3))
    camera((-1.9, 2.0, 4.3), (0.45, 0.55, -1.8), lens=40, focus=(0.85, 0.5, -0.3), fstop=1.6)


# ------------------------------------------------------------------ 4. mapping and surveying
def mapping():
    random.seed(9)
    sky("#e6edf6", "#5a8bd0", 1.0)
    sun((-0.6, 0.55, 0.4), 3.8, "#fff0d8", 1.0)

    def land(x, z):
        ridge = fbm(x + 30, z, 0.014, 6)
        river = math.exp(-((x - 14 * math.sin(z * 0.035) - 6) / 9) ** 2)
        return max(-1.2, 1.7 + 6.5 * ridge * (1 - river * 0.9) - 3.6 * river)

    ground = mat("terrain_green", "#66803f", rough=0.95)
    terrain = heightfield("terrain", 260, 260, land, ground, centre=(0, -90))
    for m in ("#8a8a52", "#a28a62", "#b9b2a6"):
        terrain.data.materials.append(mat("t" + m, m, rough=0.95))
    for p in terrain.data.polygons:
        h = sum(terrain.data.vertices[i].co.z for i in p.vertices) / len(p.vertices)
        p.material_index = 0 if h < 2.6 else 1 if h < 3.9 else 2 if h < 5.4 else 3
    box("water", (260, 0.1, 260), (0, -0.95, -90), mat("water", "#2d5f86", rough=0.06, metal=0.4), radius=0)
    pine = blob("pine", mat("pine", "#2f4d22", rough=0.95), 0.6, 0.45, 2)
    hide_source(pine)
    for i in range(3500):
        x, z = random.uniform(-70, 70), random.uniform(-130, 8)
        h = land(x, z)
        if -0.3 < h < 3.6 and fbm(x, z, 0.05) > 0.05:
            instance(pine, (x, h + 0.35, z), random.uniform(0.5, 1.2), random.random() * 6)
    grid = mat("grid", "#59a6ff", emission=("#3f8dff", 3.0))
    path = mat("path", "#f47721", emission=("#f47721", 3.0))

    def draped(points, radius, material, lift):
        pts = []
        for (x0, z0), (x1, z1) in zip(points, points[1:]):
            for s in range(30):
                x, z = x0 + (x1 - x0) * s / 30, z0 + (z1 - z0) * s / 30
                pts.append((x, land(x, z) + lift, z))
        tube("line", pts, radius, material, seg=5, samples=len(pts))

    for i in range(-4, 5):
        draped([(i * 4.5 + 4, -2), (i * 4.5 + 4, -44)], 0.035, grid, 0.45)
    for j in range(10):
        draped([(-14, -2 - j * 4.67), (22, -2 - j * 4.67)], 0.035, grid, 0.45)
    route = []
    for k in range(5):
        z = -5 - k * 8
        route += [(-9, z), (17, z)] if k % 2 == 0 else [(17, z), (-9, z)]
    draped(route, 0.085, path, 0.9)
    at = (3.6, 12.6, 4.6)
    aircraft(at, yaw=math.radians(-40), tilt=math.radians(5), scale=0.3)
    camera((-1.2, 15.6, 14.5), (2.0, 8.8, -8), lens=34, focus=at, fstop=1.4)


# ------------------------------------------------------------------ 5. research and development
def research():
    random.seed(2)
    interior("#c5cbda", 0.3)
    top = mat("bench", "#c9a06f", rough=0.45)
    steel = mat("leg", "#3b4254", rough=0.4, metal=0.8)
    box("bench", (3.6, 0.08, 1.7), (0, -0.04, -0.1), top, radius=0.015)
    for x in (-1.7, 1.7):
        box("leg", (0.09, 0.9, 1.5), (x, -0.53, -0.1), steel, radius=0.01)
    box("matting", (1.9, 0.012, 1.0), (0.35, 0.006, 0.05), mat("esd", "#1c3f8f", rough=0.8), radius=0.02)
    for i in range(-9, 10):
        box("grid", (0.003, 0.001, 0.96), (0.35 + i * 0.095, 0.0125, 0.05), mat("esd_line", "#4e74c4", rough=0.8), radius=0)

    s = 0.11
    def place(builder, at, yaw=0.0, pivot=None):
        root = builder()
        bpy.context.view_layer.update()
        o = pivot or root.location.copy()
        root.scale = (s,) * 3
        root.rotation_euler = (0, 0, yaw)
        root.location = B(at)
        return root

    # a half-built airframe: lower deck with arms, waiting for motors
    frame = empty("bench_frame")
    for r in [parts.plate_bottom(), parts.standoffs(), parts.flight_controller(), parts.pdb()] + \
             [parts.arm(c) for c in parts.CORNERS] + [parts.motor("RL"), parts.motor("FL")]:
        r.parent = frame
    frame.location = B((0.35, 0.085, -0.05))
    frame.scale = (s,) * 3
    frame.rotation_euler = (0, 0, math.radians(18))
    place(lambda: parts.motor("FR"), (1.05, 0.015, 0.36))
    place(lambda: parts.motor("RR"), (1.2, 0.015, 0.14))
    place(lambda: parts.prop("FR"), (-0.12, 0.03, 0.55), 0.5)
    place(lambda: parts.gps(), (-0.55, 0.05, 0.2))
    place(lambda: parts.telemetry(), (0.92, 0.04, -0.42), 0.6)
    pack = parts.battery()
    for c in pack.children:
        if c.name.startswith("batt_lead_mount"):
            for o in [c, *c.children_recursive]:
                o.hide_render = True
    pack.scale = (0.2,) * 3
    pack.location = B((-0.78, 0.19, -0.22))
    pack.rotation_euler = (0, 0, math.radians(28))

    shell = mat("instrument", "#e4e8f0", rough=0.4)
    dark = mat("amr_dark", "#161a24", rough=0.45)
    screen = mat("scope", "#06122e", rough=0.15, emission=("#0a2a66", 0.8))
    trace = mat("trace", "#63d2ff", emission=("#63d2ff", 4.0))
    R = Matrix.Rotation(math.radians(-22), 3, "Y")
    base = Vector((1.3, 0.3, -0.5))
    box("scope", (0.72, 0.5, 0.3), tuple(base), shell, radius=0.04, rot=R)
    box("scope_screen", (0.46, 0.32, 0.01), tuple(base + R @ Vector((-0.09, 0.02, 0.152))), screen, radius=0.004, rot=R)
    for row, (freq, amp) in enumerate(((3, 0.05), (7, 0.028))):
        pts = [tuple(base + R @ Vector((-0.31 + i * 0.0049, 0.08 - row * 0.12 + amp * math.sin(i / 90 * freq * math.tau), 0.161)))
               for i in range(91)]
        tube("wave", pts, 0.0035, trace if row == 0 else mat("trace2", "#f47721", emission=("#f47721", 4.0)), seg=5, samples=90)
    for i in range(3):
        for j in range(2):
            cyl("knob", 0.028, 0.04, tuple(base + R @ Vector((0.2 + j * 0.09, 0.13 - i * 0.11, 0.165))), dark,
                axis=tuple(R @ Vector((0, 0, 1))), seg=16)
    tube("probe", [tuple(base + R @ Vector((0.1, -0.17, 0.16))), (0.95, 0.02, 0.0), (0.62, 0.06, 0.02)], 0.008, dark)
    box("laptop", (0.75, 0.028, 0.52), (-0.1, 0.02, -0.58), mat("laptop", "#9aa3b5", rough=0.3, metal=0.9), radius=0.012)
    L = Matrix.Rotation(math.radians(-14), 3, "X")
    c = Vector((-0.1, 0.28, -0.88))
    box("lid", (0.75, 0.5, 0.025), tuple(c), mat("laptop", "#9aa3b5"), radius=0.01, rot=L)
    box("display", (0.69, 0.43, 0.004), tuple(c + L @ Vector((0, 0, 0.016))), screen, radius=0.002, rot=L)
    for i in range(9):
        w = random.uniform(0.12, 0.45)
        box("code", (w, 0.011, 0.002), tuple(c + L @ Vector((-0.3 + w / 2, 0.16 - i * 0.04, 0.019))),
            trace if i % 3 else shell, radius=0, rot=L)
    box("wall", (8, 4, 0.1), (0, 0.6, -1.5), mat("pegwall", "#dfe3ec", rough=0.9), radius=0)
    for x in [i * 0.16 for i in range(-14, 15)]:
        for y in [j * 0.16 for j in range(1, 10)]:
            cyl("peg", 0.012, 0.01, (x, y, -1.445), dark, axis=(0, 0, 1), seg=8, bevel=0)
    for x, y, w, h, m in ((-1.45, 0.82, 0.07, 0.55, "#f47721"), (-1.25, 0.86, 0.05, 0.46, "#075cea"),
                          (-1.07, 0.8, 0.09, 0.4, "#2a3348"), (1.5, 1.0, 0.55, 0.1, "#2a3348")):
        box("tool", (w, h, 0.05), (x, y, -1.42), mat("tool" + m, m, rough=0.4, metal=0.3), radius=0.02)
    box("shelf", (1.5, 0.05, 0.3), (0.55, 1.0, -1.3), top, radius=0.01)
    for i, col in enumerate(("#075cea", "#e4e8f0", "#f47721", "#2a3348", "#e4e8f0")):
        box("bin", (0.23, 0.17, 0.24), (-0.05 + i * 0.3, 1.11, -1.3), mat("bin" + col, col, rough=0.5), radius=0.025)
    area((-1.9, 1.7, 1.0), 42, 0.9, "#fff1da", (0, 0, 0))
    area((2.0, 1.3, 0.6), 22, 0.7, "#bcd2ff", (0.3, 0, -0.2))
    area((0.2, 2.0, -0.8), 18, 1.2, "#ffffff", (0, 0, -0.6))
    camera((-0.55, 1.12, 1.95), (-0.2, 0.2, -0.35), lens=42, focus=(0.35, 0.1, 0.05), fstop=1.4)


# ------------------------------------------------------------------ 6. logistics and automation
def logistics():
    random.seed(14)
    interior("#aab6d0", 0.5)
    warehouse_shell()
    rack(-10, -12, 4, 4)
    rack(2, -21, 4, 7)
    rack(10.5, -11, 4, 4)
    frame = mat("conv_frame", "#c9d0de", rough=0.35, metal=0.8)
    belt = mat("belt", "#191c24", rough=0.75)
    cartons = [mat("carton_a", "#b98a58", rough=0.85), mat("carton_c", "#c79c69", rough=0.85)]
    tape = mat("tape", "#075cea", rough=0.4)
    R = Matrix.Rotation(math.radians(24), 3, "Y")
    P = lambda lx, ly, lz=0: tuple(R @ Vector((lx, 0, lz)) + Vector((-1.0, ly, -3.6)))
    box("belt", (12, 0.08, 0.95), P(0, 0.72), belt, radius=0.02, rot=R)
    for dz in (-0.52, 0.52):
        box("side", (12, 0.16, 0.07), P(0, 0.72, dz), frame, radius=0.02, rot=R)
        box("light_strip", (12, 0.022, 0.012), P(0, 0.75, dz + 0.04), mat("glow", "#2f8bff", emission=("#2f8bff", 5.0)),
            radius=0, rot=R)
    for i in range(-5, 6, 2):
        for dz in (-0.46, 0.46):
            box("leg", (0.09, 0.66, 0.09), P(i, 0.34, dz), frame, radius=0.015, rot=R)
    x = -5.4
    while x < 5.6:
        w, h, d = random.uniform(0.4, 0.8), random.uniform(0.24, 0.55), random.uniform(0.45, 0.72)
        turn = R @ Matrix.Rotation(random.uniform(-0.15, 0.15), 3, "Y")
        box("parcel", (w, h, d), P(x, 0.76 + h / 2), random.choice(cartons), radius=0.02, rot=turn)
        box("tape", (w + 0.006, 0.008, 0.09), P(x, 0.765 + h), tape, radius=0, rot=turn)
        x += w + random.uniform(0.35, 0.8)
    pad = (1.15, 0.0, -0.4)
    cyl("pad", 1.15, 0.03, (pad[0], 0.015, pad[2]), mat("pad", "#14213f", rough=0.6), seg=64)
    for r, colour in ((1.02, "#f47721"), (0.62, "#ffffff")):
        ring = circle(pad[0], pad[2], r, 64)
        plate("ring", ring, [circle(pad[0], pad[2], r - 0.06, 64)], 0.036, 0.006, mat("ring" + colour, colour, rough=0.5))
    at = (1.0, 1.72, -0.45)
    aircraft(at, yaw=math.radians(-28), tilt=math.radians(-3), scale=0.17)
    box("payload", (0.34, 0.23, 0.3), (at[0], 1.3, at[2]), cartons[1], radius=0.02,
        rot=Matrix.Rotation(math.radians(-28), 3, "Y"))
    box("payload_tape", (0.345, 0.008, 0.07), (at[0], 1.417, at[2]), tape, radius=0,
        rot=Matrix.Rotation(math.radians(-28), 3, "Y"))
    for d in (-0.12, 0.12):
        tube("sling", [(at[0] + d, 1.41, at[2]), (at[0] + d * 0.6, 1.56, at[2])], 0.008, mat("amr_dark", "#161a24"), samples=4)
    amr((-1.35, 0, 0.0), math.radians(20))
    area((-3, 4.5, 2), 240, 3.0, "#ffffff", (0.5, 0.5, -1))
    area((4.5, 3.5, -3), 180, 2.0, "#bcd3ff", (0, 1, -1))
    camera((-1.25, 2.05, 3.7), (0.0, 1.05, -1.6), lens=38, focus=at, fstop=1.6)


SCENES = {"agriculture": agriculture, "inspection": inspection, "robotics": robotics, "mapping": mapping,
          "research": research, "logistics": logistics}

for name in (sys.argv[1:] or SCENES):
    kit.reset()
    setup()
    SCENES[name]()
    render(name)
    print("RENDERED", name, flush=True)
