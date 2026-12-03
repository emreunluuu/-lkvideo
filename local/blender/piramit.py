"""Piramitler Shorts — Blender sahneleri (çevre, taşlar, kamera hareketleri).

İnsan figürleri burada yok: yakın plan işçi görüntüleri ComfyUI'dan gelir (local/comfyui/README.md).
Çıktı: PNG kare klasörü -> script.json'da sahnenin "clip" alanı.

Kullanım (Windows, Blender PATH'teyse):
  blender -b -P local/blender/piramit.py -- --sahne giza --sure 7 --out videos/piramitler-nasil-yapildi/clips/1
  blender -b -P local/blender/piramit.py -- --sahne hepsi --taslak       # hızlı kontrol
Sahneler: giza, insa, nil, kizak, rampa, son
--motor cycles (varsayılan, RTX'te OptiX) | eevee ; --taslak: 540x960, az örnek
"""
import argparse, math, random, sys
from pathlib import Path

import bpy
from mathutils import Vector

FPS = 30
BASE, HEIGHT = 230.0, 146.6          # Büyük Piramit: taban ~230 m, özgün yükseklik ~146,6 m
SURELER = {"giza": 6.5, "insa": 8.5, "nil": 9.5, "kizak": 8.5, "rampa": 9.0, "son": 7.0}  # script.json'a göre yaklaşık


# ---------------------------------------------------------------- temel
def temizle():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def ayar(args, sure):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = (540, 960) if args.taslak else (1080, 1920)
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 1, max(1, int(round(sure * FPS)))
    if args.motor == "eevee":
        sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
    else:
        sc.render.engine = "CYCLES"
        sc.cycles.samples = 16 if args.taslak else 128
        sc.cycles.use_denoising = True
        try:  # NVIDIA RTX: OptiX
            pr = bpy.context.preferences.addons["cycles"].preferences
            for typ in ("OPTIX", "CUDA"):
                try:
                    pr.compute_device_type = typ
                    pr.get_devices()
                    if any(d.type == typ for d in pr.devices):
                        for d in pr.devices:
                            d.use = d.type == typ
                        sc.cycles.device = "GPU"
                        break
                except TypeError:
                    continue
        except Exception:
            pass
    sc.view_settings.view_transform = "AgX" if "AgX" in [v.identifier for v in bpy.types.ColorManagedViewSettings.bl_rna.properties["view_transform"].enum_items] else "Filmic"
    sc.view_settings.look = "None"
    sc.render.image_settings.file_format = "PNG"


def malzeme(ad, renk, puruz=.85, olcek=6.0, kontrast=.25, bump=.4):
    m = bpy.data.materials.new(ad)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = puruz
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = olcek
    nz.inputs["Detail"].default_value = 8
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    r = [c ** 2.2 for c in renk]      # sRGB -> doğrusal
    ramp.color_ramp.elements[0].color = (r[0] * (1 - kontrast), r[1] * (1 - kontrast), r[2] * (1 - kontrast), 1)
    ramp.color_ramp.elements[1].color = (min(1, r[0] * (1 + kontrast)), min(1, r[1] * (1 + kontrast)), min(1, r[2] * (1 + kontrast)), 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def gokyuzu(gunes_yuks=8.0, gunes_aci=110.0, sis=0.0006):
    w = bpy.data.worlds.new("Dunya")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    sky = nt.nodes.new("ShaderNodeTexSky")
    for tip in ("MULTIPLE_SCATTERING", "NISHITA", "HOSEK_WILKIE"):
        try:
            sky.sky_type = tip
            break
        except TypeError:
            continue
    if hasattr(sky, "sun_elevation"):
        sky.sun_elevation = math.radians(gunes_yuks)
        sky.sun_rotation = math.radians(gunes_aci)
    if hasattr(sky, "dust_density"):
        sky.dust_density = 3.0       # çöl tozu
    bg = nt.nodes["Background"]
    bg.inputs["Strength"].default_value = .35
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    if sis > 0 and SIS:              # dünya hacmi: çok yavaş, varsayılan kapalı
        vol = nt.nodes.new("ShaderNodeVolumePrincipled")
        vol.inputs["Density"].default_value = sis
        vol.inputs["Color"].default_value = (1.0, .82, .62, 1)
        nt.links.new(vol.outputs["Volume"], nt.nodes["World Output"].inputs["Volume"])
    sun = bpy.data.lights.new("Gunes", "SUN")
    sun.energy = 2.2 if gunes_yuks > 15 else 3.5
    # yüksek güneşte pozlamayı kıs (AgX beyaza yanmasın)
    bpy.context.scene.view_settings.exposure = -1.6 if gunes_yuks > 15 else -.3
    sun.angle = math.radians(1.5)
    sun.color = (1.0, .78, .55) if gunes_yuks < 15 else (1.0, .93, .82)
    o = bpy.data.objects.new("Gunes", sun)
    bpy.context.collection.objects.link(o)
    o.rotation_euler = (math.radians(90 - gunes_yuks), 0, math.radians(gunes_aci + 180))


def nesne(ad, mesh, mat=None):
    o = bpy.data.objects.new(ad, mesh)
    bpy.context.collection.objects.link(o)
    if mat:
        o.data.materials.append(mat)
    return o


def kutu(ad, boy, konum, mat=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=konum)
    o = bpy.context.object
    o.name = ad
    o.scale = boy
    if mat:
        o.data.materials.append(mat)
    return o


def col(boyut=6000, detay=7, guc=6.0, renk=(.78, .58, .36)):
    bpy.ops.mesh.primitive_plane_add(size=boyut)
    o = bpy.context.object
    o.name = "Col"
    md = o.modifiers.new("alt", "SUBSURF")
    md.subdivision_type = "SIMPLE"
    md.levels = md.render_levels = detay
    tx = bpy.data.textures.new("kumul", "CLOUDS")
    tx.noise_scale = 220
    d = o.modifiers.new("kumul", "DISPLACE")
    d.texture, d.strength = tx, guc
    o.data.materials.append(malzeme("Kum", renk, puruz=.95, olcek=.8, kontrast=.12, bump=.15))
    return o


def piramit(ad, taban, yuks, konum=(0, 0, 0), mat=None):
    """Kaplama taşlı düz yüzeyli piramit (4 kenarlı koni)."""
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=taban / math.sqrt(2), depth=yuks,
                                    location=(konum[0], konum[1], konum[2] + yuks / 2))
    o = bpy.context.object
    o.name = ad
    o.rotation_euler[2] = math.radians(45)
    if mat:
        o.data.materials.append(mat)
    return o


def basamakli(ad, taban, yuks, katman, konum=(0, 0, 0), mat=None, tepe=None):
    """Taş sıralarından oluşan çekirdek: her katman ayrı nesne (animasyon için)."""
    kats = []
    h = yuks / katman
    tepe = tepe or yuks
    for k in range(katman):
        s = taban * (1 - h * k / tepe)
        if s < h:
            break
        o = kutu(f"{ad}_{k:03}", (s, s, h * .98), (konum[0], konum[1], konum[2] + h * (k + .5)), mat)
        kats.append(o)
    return kats


def kamera(ad="Kamera", lens=24):
    c = bpy.data.cameras.new(ad)
    c.lens = lens
    c.clip_end = 20000
    o = bpy.data.objects.new(ad, c)
    bpy.context.collection.objects.link(o)
    bpy.context.scene.camera = o
    hedef = bpy.data.objects.new("Hedef", None)
    bpy.context.collection.objects.link(hedef)
    t = o.constraints.new("TRACK_TO")
    t.target = hedef
    t.track_axis, t.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    return o, hedef


def anahtar(o, kare, konum):
    o.location = konum
    o.keyframe_insert("location", frame=kare)


def yumusak():
    for a in bpy.data.actions:
        try:
            egriler = a.fcurves
        except AttributeError:          # Blender 5: katmanlı eylemler
            egriler = [f for l in a.layers for s in l.strips for cb in s.channelbags for f in cb.fcurves]
        for f in egriler:
            for k in f.keyframe_points:
                k.interpolation = "BEZIER"
                k.easing = "EASE_IN_OUT"


def gize_ucleme(kaplama, cekirdek):
    """Keops (Büyük), Kefren, Mikerinos — gerçek konumlara yakın diziliş (m)."""
    piramit("Keops", BASE, HEIGHT, (0, 0, 0), kaplama)
    piramit("Kefren", 215, 143.5, (-330, -400, 8), kaplama)
    piramit("Mikerinos", 105, 65, (-560, -830, 4), cekirdek)


# ---------------------------------------------------------------- sahneler
def s_giza(n, son=False):
    """Açılış: şafakta alçaktan Büyük Piramit'e itme. son=True: kapanışta geri çekilme."""
    gokyuzu(gunes_yuks=5 if not son else 3, gunes_aci=95, sis=.0009)
    col()
    gize_ucleme(MAL["kaplama"], MAL["cekirdek"])
    cam, h = kamera(lens=20)
    a, b = Vector((260, 520, 3.0)), Vector((150, 290, 12.0))
    if son:
        a, b = b, Vector((420, 900, 60.0))
    anahtar(cam, 1, a); anahtar(cam, n, b)
    anahtar(h, 1, (0, 0, 55)); anahtar(h, n, (0, 0, 70 if not son else 40))


def s_insa(n):
    """Katmanlar sırayla yerine kayıyor, sonunda kaplama beliriyor; kamera yörüngede."""
    gokyuzu(gunes_yuks=25, gunes_aci=140, sis=.0004)
    col()
    kats = basamakli("Sira", BASE, HEIGHT, 48, mat=MAL["cekirdek"])
    bitis = int(n * .8)
    for k, o in enumerate(kats):
        hedef = o.location.copy()
        t0 = 1 + int(bitis * k / len(kats))
        yon = Vector((1, 0, 0)) if k % 2 == 0 else Vector((0, 1, 0))
        anahtar(o, t0, hedef + yon * 140 + Vector((0, 0, 30)))
        o.hide_render = True; o.keyframe_insert("hide_render", frame=1)
        o.hide_render = False; o.keyframe_insert("hide_render", frame=t0)
        anahtar(o, t0 + 14, hedef)
    kap = piramit("Kaplama", BASE * 1.004, HEIGHT * 1.002, mat=MAL["kaplama"])
    kap.hide_render = True; kap.keyframe_insert("hide_render", frame=1)
    kap.hide_render = False; kap.keyframe_insert("hide_render", frame=bitis + 16)
    cam, h = kamera(lens=22)
    R = 420
    for i in range(0, n + 1, 10):
        a = math.radians(30 + 50 * i / n)
        anahtar(cam, max(1, i), (R * math.cos(a), R * math.sin(a), 60 + 40 * i / n))
    anahtar(h, 1, (0, 0, 40)); anahtar(h, n, (0, 0, 60))


def s_nil(n):
    """Nil'de kaplama taşı taşıyan tekne; Tura'dan Gize'ye (taşlar teknenin yanına bağlı)."""
    gokyuzu(gunes_yuks=18, gunes_aci=200, sis=.0012)
    bpy.ops.mesh.primitive_plane_add(size=4000)
    su = bpy.context.object; su.name = "Nil"
    m = bpy.data.materials.new("Su"); m.use_nodes = True
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (.04, .12, .11, 1)
    bs.inputs["Roughness"].default_value = .06
    nt = m.node_tree
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = .6; wv.inputs["Distortion"].default_value = 6
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .08
    nt.links.new(wv.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    su.data.materials.append(m)
    for y in (-180, 180):          # kıyılar + palmiyeler (basit)
        k = kutu("Kiyi", (4000, 260, 6), (0, y * 1.7, 1.5), MAL["kum"])
        for i in range(40):
            x = random.uniform(-900, 900)
            kutu("Govde", (.6, .6, 9), (x, y * 1.15 + random.uniform(-20, 20), 8), MAL["ahsap"])
            bpy.ops.mesh.primitive_uv_sphere_add(radius=3.2, location=(x, y * 1.15, 13))
            bpy.context.object.scale.z = .45
            bpy.context.object.data.materials.append(MAL["yaprak"])
    tekne = kutu("Tekne", (30, 7, 2.2), (0, 0, .6), MAL["ahsap"])
    bev = tekne.modifiers.new("yuvarla", "BEVEL"); bev.width = 1.2; bev.segments = 3
    for i, x in enumerate((-9, 0, 9)):
        kutu(f"Tas{i}", (5.5, 2.4, 2.4), (x, 0, 2.9), MAL["kaplama"])
    direk = kutu("Direk", (.4, .4, 16), (0, 0, 9), MAL["ahsap"])
    yelken = kutu("Yelken", (.15, 9, 11), (.5, 0, 10), MAL["keten"])
    for o in (tekne, direk, yelken, *[bpy.data.objects[f"Tas{i}"] for i in range(3)]):
        loc = o.location.copy()
        anahtar(o, 1, loc); anahtar(o, n, loc + Vector((42, 0, 0)))
    piramit("UzakKeops", BASE, HEIGHT, (2600, 900, 0), MAL["kaplama"])
    cam, h = kamera(lens=28)
    anahtar(cam, 1, (-40, -34, 5)); anahtar(cam, n, (30, -30, 8))
    anahtar(h, 1, (0, 0, 3)); anahtar(h, n, (42, 0, 3))


def s_kizak(n):
    """Kızak üzerinde dev blok; önü ıslatılmış koyu kum şeridi. İşçiler ComfyUI'dan bindirilir."""
    gokyuzu(gunes_yuks=35, gunes_aci=150, sis=.0008)
    col(boyut=2000, guc=.25)
    islak = kutu("IslakKum", (60, 6, .05), (30, 0, .16), MAL["islak"])
    kizak = kutu("Kizak", (6, 2.6, .35), (0, 0, .35), MAL["ahsap"])
    for y in (-1.2, 1.2):
        kutu("Kosuk", (6.4, .3, .3), (0, y, .15), MAL["ahsap"])
    blok = kutu("Blok", (4.2, 2.2, 2.2), (0, 0, 1.65), MAL["cekirdek"])
    halat = []
    for y in (-.8, .8):
        bpy.ops.mesh.primitive_cylinder_add(radius=.06, depth=22, location=(14, y, .8), rotation=(0, math.radians(90), 0))
        bpy.context.object.data.materials.append(MAL["halat"]); halat.append(bpy.context.object)
    hareketli = [kizak, blok, *halat] + [o for o in bpy.data.objects if o.name.startswith("Kosuk")]
    for o in hareketli:
        loc = o.location.copy(); anahtar(o, 1, loc); anahtar(o, n, loc + Vector((6, 0, 0)))
    piramit("Arka", BASE, HEIGHT, (600, 500, 0), MAL["cekirdek"])
    cam, h = kamera(lens=30)
    anahtar(cam, 1, (-10, -19, 2.4)); anahtar(cam, n, (6, -17, 3.0))
    anahtar(h, 1, (1, 0, 1.4)); anahtar(h, n, (8, 0, 1.4))


def s_rampa(n):
    """Yarım piramit + üç rampa teorisi (düz / sarmal / iç). Kamera yörüngede yükselir."""
    gokyuzu(gunes_yuks=40, gunes_aci=160, sis=.0004)
    col()
    basamakli("Yari", BASE, HEIGHT * .55, 26, mat=MAL["cekirdek"], tepe=HEIGHT)
    ust = HEIGHT * .55
    bpy.ops.mesh.primitive_cube_add(size=1)
    r = bpy.context.object; r.name = "DuzRampa"
    L = 520
    r.scale = (L, 30, 1); r.location = (BASE / 2 + L / 2 * math.cos(math.atan(ust / L)), 0, ust / 2)
    r.rotation_euler[1] = -math.atan(ust / L)
    r.data.materials.append(MAL["kerpic"])
    t3 = n // 3
    for nm, a, b in (("DuzRampa", 1, t3),):
        o = bpy.data.objects[nm]
        o.hide_render = False; o.keyframe_insert("hide_render", frame=a)
        o.hide_render = True; o.keyframe_insert("hide_render", frame=b)
    # sarmal rampa: dış yüzeyleri saran eğik şerit
    pts, tur = [], 1.6
    for i in range(121):
        u = i / 120
        z = ust * u
        s = BASE / 2 * (1 - z / HEIGHT) + 6
        a = 2 * math.pi * tur * u
        c, si = math.cos(a), math.sin(a)
        m_ = max(abs(c), abs(si))
        pts.append((s * c / m_, s * si / m_, z))
    cu = bpy.data.curves.new("Sarmal", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0; cu.extrude = 0
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for p_, q in zip(sp.points, pts):
        p_.co = (*q, 1)
    cu.bevel_mode = "OBJECT" if False else cu.bevel_mode
    cu.extrude, cu.bevel_depth = 0, 4
    so = nesne("SarmalRampa", cu, MAL["kerpic"])
    so.hide_render = True; so.keyframe_insert("hide_render", frame=1)
    so.hide_render = False; so.keyframe_insert("hide_render", frame=t3)
    so.hide_render = True; so.keyframe_insert("hide_render", frame=2 * t3)
    # iç rampa: piramidin içinde parlak çizgi (x-ray hissi için kesit yerine ışıklı şerit)
    em = bpy.data.materials.new("Isik"); em.use_nodes = True
    e = em.node_tree.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (1, .6, .2, 1); e.inputs["Strength"].default_value = 30
    em.node_tree.links.new(e.outputs[0], em.node_tree.nodes["Material Output"].inputs[0])
    cu2 = cu.copy(); cu2.bevel_depth = 2.5
    for p_ in cu2.splines[0].points:
        x, y, z, w = p_.co; p_.co = (x * .82, y * .82, z, 1)
    io = nesne("IcRampa", cu2, em)
    io.hide_render = True; io.keyframe_insert("hide_render", frame=1)
    io.hide_render = False; io.keyframe_insert("hide_render", frame=2 * t3)
    cam, h = kamera(lens=22)
    R = 360
    for i in range(0, n + 1, 10):
        a = math.radians(-50 + 100 * i / n)
        anahtar(cam, max(1, i), (R * math.cos(a), R * math.sin(a), 90 + 110 * i / n))
    anahtar(h, 1, (0, 0, 40)); anahtar(h, n, (0, 0, 40))


SAHNE = {"giza": s_giza, "insa": s_insa, "nil": s_nil, "kizak": s_kizak, "rampa": s_rampa,
         "son": lambda n: s_giza(n, son=True)}
MAL = {}
SIS = False


def malzemeler():
    MAL.update({
        "kaplama": malzeme("TuraKirectasi", (.92, .86, .74), puruz=.55, olcek=3, kontrast=.08, bump=.08),
        "cekirdek": malzeme("Cekirdek", (.70, .55, .38), puruz=.9, olcek=1.2, kontrast=.25, bump=.5),
        "kum": malzeme("Kum2", (.78, .6, .38), puruz=.95, olcek=1, kontrast=.1),
        "islak": malzeme("IslakKum", (.36, .25, .15), puruz=.35, olcek=4, kontrast=.15),
        "ahsap": malzeme("Ahsap", (.36, .22, .12), puruz=.7, olcek=14, kontrast=.3),
        "halat": malzeme("Halat", (.55, .45, .3), puruz=.95, olcek=40),
        "keten": malzeme("Keten", (.9, .86, .76), puruz=.9, olcek=20, kontrast=.05),
        "yaprak": malzeme("Yaprak", (.12, .25, .08), puruz=.8, olcek=10),
        "kerpic": malzeme("Kerpic", (.55, .42, .3), puruz=.95, olcek=2, kontrast=.2),
    })


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--sahne", default="hepsi")
    ap.add_argument("--sure", type=float, help="saniye (varsayılan: SURELER)")
    ap.add_argument("--out", help="kare klasörü (varsayılan: videos/piramitler-nasil-yapildi/clips/<sahne>)")
    ap.add_argument("--motor", default="cycles", choices=["cycles", "eevee"])
    ap.add_argument("--taslak", action="store_true")
    ap.add_argument("--kare", type=int, help="sadece bu kareyi çiz (kontrol)")
    ap.add_argument("--blend", action="store_true", help=".blend dosyasını da kaydet (elle düzenlemek için)")
    a = ap.parse_args(argv)
    kok = Path(__file__).resolve().parents[2] / "videos" / "piramitler-nasil-yapildi" / "clips"
    for ad in (SAHNE if a.sahne == "hepsi" else [a.sahne]):
        random.seed(7)
        temizle()
        sure = a.sure or SURELER[ad]
        ayar(a, sure)
        malzemeler()
        n = bpy.context.scene.frame_end
        SAHNE[ad](n)
        yumusak()
        out = Path(a.out) if a.out and a.sahne != "hepsi" else kok / ad
        out.mkdir(parents=True, exist_ok=True)
        if a.blend:
            bpy.ops.wm.save_as_mainfile(filepath=str(out / f"{ad}.blend"))
        sc = bpy.context.scene
        if a.kare:
            sc.frame_set(a.kare)
            sc.render.filepath = str(out / f"kontrol_{a.kare:05}.png")
            bpy.ops.render.render(write_still=True)
        else:
            sc.render.filepath = str(out / "kare_")    # kare_0001.png …
            bpy.ops.render.render(animation=True)
        print(f"[piramit] {ad}: {out}")


if __name__ == "__main__":
    main()
