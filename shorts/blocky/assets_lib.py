"""Shared helpers to load the Sketchfab assets into Blender and build dressed blocky characters.

Assets live in $ASSETS/<sketchfab uid>/scene.gltf (download with shorts/tools/sf_download.py).
"""
import math, os

try:
    import bpy
    from mathutils import Matrix, Vector
except ImportError:          # plain python: only make_faces() is usable
    bpy = None

ASSETS = os.environ.get("ASSETS", "/tmp/claude-0/s/511328068471/scratchpad/assets")
UID = dict(
    city="6a0e3b97a8a54f2a909d351322916293",
    bigben="65c477bb061e417ea55f98cd15951c61",
    cars="cdce7c9c2a17473cadd03ce4746b4f13",
    dog="18d8fbe184c5448283762893b6ea9752",
    clouds="e326c36890364526910cba03c1393ebc",
    earth="5a75be6b172d4906ad802b38c88eb652",
    trampoline="4c6f1f120c1446d6a28792f3eb0dd096",
    bowling="fc8f1162901a4e38b506fe1ab229f296",
    tophat="4fdf3ad3c88d4bb58ea7aabb9bfcffae",
    r15="ed059de360024b80bdce15d1ca85dbdf",
    hair_bacon="88a62bc6286947e9846c5cd445d2628b",
    hair_long="f2d94b0ece9841b69a05a3c177d82e5d",
    hair_spiky="bb2baca45dc049b28a3a16dcf799bdb4",
    hair_bob="f3c0f129fcce45e99991959ac2b9c8ce",
    island="c2e175d796304d36a7d5f9e7589c7d3c",
    pool="2dc3c7053131409a998aea9671630dd9",
    duck="c8f58c34099d4da49d0b491be5039025",
    hairpack="ef3e817e5e234d33b7523f21ccb2db79",
    # episode 3 (lighthouse island)
    lighthouse="3a479e4262384bbb95ff4058565fa6ea",
    house_fish="736618248b184106a8ec49c20e2c854c",
    house_log="fe6bedc597b348a18e20321a6c3dbdd2",
    house_med="66b213435dd346d9a85ec4bf6ad1e103",
    house_red="f34428f49ef14cdfa1fa151ca1673baf",
    rocks_coast="68d53a1623aa47008fb7088a5694d79b",
    rocks_strip="29ee42a59b3f41a1bba1f510de45625e",
    bell="07e610e8be7444ba89fb7a6f6a404c86",
    boat="32fd5bffc5d94c8aab10fdd1af7d29dd",
    raincap="58643877cb7f422caf1dd53e89250024",
    stonewall="d5aabbcd896f4e959984b81dbafbdf28",     # scanned dry stone wall (CC-BY)
    stonewall2="42777f70aec7476f968cfac3b930138c",    # scanned dry stone wall 2 (CC-BY)
    streetlamp="6341be23fc704d19967944359a410d68",    # Old English Street Lamp (CC-BY)
    grass_clumps="415b18b369ea495da1e572cef1030100",  # scanned green grass clumps (CC-BY)
    withe_fence="4ce8036662944c239cd9be02d0b93f2d",   # Withe Fence (CC-BY)
    fishing="0f7adae523634a0c81fe43f65786ae45",       # 5 Props - Fishing Set (CC-BY)   # "Old Roblox Items" classic block hair pack (CC-BY), glb in source/
    # episode 4 (letters from the future)
    solo_town="71abc503443e4983bfc2ec8ee9f8dc5c",      # Solo Town Preview (CC-BY, LadyLionStudios)
    serving_room="a36db9b3d15a44b1a9c7f1675efd9a06",   # The Serving Room, scanned old kitchen (CC-BY)
    vic_hall="d5f90e639077468cb7c900b64c6982f4",       # Haunted Victorian Hallway (CC-BY)
    old_bridge="293190e5169947c1a374a9ec850264d3",     # Old bridge (CC-BY)
    envelopes="303f54d7a6e84aad9af3f341c2fa4ad7",      # Papers & Envelopes (CC-BY)
    doors_pack="8c4ec9cba82746b78c7206748bc9c540",     # Front Doors Pack (CC-BY)
    mailbox_home="132c790ac74c42a0bb1a5fc7e3d43d7e",   # Home mailbox (CC-BY)
    mailbox_old="e4fc2f46453a40509628ee0a21e9023f",    # Old mailbox (CC-BY)
    photo_frame="33bedcb0e2064a3a97c19658e254af74",    # Photo frame (CC-BY)
    flat_cap="70a949de921345c183204528adc5c4b7",       # leather peaked cap (CC-BY)
    fedora="c48fb179431a4ee4a8f3836ae17d5bae",         # Hat, game ready PBR (CC-BY)
    beanie="c9a7a7dcebf14666ad9505d0ceee3221",         # Beanie (CC-BY)
    satchel="8c03afd455304b8bae71c44b7005e694",        # Satchel (CC-BY)
    # episode 5 (desert motel)
    room_key="16ea3fbecc6346df9859f0e18406951b",       # Key with Tag (CC-BY)
    motel_mod="cdb14c1bd55d44f0b13051c6779c1573",      # Modular Motel (CC-BY)
    motel_mermaid="f52cfdfa6711424289ecc9df463acede",  # Roadside Motel (CC-BY)
    neon_motel="794708f56b4e454caec677701781bca0",     # Neon sign "Motel" in 3 types (CC-BY)
    motel_row="a4553c5449f74dfb979cb6c5d891b063",      # Modular Apartment Building, motel row with parking (CC-BY)
    motel_office="ca86a44635054d9aa43f91b49694c3cc",   # Motel, single-storey with neon sign (CC-BY)
    motel_2st="baf426e4318e4c998b130d0921401454",      # Motel "Road trip" (CC-BY)
    motel_scene="ea61677def5849eb821bcb6de9a38b9c",    # Motel Scene (CC-BY)
    motel_sign="c64f69ab7a6e4674826de6600f1a61d6",     # Mojave Motel Sign (CC-BY)
    gas_station="e1d067211c8a4226b2393de0db8dad36",    # Old Gas Station, desert road (CC-BY)
    pool_chairs="6d36466f21f34483b7f8eccbb0ad7db5",    # Pool Chairs (CC-BY)
    swim_pool="31ac24753efa4950a3d2ad030c81b3d8",      # swimming pool (CC-BY)
    wagon="aa0becb6e854422596cac6b21bf79787",          # Fairheaven SW '84 station wagon (CC-BY)
    bus_stop="fe4d132434c24e1c8447a6d1190e8c6d",       # Old Soviet Bus Stop (CC-BY)
    polaroids="aa40155807874f98aff43e67605f039c",      # Old Polaroid Photos (CC-BY)
    polaroid1="fe1d05e189dc4da197f6ba2717abe182",      # Polaroid Photo Sample (CC-BY)
    cacti="588596f1601d48e6ad4cb24b31c3f33c",          # Cactus pack (CC-BY)
    desert_rocks="925d73037f56443e9e521ed90efd4fa8",   # Desert Rocks & Cacti (Free Standard)
    star_bed="a77e816c432e4d3bb2cc1620d79e0433",       # Search For A Star #2, bed (CC-BY)
    star_dresser="272c507a48b64a2bb3cf81f7323eed67",   # Search For A Star #1, nightstand + dresser (CC-BY)
    star_tv="93a549501b474ea9beb6c64c551a480e",        # Search For A Star #5, old TV (CC-BY)
    dry_grass="a7ace7ca73ce46d2a2614cebe20fa610",      # Dry realistic grass (Free Standard)
    det_office="2afb913100ac4ca4bb4708fe8183c5b8",     # Private Detective's Office (CC-BY)
    blind="b3a4224cc33a4bccbb61def648519b6b",          # Window Blind (CC-BY)
    corkboard="1e5469eaf8b54337aacfc42a713b3a98",      # Corkboard (CC-BY)
    cap="1c1d34d73fd94e6b9e8f82b1eb7194a0",            # Baseball Cap (CC-BY)
    cowboy_hat="13943f326b8041c0a26ee19f41cabdb6",     # Cowboy Hat (CC-BY)
    cat_glasses="2db7e238fad644719a7d2d6237f4b177",    # Cat Eye Glasses (CC-BY)
    motel_props="00f77aaf853c4b529c0651ffb214d87e",    # Free Low-Poly Motel Props (Free Standard)
)


def gltf_path(key):
    d = os.path.join(ASSETS, UID[key])
    for root, _, files in os.walk(d):
        for f in files:
            if f.endswith((".gltf", ".glb")):
                return os.path.join(root, f)
    raise FileNotFoundError(d)


def import_asset(key, collection_name=None):
    """Import a glTF; return (top-level root objects, all new objects). Stray background spheres are removed."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=gltf_path(key))
    new = [o for o in bpy.data.objects if o not in before]
    for o in list(new):
        if o.type == "MESH" and o.name.startswith("Icosphere"):
            bpy.data.objects.remove(o, do_unlink=True)
            new.remove(o)
    if collection_name:
        col = bpy.data.collections.new(collection_name)
        bpy.context.scene.collection.children.link(col)
        for o in new:
            for c in o.users_collection:
                c.objects.unlink(o)
            col.objects.link(o)
    roots = [o for o in new if o.parent is None or o.parent not in new]
    return roots, new


def world_bbox(objs):
    mn = Vector((1e9,) * 3)
    mx = Vector((-1e9,) * 3)
    for o in objs:
        if o.type != "MESH":
            continue
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            mn = Vector(map(min, mn, w))
            mx = Vector(map(max, mx, w))
    return mn, mx


def bake_into_root(objs, name):
    """Put a group of imported objects under one fresh empty at the origin of their bbox floor."""
    bpy.context.view_layer.update()
    mn, mx = world_bbox(objs)
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    root.location = ((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z)
    bpy.context.view_layer.update()
    tops = [o for o in objs if o.parent is None or o.parent not in objs]
    for o in tops:
        mw = o.matrix_world.copy()
        o.parent = root
        o.matrix_parent_inverse = root.matrix_world.inverted()
        o.matrix_world = mw
    return root, mx - mn


def fit(root, size, axis=2):
    """Scale a baked root so its bbox size along `axis` equals `size`."""
    return size / max(1e-6, size_of(root)[axis])


def size_of(root):
    bpy.context.view_layer.update()
    objs = [root] + list(root.children_recursive)
    mn, mx = world_bbox(objs)
    return mx - mn


# ------------------------------------------------------------------ materials
def pbr(name, rgb, rough=0.5, metal=0.0, sss=0.0, coat=0.0, sheen=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.15
    if sheen:
        b.inputs["Sheen Weight"].default_value = sheen
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (0.8, 0.4, 0.3)
        b.inputs["Subsurface Scale"].default_value = 0.02
    m.diffuse_color = (*rgb, 1)
    return m


def fabric(name, rgb, scale=180.0):
    """Cloth: soft sheen + a subtle woven noise bump so shirts don't look like plastic."""
    m = pbr(name, rgb, rough=0.78, sheen=0.4)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 4
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


TEXDIR = os.path.join(ASSETS, "polyhaven")      # CC0 scanned PBR textures from Poly Haven


def _img(nt, path, non_color=False):
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(path, check_existing=True)
    if non_color:
        t.image.colorspace_settings.name = "Non-Color"
    t.projection = "BOX"
    t.projection_blend = 0.35
    t.interpolation = "Cubic"
    return t


def _bsdf_into(nt, rgb, rough, sheen=0.0, sss=0.0, bump_scale=0.0, tex=None, tex_scale=2.0, bump_strength=0.08):
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    if sheen:
        b.inputs["Sheen Weight"].default_value = sheen
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (0.8, 0.4, 0.3)
        b.inputs["Subsurface Scale"].default_value = 0.02
    if tex:
        b.inputs["Sheen Weight"].default_value = min(sheen, 0.08)
    if tex:                                   # real fabric scan, tinted to the outfit colour (overlay keeps the weave)
        d = os.path.join(TEXDIR, tex)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        k = {"knitted_fleece": 0.45, "ribbed_corduroy": 0.6, "caban": 0.8, "jersey_melange": 0.8}.get(tex, 1.0)
        mp.inputs["Scale"].default_value = (tex_scale * k,) * 3
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        col = _img(nt, os.path.join(d, "col.jpg"))
        nt.links.new(mp.outputs[0], col.inputs[0])
        grey = nt.nodes.new("ShaderNodeHueSaturation")
        grey.inputs["Saturation"].default_value = 0.0
        grey.inputs["Value"].default_value = 1.9
        nt.links.new(col.outputs["Color"], grey.inputs["Color"])
        ov = nt.nodes.new("ShaderNodeMixRGB")
        ov.blend_type = "MULTIPLY"                 # dark cloth stays dark, light cloth keeps the weave
        ov.inputs["Fac"].default_value = 1.0
        ov.inputs["Color1"].default_value = (*rgb, 1)
        nt.links.new(grey.outputs[0], ov.inputs["Color2"])
        nt.links.new(ov.outputs[0], b.inputs["Base Color"])
        rg = _img(nt, os.path.join(d, "rough.jpg"), True)
        nt.links.new(mp.outputs[0], rg.inputs[0])
        rmap = nt.nodes.new("ShaderNodeMapRange")            # cloth is matte: keep roughness high
        rmap.inputs["To Min"].default_value = 0.7
        rmap.inputs["To Max"].default_value = 1.0
        nt.links.new(rg.outputs["Color"], rmap.inputs["Value"])
        nt.links.new(rmap.outputs[0], b.inputs["Roughness"])
        nm = _img(nt, os.path.join(d, "nor.jpg"), True)
        nt.links.new(mp.outputs[0], nm.inputs[0])
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = 2.0
        nt.links.new(nm.outputs["Color"], nmap.inputs["Color"])
        folds = nt.nodes.new("ShaderNodeTexNoise")  # soft creases and folds on top of the weave
        folds.inputs["Scale"].default_value = 9.0
        folds.inputs["Detail"].default_value = 3
        folds.inputs["Distortion"].default_value = 0.6
        nt.links.new(tc.outputs["Generated"], folds.inputs["Vector"])
        fb = nt.nodes.new("ShaderNodeBump")
        fb.inputs["Strength"].default_value = 0.5
        nt.links.new(folds.outputs["Fac"], fb.inputs["Height"])
        nt.links.new(nmap.outputs[0], fb.inputs["Normal"])
        nt.links.new(fb.outputs["Normal"], b.inputs["Normal"])
        return b
    if bump_scale:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = bump_scale
        nz.inputs["Detail"].default_value = 4
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump_strength
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return b


def split_mat(name, low, high, z, top=None, z2=None):
    """low/high: dict(rgb, rough, sheen, sss, bump_scale). Split at normalized rest height z (Generated coords),
    so the line is perfectly straight and stays glued to the body when bones move."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    a = _bsdf_into(nt, **low)
    b = _bsdf_into(nt, **high)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    gt = nt.nodes.new("ShaderNodeMath")
    gt.operation = "GREATER_THAN"
    gt.inputs[1].default_value = z
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], gt.inputs[0])
    nt.links.new(gt.outputs[0], mix.inputs[0])
    nt.links.new(a.outputs[0], mix.inputs[1])
    nt.links.new(b.outputs[0], mix.inputs[2])
    out = mix.outputs[0]
    if top:                                   # optional third zone above z2 (e.g. bare neck)
        c = _bsdf_into(nt, **top)
        gt2 = nt.nodes.new("ShaderNodeMath")
        gt2.operation = "GREATER_THAN"
        gt2.inputs[1].default_value = z2
        mix2 = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(sep.outputs["Z"], gt2.inputs[0])
        nt.links.new(gt2.outputs[0], mix2.inputs[0])
        nt.links.new(out, mix2.inputs[1])
        nt.links.new(c.outputs[0], mix2.inputs[2])
        out = mix2.outputs[0]
    nt.links.new(out, nt.nodes["Material Output"].inputs[0])
    m.diffuse_color = (*high["rgb"], 1)
    return m


def image_mat(name, path, emission=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path, check_existing=True)
    tex.interpolation = "Cubic"
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = 0.45
    m.blend_method = "HASHED" if hasattr(m, "blend_method") else None
    m.surface_render_method = "DITHERED"
    return m


# ------------------------------------------------------------------ faces (decals drawn once with PIL)
def make_faces(out_dir):
    from PIL import Image, ImageDraw
    os.makedirs(out_dir, exist_ok=True)
    S = 512
    ink = (24, 20, 22, 255)
    paths = {}

    def base():
        return Image.new("RGBA", (S, S), (0, 0, 0, 0))

    def eyes(d, kind="dot", look=0):
        for sx in (-1, 1):
            cx = S / 2 + sx * 88 + look
            if kind == "dot":
                d.ellipse([cx - 26, 170, cx + 26, 262], fill=ink)
                d.ellipse([cx - 10 + 8, 186, cx + 6 + 8, 206], fill=(255, 255, 255, 255))
            elif kind == "wide":
                d.ellipse([cx - 40, 150, cx + 40, 270], fill=(255, 255, 255, 255), outline=ink, width=10)
                d.ellipse([cx - 18 + look * 0.3, 190, cx + 18 + look * 0.3, 240], fill=ink)
            elif kind == "happy":
                d.arc([cx - 36, 180, cx + 36, 250], 200, 340, fill=ink, width=16)
            elif kind == "angry":
                d.ellipse([cx - 24, 185, cx + 24, 262], fill=ink)
                d.line([cx - 44 * sx, 150, cx + 30 * sx, 182], fill=ink, width=16)

    def save(name, img):
        p = os.path.join(out_dir, f"face_{name}.png")
        img.save(p)
        paths[name] = p

    im = base(); d = ImageDraw.Draw(im); eyes(d); d.arc([150, 230, 362, 400], 20, 160, fill=ink, width=18); save("smile", im)
    im = base(); d = ImageDraw.Draw(im); eyes(d, "wide"); d.ellipse([216, 300, 296, 400], fill=ink); d.ellipse([234, 330, 278, 392], fill=(170, 40, 50, 255)); save("shock", im)
    im = base(); d = ImageDraw.Draw(im); eyes(d, "happy"); d.chord([150, 250, 362, 420], 0, 180, fill=ink); d.chord([190, 340, 322, 420], 0, 180, fill=(220, 80, 90, 255)); save("laugh", im)
    im = base(); d = ImageDraw.Draw(im); eyes(d, "dot"); d.arc([186, 300, 326, 380], 200, 340, fill=ink, width=16); save("worried", im)
    im = base(); d = ImageDraw.Draw(im); eyes(d, "angry"); d.line([200, 340, 312, 340], fill=ink, width=16); save("determined", im)
    im = base(); d = ImageDraw.Draw(im); eyes(d, "happy"); d.arc([170, 250, 342, 390], 20, 160, fill=ink, width=16); save("content", im)
    # scared: wide eyes, small tight open mouth, raised brows
    im = base(); d = ImageDraw.Draw(im); eyes(d, "wide")
    for sx in (-1, 1):
        d.arc([S / 2 + sx * 88 - 46, 96, S / 2 + sx * 88 + 46, 150], 200, 340, fill=ink, width=12)
    d.ellipse([228, 318, 284, 372], fill=ink); save("scared", im)
    # sad: dot eyes, slanted brows, downturned mouth
    im = base(); d = ImageDraw.Draw(im); eyes(d, "dot")
    for sx in (-1, 1):
        cx = S / 2 + sx * 88
        d.line([cx - 34 * sx, 140, cx + 30 * sx, 158], fill=ink, width=12)
    d.arc([180, 320, 332, 420], 200, 340, fill=ink, width=14); save("sad", im)
    # creepy: flat black eyes without highlights, long thin smile
    im = base(); d = ImageDraw.Draw(im)
    for sx in (-1, 1):
        cx = S / 2 + sx * 88
        d.ellipse([cx - 17, 196, cx + 17, 240], fill=ink)
    d.arc([60, 150, 452, 400], 22, 158, fill=ink, width=10)
    for k in range(7):                                    # thin teeth ticks along the grin
        x = 150 + k * 35
        d.line([x, 372 - abs(k - 3) * 9, x, 392 - abs(k - 3) * 9], fill=ink, width=5)
    save("creepy", im)
    # blank: neutral, staring
    im = base(); d = ImageDraw.Draw(im); eyes(d, "dot"); d.line([220, 340, 292, 340], fill=ink, width=12); save("blank", im)
    return paths


# ------------------------------------------------------------------ characters
R15_PARTS = {
    "head": ("Head", "Neck", "HeadTop"),
    "arms": ("Shoulder", "Arm", "Hand"),
    "torso": ("Spine", "Hips", "_rootJoint"),
    "legs": ("UpLeg", "Leg", "Foot", "Toe"),
}


def _bone_part(name):
    for part in ("head", "legs", "arms", "torso"):
        if any(k in name for k in R15_PARTS[part]):
            if part == "arms" and "Leg" in name:
                continue
            return part
    return "torso"


class Character:
    """A dressed R15 blocky character: own armature + mesh, per-object materials, face decals, hair/hat."""

    _template = None
    WRIST = 0.482      # normalized rest heights (0 = soles, 1 = head top)
    BELT = 0.452
    NECK = 0.757

    @classmethod
    def template(cls):
        if cls._template is None:
            roots, new = import_asset("r15")
            arm = next(o for o in new if o.type == "ARMATURE")
            mesh = next(o for o in new if o.type == "MESH")
            # material slots by body part: dominant bone per face + position rules (the mesh has many tiny islands)
            me = mesh.data
            me.materials.clear()
            for p in ["skin_head", "sleeve", "torso", "legs", "hands"]:
                me.materials.append(bpy.data.materials.new("tmp_" + p))
            gname = {g.index: g.name for g in mesh.vertex_groups}
            mw = mesh.matrix_world
            vb = []
            for v in me.vertices:
                best = max(v.groups, key=lambda g: g.weight, default=None)
                vb.append(gname.get(best.group, "") if best else "")
            zs = [(mw @ v.co).z for v in me.vertices]
            z0, z1 = min(zs), max(zs)
            for poly in me.polygons:
                c = mw @ poly.center
                h = (c.z - z0) / (z1 - z0)            # 0 = soles, 1 = top of head
                names = [vb[i] for i in poly.vertices]
                n = max(set(names), key=names.count)
                xs = abs(c.x) / (z1 - z0)
                if h > 0.755 and xs < 0.12:
                    k = 0                            # head + neck
                elif "Hand" in n:
                    k = 4
                elif any(t in n for t in ("Arm", "Shoulder")) and xs >= 0.1:
                    k = 1
                elif h < 0.455:
                    k = 3                            # hips belt + legs = trousers
                else:
                    k = 2
                poly.material_index = k
            for o in new:
                o.hide_render = True
                o.hide_set(True)
            cls._template = (roots, new, arm, mesh)
        return cls._template

    def __init__(self, name, skin=(0.98, 0.8, 0.6), shirt=(0.9, 0.2, 0.2), pants=(0.15, 0.2, 0.45),
                 sleeves=None, hair=None, hair_color=None, hat=None, height=1.85, face="smile", faces=None,
                 shirt_tex="cotton_jersey", pants_tex="denim_fabric", tex_scale=4.0):
        roots, new, t_arm, t_mesh = Character.template()
        # duplicate the template hierarchy (armature + mesh + its parent empties)
        src = [o for o in new]
        bpy.ops.object.select_all(action="DESELECT")
        for o in src:
            o.hide_set(False)
            o.select_set(True)
        bpy.context.view_layer.objects.active = t_arm
        bpy.ops.object.duplicate(linked=True)
        dup = list(bpy.context.selected_objects)
        for o in dup:
            o.hide_render = False
            o.hide_set(False)
        self.arm = next(o for o in dup if o.type == "ARMATURE")
        self.mesh = next(o for o in dup if o.type == "MESH")
        top = [o for o in dup if o.parent is None or o.parent not in dup]
        self.root, _ = bake_into_root(dup, name)
        s = height / max(1e-6, size_of(self.root).z)
        self.root.scale = (s, s, s)
        # per-object materials
        SK = dict(rgb=skin, rough=0.5, sss=0.25, bump_scale=420, bump_strength=0.04)
        SH = dict(rgb=sleeves or shirt, rough=0.78, sheen=0.4, tex=shirt_tex, tex_scale=tex_scale)
        TR = dict(rgb=shirt, rough=0.78, sheen=0.4, tex=shirt_tex, tex_scale=tex_scale)
        PN = dict(rgb=pants, rough=0.8, sheen=0.3, tex=pants_tex, tex_scale=tex_scale)
        arm_m = split_mat(f"{name}_arm", SK, SH, self.WRIST)
        trunk_m = split_mat(f"{name}_trunk", PN, TR, self.BELT, top=SK, z2=self.NECK)
        mats = [trunk_m, arm_m, trunk_m, trunk_m, arm_m]
        for i, slot in enumerate(self.mesh.material_slots):
            slot.link = "OBJECT"
            slot.material = mats[i]
        self.pb = self.arm.pose.bones
        self.bones = {self._short(b.name): b for b in self.pb}
        self.faces = {}
        bpy.context.view_layer.update()
        self._attach_face(faces or {}, face)
        self.extras = []
        if hair and hair.startswith("pack:"):
            self.add_pack_hair(hair[5:], hair_color)
        elif hair:
            self.add_hair(hair, hair_color)
        if hat:
            self.add_hat(*hat) if isinstance(hat, (tuple, list)) else self.add_hat(hat)
        self.rest = {k: b.matrix_basis.copy() for k, b in self.bones.items()}

    @staticmethod
    def _short(n):
        n = n.replace("mixamorig:", "")
        return n.rsplit("_", 1)[0] if n[-1].isdigit() else n

    # ---- head geometry in armature space
    def _head_box(self):
        me = self.mesh.data
        head_vs = [v.co for v, p in zip(me.vertices, self._vparts()) if p == "head"]
        mw = self.mesh.matrix_world
        pts = [mw @ c for c in head_vs]
        mn = Vector(map(min, *pts)) if len(pts) > 1 else pts[0]
        mx = Vector(map(max, *pts)) if len(pts) > 1 else pts[0]
        return mn, mx

    def _vparts(self):
        if not hasattr(Character, "_vp"):
            me = self.mesh.data
            gname = {g.index: g.name for g in self.mesh.vertex_groups}
            Character._vp = []
            for v in me.vertices:
                best = max(v.groups, key=lambda g: g.weight, default=None)
                Character._vp.append(_bone_part(gname.get(best.group, "") if best else ""))
        return Character._vp

    def _bone_parent(self, obj, bone="Head"):
        """Parent obj to a bone keeping its current world transform."""
        bname = self.bones[bone].name
        bpy.context.view_layer.update()
        mw = obj.matrix_world.copy()
        obj.parent = self.arm
        obj.parent_type = "BONE"
        obj.parent_bone = bname
        bpy.context.view_layer.update()
        obj.matrix_world = mw

    def _attach_face(self, face_paths, current):
        mn, mx = self._head_box()
        c = (mn + mx) / 2
        size = (mx - mn)
        front_y = mn.y            # character faces -Y
        for name, path in face_paths.items():
            bpy.ops.mesh.primitive_plane_add(size=1)
            p = bpy.context.object
            p.name = f"{self.root.name}_face_{name}"
            p.scale = (size.x * 0.82, size.z * 0.82, 1)
            p.rotation_euler = (math.pi / 2, 0, 0)
            p.location = (c.x, front_y - 0.004, c.z - size.z * 0.02)
            p.data.materials.append(image_mat(f"face_{name}", path))
            p.visible_shadow = False
            self._bone_parent(p)
            p.hide_render = name != current
            self.faces[name] = p

    def set_face(self, name):
        for k, p in self.faces.items():
            p.hide_render = k != name

    def _fit_on_head(self, objs, width_k, z_k, y_k=0.0, rot=None):
        root, size = bake_into_root(objs, f"{self.root.name}_acc")
        if rot:
            root.rotation_euler = rot
            bpy.context.view_layer.update()
        mn, mx = self._head_box()
        hs = mx - mn
        s = hs.x * width_k / max(1e-6, size_of(root).x)
        root.scale = (s, s, s)
        bpy.context.view_layer.update()
        amn, amx = world_bbox([root] + list(root.children_recursive))
        cx, cy = (mn.x + mx.x) / 2, (mn.y + mx.y) / 2
        root.location += Vector((cx - (amn.x + amx.x) / 2, cy - (amn.y + amx.y) / 2 + hs.y * y_k,
                                 mn.z + hs.z * z_k - amn.z))
        bpy.context.view_layer.update()
        self._bone_parent(root)
        self.extras.append(root)
        return root

    def add_hair(self, kind, color=None):
        roots, new = import_asset(kind)
        meshes = [o for o in new if o.type == "MESH"]
        for o in new:
            if o.type == "ARMATURE":          # bacon hair ships with its own rig: keep the meshes only
                for m in meshes:
                    mw = m.matrix_world.copy()
                    m.parent = None
                    m.matrix_world = mw
                    for md in list(m.modifiers):
                        if md.type == "ARMATURE":
                            m.modifiers.remove(md)
        for o in new:
            if o not in meshes:
                bpy.data.objects.remove(o, do_unlink=True)
        if color:
            hm = pbr(f"{self.root.name}_hair", color, 0.55, sheen=0.3, coat=0.1)
            for m in meshes:
                m.data.materials.clear()
                m.data.materials.append(hm)
        cfg = {"hair_long": (1.25, 0.05, 0.16), "hair_spiky": (1.2, 0.48, 0.05), "hair_bob": (1.22, 0.1, 0.08)}[kind]
        return self._fit_on_head(meshes, *cfg)

    PACK = {"brown": "BrownHair1", "blue": "Blue Hair", "blond": "BlondHair2", "bacon": "Bacon Hair Boy",
            "blond_long": "BlondHair1", "red_pony": "RedHair", "bacon_girl": "BaconHair2", "hood": "green Cap"}

    def add_pack_hair(self, style, hsv=None):
        """Hair from the block-hair pack, fitted by mapping the pack's own mannequin head onto this head.
        hsv: optional (hue, saturation, value) applied over the original texture (e.g. (0.5, 0, 1.7) = grey)."""
        roots, new = import_asset("hairpack")
        bpy.context.view_layer.update()
        man = next(o for o in new if o.name.startswith("Mannequins"))
        hair = next(o for o in new if o.type == "MESH" and o.name.strip().startswith(self.PACK[style]))
        hmn, hmx = world_bbox([hair])
        hc = (hmn + hmx) / 2
        top = hmx.z if style != "red_pony" else None
        mw = man.matrix_world
        col = [mw @ v.co for v in man.data.vertices]
        col = [p for p in col if abs(p.x - hc.x) < 1.2 and abs(p.z - hc.z) < 4.5]
        row_top = 12.75 if hc.z > 9 or (hmx.z > 10.5) else 7.15
        row_top = max(p.z for p in col if p.z < row_top + 0.3)
        head = [p for p in col if p.z > row_top - 1.6 and abs(p.y) < 1.2]
        pmn = Vector(map(min, *head)); pmx = Vector(map(max, *head))
        for o in new:
            if o is not hair:
                bpy.data.objects.remove(o, do_unlink=True)
        mn, mx = self._head_box()
        s = (mx.x - mn.x) / (pmx.x - pmn.x)
        mwh = hair.matrix_world.copy()
        hair.parent = None
        hair.matrix_world = mwh
        bpy.ops.object.select_all(action="DESELECT")
        hair.select_set(True)
        bpy.context.view_layer.objects.active = hair
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        pc = (pmn + pmx) / 2
        cc = (mn + mx) / 2
        hair.scale = (s, s, s)
        # map mannequin head centre -> our head centre (x, y) and head bottom -> head bottom (z)
        hair.location = Vector((cc.x - pc.x * s, cc.y - pc.y * s, mn.z - pmn.z * s))
        for ms in hair.material_slots:          # some pack textures are JPEGs wired into Alpha -> invisible
            b = next(n for n in ms.material.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            for l in list(b.inputs["Alpha"].links):
                ms.material.node_tree.links.remove(l)
            b.inputs["Alpha"].default_value = 1.0
        if hsv:
            for ms in hair.material_slots:
                m = ms.material.copy()
                ms.link = "OBJECT"
                ms.material = m
                nt = m.node_tree
                b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
                lk = b.inputs["Base Color"].links
                hs = nt.nodes.new("ShaderNodeHueSaturation")
                hs.inputs["Hue"].default_value, hs.inputs["Saturation"].default_value, hs.inputs["Value"].default_value = hsv
                if lk:
                    nt.links.new(lk[0].from_socket, hs.inputs["Color"])
                else:
                    hs.inputs["Color"].default_value = b.inputs["Base Color"].default_value
                nt.links.new(hs.outputs["Color"], b.inputs["Base Color"])
        bpy.context.view_layer.update()
        self._bone_parent(hair)
        self.extras.append(hair)
        return hair

    def add_hat(self, kind="tophat", width_k=1.25, z_k=0.86, y_k=0.0, rot=None):
        roots, new = import_asset(kind)
        return self._fit_on_head(new, width_k, z_k, y_k, rot)

    # ---- posing (angles in radians, applied on top of the rest pose)
    def pose(self, **kw):
        """kw: bone short name -> (x, y, z) euler. Unlisted bones return to rest."""
        for k, b in self.bones.items():
            b.rotation_mode = "XYZ"
            b.matrix_basis = self.rest[k]
            if k in kw:
                b.rotation_euler = Vector(b.rotation_euler) + Vector(kw[k])


def make_clock(path, size=1024):
    """Cream clock dial with roman numerals and minute ticks (hands are separate animated objects)."""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = size / 2
    R = size / 2 - 4
    d.ellipse((c - R, c - R, c + R, c + R), fill=(150, 112, 48, 255))                      # gilded rim
    d.ellipse((c - R * 0.94, c - R * 0.94, c + R * 0.94, c + R * 0.94), fill=(60, 44, 20, 255))
    d.ellipse((c - R * 0.91, c - R * 0.91, c + R * 0.91, c + R * 0.91), fill=(246, 238, 214, 255))
    for k in range(60):
        a = k * math.pi / 30
        r0 = R * (0.80 if k % 5 == 0 else 0.85)
        w = 9 if k % 5 == 0 else 4
        d.line((c + r0 * math.sin(a), c - r0 * math.cos(a), c + R * 0.89 * math.sin(a), c - R * 0.89 * math.cos(a)),
               fill=(30, 26, 22, 255), width=w)
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", int(size * 0.072))
    for k, txt in enumerate(["XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI"]):
        a = k * math.pi / 6
        x, y = c + R * 0.63 * math.sin(a), c - R * 0.63 * math.cos(a)
        d.text((x, y), txt, font=font, fill=(30, 26, 22, 255), anchor="mm")
    d.ellipse((c - R * 0.3, c - R * 0.3, c + R * 0.3, c + R * 0.3), outline=(200, 190, 165, 255), width=3)
    im.save(path)
    return path


def face_paths(out_dir):
    return {f[5:-4]: os.path.join(out_dir, f) for f in sorted(os.listdir(out_dir)) if f.startswith("face_")}


if __name__ == "__main__":       # python3 assets_lib.py <faces dir>   (PIL is not available inside Blender)
    import sys
    print(make_faces(sys.argv[1]))
    print(make_clock(os.path.join(sys.argv[1], "clock.png")))
