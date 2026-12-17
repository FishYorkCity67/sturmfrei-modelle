# -*- coding: utf-8 -*-
"""
Sturmfrei – Export der Modelle aus Blender.

Kommandozeile (aus dem Repo-Ordner):
    blender -b blender/sturmfrei_modelle.blend --python scripts/export_models.py -- [Optionen]

Optionen (alles nach „--“):
    --ohne-vorschau   keine Vorschaubilder
    --nur id,id,...   Vorschaubilder nur für diese Modelle (JSON wird immer komplett geschrieben)

Pro Modell-Collection (Eigenschaft „sturmfrei_id“, Name = id):
  * alle Mesh-Objekte, Modifier angewendet (evaluated mesh), trianguliert (loop_triangles)
  * Objekt-Transformation eingerechnet; Ursprung = Instancing-Offset der Collection
    (in der .blend stehen die Modelle in einem Raster nebeneinander)
  * Dreiecke nach Material gruppiert → „teile“; mat = Materialname vor dem Punkt
    (Blender erlaubt jeden Namen nur einmal, darum heißen die Varianten z. B. „holz.eiche“),
    farbe = Base Color (sRGB als #rrggbb), emit = Custom Property „emit“ am Material
  * Normalen pro Ecke so, wie Blender sie zeigt (corner_normals: Smooth/Flat und scharfe Kanten)
  * pos in Millimetern, nor −127…127, uv × 1000 – alles ganze Zahlen; idx gegen den Uhrzeigersinn
  * Ecken mit gleichen gerundeten Werten werden zusammengelegt; Dreiecke, die beim Runden
    auf mm zu einer Linie werden, fallen weg
  * Grenzen (Dreiecke, Materialien, Maße, Lage, Dateigröße) prüft check_models.py;
    jede Überschreitung wird als WARNUNG ausgegeben

Schreibt models/<id>.json, models.json und previews/<id>.png.
"""
import contextlib
import io
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector


def _skripte():
    f = globals().get("__file__")
    if f and os.path.isfile(f):
        return os.path.dirname(os.path.abspath(f))
    return os.path.join(os.path.expanduser("~"), "sturmfrei-modelle", "scripts")


SKRIPTE = _skripte()
if SKRIPTE not in sys.path:
    sys.path.insert(0, SKRIPTE)

import check_models  # noqa: E402
import spez  # noqa: E402

FORMAT_VERSION = 1


def repo_ordner():
    return os.environ.get("STURMFREI_REPO") or os.path.dirname(SKRIPTE)


def modell_collections(ids=None):
    out = [c for c in bpy.data.collections if c.get("sturmfrei_id")]
    if ids:
        out = [c for c in out if c.name in ids]
    reihe = {mid: i for i, mid in enumerate(spez.REIHENFOLGE)}
    out.sort(key=lambda c: reihe.get(c.name, 10 ** 6))
    return out


# ------------------------------------------------------------------------------
# Lesen
# ------------------------------------------------------------------------------


def _lin_zu_srgb(c):
    c = max(0.0, min(1.0, c))
    return c * 12.92 if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def material_info(mat):
    """(Typ, Farbe #rrggbb, emit, rau oder None)."""
    if mat is None:
        return "plastik", "#ff00ff", 0, None
    typ = mat.name.split(".")[0]
    farbe = mat.get("farbe")
    if not farbe:
        rgb = None
        nt = getattr(mat, "node_tree", None)
        if nt is not None:
            for n in nt.nodes:
                if n.type == 'BSDF_PRINCIPLED':
                    rgb = tuple(n.inputs["Base Color"].default_value)[:3]
                    break
        if rgb is None:
            rgb = tuple(mat.diffuse_color)[:3]
        farbe = "#" + "".join("%02x" % int(round(_lin_zu_srgb(c) * 255)) for c in rgb)
    emit = round(float(mat.get("emit", 0.0)), 2)
    if emit == int(emit):
        emit = int(emit)
    rau = mat.get("rau")
    rau = None if rau is None else round(float(rau), 2)
    return typ, farbe, emit, rau


def _z(x, lo, hi):
    return max(lo, min(hi, x))


def modell_lesen(coll, dg):
    mid = coll["sturmfrei_id"]
    info = spez.SPEZ.get(mid, {})
    off = Vector(coll.instance_offset)
    teile = {}
    reihenfolge = []
    weg = 0
    for obj in sorted(coll.all_objects, key=lambda o: o.name):
        if obj.type != 'MESH':
            continue
        ev = obj.evaluated_get(dg)
        me = ev.to_mesh()
        try:
            me.calc_loop_triangles()
            mw = Matrix.Translation(-off) @ obj.matrix_world
            nm = mw.to_3x3().inverted_safe().transposed()
            spiegel = mw.determinant() < 0
            cn = me.corner_normals
            uvl = me.uv_layers.active
            verts, loops = me.vertices, me.loops
            ao_attr = me.color_attributes.get("ao")
            ao_punkt = ao_attr is not None and ao_attr.domain == 'POINT'
            slots = [s.material for s in obj.material_slots]
            for tri in me.loop_triangles:
                mat = slots[tri.material_index] if tri.material_index < len(slots) else None
                key = mat.name if mat else "_ohne"
                if key not in teile:
                    typ, farbe, emit, rau = material_info(mat)
                    teile[key] = {"mat": typ, "farbe": farbe, "emit": emit,
                                  "pos": [], "nor": [], "uv": [], "idx": [], "_map": {}, "_ao": []}
                    if rau is not None:
                        teile[key]["rau"] = rau
                    reihenfolge.append(key)
                t = teile[key]
                schluessel = []
                aos = []
                for li in tri.loops:
                    vi = loops[li].vertex_index
                    p = mw @ verts[vi].co
                    n = (nm @ Vector(cn[li].vector)).normalized()
                    uv = uvl.data[li].uv if uvl else (0.0, 0.0)
                    schluessel.append((
                        int(round(p.x * 1000)), int(round(p.y * 1000)), int(round(p.z * 1000)),
                        _z(int(round(n.x * 127)), -127, 127), _z(int(round(n.y * 127)), -127, 127),
                        _z(int(round(n.z * 127)), -127, 127),
                        int(round(uv[0] * 1000)), int(round(uv[1] * 1000))))
                    if ao_attr is not None:
                        c = ao_attr.data[vi if ao_punkt else li].color
                        aos.append(_z(int(round(c[0] * 255)), 0, 255))
                    else:
                        aos.append(255)
                if spiegel:
                    schluessel.reverse()
                    aos.reverse()
                a, b, c = (s[:3] for s in schluessel)
                if check_models._dreieck_normale(a, b, c) == (0, 0, 0):
                    weg += 1
                    continue
                for s, ao in zip(schluessel, aos):
                    i = t["_map"].get(s)
                    if i is None:
                        i = len(t["_map"])
                        t["_map"][s] = i
                        t["pos"].extend(s[0:3])
                        t["nor"].extend(s[3:6])
                        t["uv"].extend(s[6:8])
                        t["_ao"].append(ao)
                    t["idx"].append(i)
        finally:
            ev.to_mesh_clear()
    liste = []
    for key in reihenfolge:
        t = teile[key]
        del t["_map"]
        ao = t.pop("_ao")
        # AO nur, wenn gebacken, und nicht für leuchtende Teile (emit > 0)
        neu = {"mat": t["mat"], "farbe": t["farbe"], "emit": t["emit"]}
        if "rau" in t:
            neu["rau"] = t["rau"]
        for k in ("pos", "nor", "uv", "idx"):
            neu[k] = t[k]
        if any(a < 255 for a in ao) and not t["emit"]:
            neu["ao"] = ao
        if neu["idx"]:
            liste.append(neu)
    pos = [p for t in liste for p in t["pos"]]
    if pos:
        xs, ys, zs = pos[0::3], pos[1::3], pos[2::3]
        box = [min(xs), min(ys), min(zs), max(xs), max(ys), max(zs)]
    else:
        box = [0] * 6
    m = {"id": mid, "name": info.get("name", mid),
         "groesse": [round((box[3] - box[0]) / 1000, 3), round((box[4] - box[1]) / 1000, 3),
                     round((box[5] - box[2]) / 1000, 3)],
         "dreiecke": sum(len(t["idx"]) // 3 for t in liste),
         "teile": liste}
    return m, weg


def punkte_lesen():
    """Andockpunkte der beweglichen Teile (für die README), in Metern relativ zum Modell-Ursprung."""
    out = {}
    for coll in modell_collections():
        p = coll.get("punkte")
        if p:
            out[coll.name] = {k: [round(float(c), 4) for c in v] for k, v in p.to_dict().items()}
    return out


# ------------------------------------------------------------------------------
# JSON
# ------------------------------------------------------------------------------


def _dump(x):
    return json.dumps(x, ensure_ascii=False, separators=(",", ":"))


def _schreiben(pfad, text):
    json.loads(text)
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, "w", encoding="utf-8", newline="\n") as f:
        f.write(text if text.endswith("\n") else text + "\n")


def sammel_json(modelle):
    zeilen = [_dump(m["id"]) + ":" + _dump(m) for m in modelle]
    return ('{"version":%d,"spiel":"sturmfrei","models":{\n' % FORMAT_VERSION
            + ",\n".join(zeilen) + "\n}}\n")


def export_json(repo=None, warnen=True):
    repo = repo or repo_ordner()
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    modelle, weg = [], {}
    for coll in modell_collections():
        m, w = modell_lesen(coll, dg)
        modelle.append(m)
        if w:
            weg[m["id"]] = w
        _schreiben(os.path.join(repo, "models", m["id"] + ".json"), _dump(m))
    # pro Datei (models.json für die alten Modelle, models_<gruppe>.json für neue)
    dateien = {}
    for m in modelle:
        dateien.setdefault(spez.SPEZ.get(m["id"], {}).get("datei", "models.json"), []).append(m)
    roh_gesamt = 0
    alle_daten = {"version": FORMAT_VERSION, "spiel": "sturmfrei", "models": {}}
    gesamt = []
    for name, liste in dateien.items():
        text = sammel_json(liste)
        _schreiben(os.path.join(repo, name), text)
        groesse = len(text.encode("utf-8"))
        roh_gesamt += groesse
        if groesse > spez.MAX_JSON_BYTES:
            gesamt.append("%s ist %.2f MB (höchstens 3 MB)" % (name, groesse / 1e6))
        alle_daten["models"].update(json.loads(text)["models"])
    with open(os.path.join(repo, "andockpunkte.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(punkte_lesen(), f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    daten = alle_daten
    ergebnisse, gesamt2, fehlen = check_models.alle_pruefen(daten, None)
    gesamt += gesamt2
    roh = b"x" * roh_gesamt
    tris = sum(m["dreiecke"] for m in modelle)
    fehler = {mid: e[0] for mid, e in ergebnisse.items() if e[0]}
    if warnen:
        for mid, f in fehler.items():
            print("WARNUNG %s: %s" % (mid, "; ".join(f)))
        for g in gesamt:
            print("WARNUNG:", g)
    return {
        "modelle": len(modelle), "dreiecke": tris, "bytes": len(roh),
        "bytes_pro_dreieck": round(len(roh) / tris, 1) if tris else 0,
        "weggefallen": weg,
        "fehler": fehler,
        "hinweise": {mid: e[1] for mid, e in ergebnisse.items() if e[1]},
        "gesamt": gesamt, "fehlen": fehlen,
        "tabelle": check_models.tabelle(daten, ergebnisse),
        "werte": {mid: e[2] for mid, e in ergebnisse.items()},
    }


# ------------------------------------------------------------------------------
# Vorschaubilder: dunkler Raum, warmes Licht wie von einer Stehlampe
# ------------------------------------------------------------------------------

VORSCHAU = {
    "aufloesung": 512,
    "welt": "#0b0a09",          # fast schwarzer Hintergrund mit einem Hauch Umgebungslicht
    "welt_kraft": 0.8,
    "boden": "#1f1b18",
    "wand": "#27221e",
    "decke": "#221e1b",
    "lampe_farbe": "#ffcf9c",   # Glühlampe hinter einem Stoffschirm (~3000 K)
    "lampe_kraft": 80.0,        # Watt pro m² Abstand
    "lampe_kegel": 62.0,        # Grad: der Schirm bündelt das Licht, der Raum dahinter bleibt dunkel
    "fuell_farbe": "#ffe2c4",
    "fuell_anteil": 0.06,
    "sichtwinkel": 34.0,        # Grad
}

# Blickwinkel der Vorschau (Grad ab vorne, positiv = von rechts); schmale, lange Modelle eher von der Seite
VORSCHAU_AZ = {"fahrrad": 64}


def _hex_lin(h):
    h = h.lstrip("#")
    return tuple((lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255)
                 for i in (0, 2, 4))


def _studio_material(name, farbe, rau=0.85):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    try:
        mat.use_nodes = True
    except (AttributeError, TypeError):
        pass
    mat.use_backface_culling = True
    for n in mat.node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED':
            n.inputs["Base Color"].default_value = (*_hex_lin(farbe), 1)
            n.inputs["Roughness"].default_value = rau
    return mat


def _ebene(name, ecken, mat, coll):
    me = bpy.data.meshes.get(name)
    if me is None:
        me = bpy.data.meshes.new(name)
        me.from_pydata(ecken, [], [(0, 1, 2, 3)])
        me.materials.append(mat)
    ob = bpy.data.objects.get(name) or bpy.data.objects.new(name, me)
    if ob.name not in coll.objects:
        coll.objects.link(ob)
    return ob


def studio():
    sc = bpy.context.scene
    coll = bpy.data.collections.get("_Studio") or bpy.data.collections.new("_Studio")
    if coll.name not in sc.collection.children:
        sc.collection.children.link(coll)

    def objekt(name, data):
        ob = bpy.data.objects.get(name) or bpy.data.objects.new(name, data)
        if ob.name not in coll.objects:
            coll.objects.link(ob)
        return ob

    cam_data = bpy.data.cameras.get("_Vorschau-Kamera") or bpy.data.cameras.new("_Vorschau-Kamera")
    cam_data.type = 'PERSP'
    cam_data.angle = math.radians(VORSCHAU["sichtwinkel"])
    cam_data.clip_start = 0.005
    cam_data.clip_end = 300.0
    cam = objekt("_Vorschau-Kamera", cam_data)

    l_data = bpy.data.lights.get("_Stehlampe")
    if l_data is not None and l_data.type != 'SPOT':
        l_data.type = 'SPOT'
        l_data = bpy.data.lights["_Stehlampe"]          # nach dem Typwechsel neu holen (andere Klasse)
    l_data = l_data or bpy.data.lights.new("_Stehlampe", 'SPOT')
    l_data.color = _hex_lin(VORSCHAU["lampe_farbe"])
    l_data.spot_size = math.radians(VORSCHAU["lampe_kegel"])
    l_data.spot_blend = 0.75
    lampe = objekt("_Stehlampe", l_data)
    f_data = bpy.data.lights.get("_Fuelllicht") or bpy.data.lights.new("_Fuelllicht", 'POINT')
    f_data.color = _hex_lin(VORSCHAU["fuell_farbe"])
    fuell = objekt("_Fuelllicht", f_data)

    s = 400.0
    boden = _ebene("_Vorschau-Boden", [(-s, -s, -0.0005), (s, -s, -0.0005), (s, s, -0.0005), (-s, s, -0.0005)],
                   _studio_material("_Vorschau-Boden", VORSCHAU["boden"]), coll)
    wand = _ebene("_Vorschau-Wand", [(-s, 0.0005, -1), (s, 0.0005, -1), (s, 0.0005, 8), (-s, 0.0005, 8)],
                  _studio_material("_Vorschau-Wand", VORSCHAU["wand"]), coll)
    decke = _ebene("_Vorschau-Decke", [(-s, -s, 0.0005), (-s, s, 0.0005), (s, s, 0.0005), (s, -s, 0.0005)],
                   _studio_material("_Vorschau-Decke", VORSCHAU["decke"]), coll)
    for ob in (boden, wand, decke):
        ob.hide_select = True

    welt = bpy.data.worlds.get("_Vorschau-Welt") or bpy.data.worlds.new("_Vorschau-Welt")
    try:
        welt.use_nodes = True
    except (AttributeError, TypeError):
        pass
    welt.color = _hex_lin(VORSCHAU["welt"])
    if welt.node_tree:
        for n in welt.node_tree.nodes:
            if n.type == 'BACKGROUND':
                n.inputs["Color"].default_value = (*_hex_lin(VORSCHAU["welt"]), 1)
                n.inputs["Strength"].default_value = VORSCHAU["welt_kraft"]
    sc.world = welt

    r = sc.render
    r.engine = 'BLENDER_EEVEE'
    r.resolution_x = r.resolution_y = VORSCHAU["aufloesung"]
    r.resolution_percentage = 100
    r.film_transparent = False
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGB'
    for prop in r.bl_rna.properties:                     # keine Pfade/Rechnernamen in die PNGs
        if prop.identifier.startswith("use_stamp"):
            try:
                setattr(r, prop.identifier, False)
            except (AttributeError, TypeError):
                pass
    try:
        sc.view_settings.view_transform = 'AgX'
        sc.view_settings.look = 'None'
    except TypeError:
        sc.view_settings.view_transform = 'Standard'
    sc.view_settings.exposure = 0.0
    try:
        sc.eevee.taa_render_samples = 48
    except AttributeError:
        pass
    sc.camera = cam
    return {"cam": cam, "lampe": lampe, "fuell": fuell, "boden": boden, "wand": wand, "decke": decke}


def _grenzen(objekte):
    pts = [o.matrix_world @ Vector(c) for o in objekte for c in o.bound_box]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return mn, mx


def _blick(az, el):
    """Richtung vom Modell zur Kamera: az = 0 → genau von vorne (−Y), positiv = nach rechts (+X)."""
    az, el = math.radians(az), math.radians(el)
    return Vector((math.cos(el) * math.sin(az), -math.cos(el) * math.cos(az), math.sin(el)))


def vorschau_rendern(coll, pfad, st, alle, art=None, hinten=False):
    """Ein Vorschaubild von coll: schräg von vorne oben. hinten=True: zur Kontrolle von hinten (ohne Wand)."""
    for c in alle:
        c.hide_render = (c != coll)
    mid = coll.name
    if art is None:
        art = spez.SPEZ.get(mid, {}).get("art", "frei")
    objekte = [o for o in coll.all_objects if o.type == 'MESH' and len(o.data.vertices)]
    if not objekte:
        return
    mn, mx = _grenzen(objekte)
    mitte = (mn + mx) / 2
    dreh = 180 if hinten else 0
    if art == "decke":
        d = _blick(28 + dreh, -24)               # von vorne unten
    else:
        d = _blick(VORSCHAU_AZ.get(mid, 32) + dreh, 30)   # schräg von vorne oben (Kamera bei −Y, etwas rechts)
    rot = (-d).to_track_quat('-Z', 'Y')
    Rm = rot.to_matrix()
    rechts, oben, vor = Rm @ Vector((1, 0, 0)), Rm @ Vector((0, 1, 0)), Rm @ Vector((0, 0, -1))
    t = math.tan(math.radians(VORSCHAU["sichtwinkel"]) / 2) * 0.84
    ab = 0.05
    for x in (mn.x, mx.x):
        for y in (mn.y, mx.y):
            for z in (mn.z, mx.z):
                rel = Vector((x, y, z)) - mitte
                tiefe = rel.dot(vor)
                ab = max(ab, abs(rel.dot(rechts)) / t - tiefe, abs(rel.dot(oben)) / t - tiefe)
    cam, lampe, fuell = st["cam"], st["lampe"], st["fuell"]
    cam.rotation_euler = rot.to_euler()
    cam.location = mitte + d * ab
    # Stehlampe: links vorne, etwas über dem Modell; weiches Licht (großer Schirm)
    # bei der Leiter bleibt die Lampe unter der Decke, sonst wirft die Deckenplatte Schatten auf alles
    ld = _blick(-48 + dreh, {"decke": -10, "leiter": 10}.get(art, 34))
    lampe.location = mitte + ld * (0.85 * ab)
    lampe.rotation_euler = (-ld).to_track_quat('-Z', 'Y').to_euler()
    lampe.data.energy = VORSCHAU["lampe_kraft"] * ab * ab
    lampe.data.shadow_soft_size = 0.12 * ab
    fuell.location = mitte + _blick(40 + dreh, 10) * (1.2 * ab)
    fuell.data.energy = VORSCHAU["lampe_kraft"] * VORSCHAU["fuell_anteil"] * ab * ab
    fuell.data.shadow_soft_size = 0.5 * ab
    off = Vector(coll.instance_offset)
    st["boden"].location = (mitte.x, mitte.y, off.z)
    st["boden"].hide_render = art == "decke" or mx.z <= off.z + 0.002          # hängt unter dem Ursprung
    st["wand"].hide_render = art not in ("wand",) or hinten
    st["wand"].location = (mitte.x, off.y, off.z)
    st["decke"].hide_render = art not in ("decke", "leiter")
    st["decke"].location = (mitte.x, mitte.y, off.z + spez.DECKE)
    sc = bpy.context.scene
    sc.render.filepath = pfad
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with contextlib.redirect_stdout(io.StringIO()):
        bpy.ops.render.render(write_still=True)


class VorschauJob:
    """Rendert die Vorschaubilder Schritt für Schritt (ein Modell pro Aufruf)."""

    def __init__(self, repo=None, ids=None, ordner=None, hinten=False):
        self.repo = repo or repo_ordner()
        self.ordner = ordner or os.path.join(self.repo, "previews")
        self.hinten = hinten
        self.alle = modell_collections()
        self.liste = modell_collections(ids)
        self.i = 0
        self.st = studio()
        bpy.context.view_layer.update()
        self.fertig = []

    def schritt(self):
        if self.i >= len(self.liste):
            self.aufraeumen()
            return True
        coll = self.liste[self.i]
        vorschau_rendern(coll, os.path.join(self.ordner, coll.name + ".png"), self.st, self.alle,
                         hinten=self.hinten)
        self.fertig.append(coll.name)
        self.i += 1
        return False

    def aufraeumen(self):
        for c in self.alle:
            c.hide_render = False
        bpy.context.scene.render.filepath = "//../previews/"   # kein absoluter Pfad in der .blend


def uebersicht(ids, ziel, spalten=6, kachel=256, ordner=None):
    """Kontaktbogen aus <ordner>/<id>.png, Standard previews/ (zum Ansehen, nicht fürs Repo)."""
    import numpy as np
    ordner = ordner or os.path.join(repo_ordner(), "previews")
    bilder = []
    for mid in ids:
        p = os.path.join(ordner, mid + ".png")
        if not os.path.exists(p):
            continue
        img = bpy.data.images.load(p, check_existing=False)
        w, h = img.size
        px = np.empty(w * h * 4, dtype=np.float32)
        img.pixels.foreach_get(px)
        bpy.data.images.remove(img)
        px = px.reshape(h, w, 4)
        f = max(1, w // kachel)
        px = px[:h - h % f, :w - w % f].reshape(h // f, f, w // f, f, 4).mean(axis=(1, 3))
        bilder.append(px)
    if not bilder:
        return None
    spalten = min(spalten, len(bilder))
    zeilen = (len(bilder) + spalten - 1) // spalten
    kh, kw = bilder[0].shape[:2]
    bogen = np.zeros((zeilen * kh, spalten * kw, 4), dtype=np.float32)
    bogen[..., 3] = 1
    for i, b in enumerate(bilder):
        r, c = divmod(i, spalten)
        y0 = (zeilen - 1 - r) * kh                     # Blender-Bilder beginnen unten
        bogen[y0:y0 + kh, c * kw:(c + 1) * kw] = b
    out = bpy.data.images.new("_uebersicht", spalten * kw, zeilen * kh)
    out.pixels.foreach_set(bogen.ravel())
    out.filepath_raw = ziel
    out.file_format = 'PNG'
    out.save()
    bpy.data.images.remove(out)
    return ziel


def _private_woerter():
    """Was nicht in veröffentlichte Dateien gehört: das eigene Home-Verzeichnis, sein Name und der Benutzername
    (erst zur Laufzeit ermittelt, damit nichts davon im Skript steht)."""
    home = os.path.expanduser("~")
    woerter = {home, os.path.basename(home), os.path.dirname(home)}
    for name in ("USERNAME", "USER"):
        if os.environ.get(name):
            woerter.add(os.environ[name])
    # Cloud- und Programmdaten-Ordner: ihr erster Ordner unter dem Home-Verzeichnis
    for name in ("OneDrive", "APPDATA", "LOCALAPPDATA"):
        wert = os.environ.get(name, "").rstrip("\\/")
        if wert and wert.lower().startswith(home.lower() + os.sep.lower()):
            woerter.add(wert)
            woerter.add(os.path.relpath(wert, home).split(os.sep)[0])
    return sorted({w.encode("utf-8") for w in woerter if len(w) >= 3})


def blend_speichern(repo=None, pruef_kopie=None):
    """blender/sturmfrei_modelle.blend komprimiert speichern. Vorher den Ordner der Dateibrowser leeren (der steht
    sonst als absoluter Pfad in der Datei) und hinterher eine unkomprimierte Kopie nach privaten Pfaden absuchen.
    Gibt die Fundstellen zurück (leer = sauber)."""
    import re
    repo = repo or repo_ordner()
    for scr in bpy.data.screens:
        for area in scr.areas:
            for sp in area.spaces:
                if sp.type == 'FILE_BROWSER' and sp.params is not None:
                    sp.params.directory = ("x" * 700).encode()
                    sp.params.directory = b"//"
                    sp.params.filename = ""
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    bpy.context.scene.render.filepath = "//../previews/"
    ziel = os.path.join(repo, "blender", "sturmfrei_modelle.blend")
    os.makedirs(os.path.dirname(ziel), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=ziel, compress=True, relative_remap=True)
    funde = []
    if pruef_kopie:
        bpy.ops.wm.save_as_mainfile(filepath=pruef_kopie, compress=False, copy=True, relative_remap=True)
        with open(pruef_kopie, "rb") as f:
            daten = f.read()
        os.remove(pruef_kopie)
        for wort in _private_woerter():
            for mt in re.finditer(re.escape(wort), daten, re.I):
                funde.append(daten[max(0, mt.start() - 30):mt.start() + 50].decode("latin-1").replace("\x00", "."))
    return {"datei": ziel, "mb": round(os.path.getsize(ziel) / 1e6, 2), "funde": funde[:5]}


# ------------------------------------------------------------------------------
# Kommandozeile
# ------------------------------------------------------------------------------


def main(argv):
    args = argv[argv.index("--") + 1:] if "--" in argv else []
    ids = None
    if "--nur" in args:
        ids = set(args[args.index("--nur") + 1].split(","))
    repo = repo_ordner()
    erg = export_json(repo)
    print("models.json: %d Modelle, %d Dreiecke, %.2f MB (%.0f Byte/Dreieck)" % (
        erg["modelle"], erg["dreiecke"], erg["bytes"] / 1e6, erg["bytes_pro_dreieck"]))
    if "--ohne-vorschau" not in args:
        job = VorschauJob(repo, ids)
        while not job.schritt():
            pass
        print("Vorschauen:", len(job.fertig))
    print(erg["tabelle"])
    if erg["fehlen"]:
        print("Fehlen noch:", ", ".join(erg["fehlen"]))
    return erg


if __name__ == "__main__":
    main(sys.argv)
