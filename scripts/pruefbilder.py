# -*- coding: utf-8 -*-
"""
Sturmfrei – Prüfbilder zum Ansehen beim Bauen (die Bilder gehören nicht ins Repo).

In Blender (über den MCP oder die Python-Konsole):
    import pruefbilder
    pruefbilder.json_bogen(["handy", "katze"], r"C:\\temp\\pruef")    # Nachbau aus models.json (ganze mm)
    pruefbilder.bogen(["stuhl_kueche"], r"C:\\temp\\pruef", hinten=True)  # Blender-Modelle von hinten
    pruefbilder.montage(r"C:\\temp\\pruef")                           # Türen an ihren Andockpunkten

Jede Funktion schreibt Einzelbilder in den Ordner und einen Kontaktbogen <name>.png daneben.
Alles, was dafür angelegt wird, liegt in der Collection „_Pruefung“ und wird danach wieder entfernt.
"""
import json
import math
import os

import bpy
from mathutils import Vector

import bau
import export_models as ex
import spez

PRUEF = "_Pruefung"
ABSTAND = 6.0


def _coll(name, eltern):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
    if c.name not in eltern.children:
        eltern.children.link(c)
    return c


def _material(typ, farbe, emit):
    name = "_pruef.%s.%s.%g" % (typ, farbe, emit)
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
        bau._material_einrichten(mat, typ if typ in bau.LOOK else "plastik", farbe, float(emit))
    return mat


def json_objekt(m, coll, ort):
    """Mesh aus einem Modell in models.json: Ecken in ganzen mm, Normalen aus „nor“."""
    verts, faces, fmats, normalen, slots = [], [], [], [], []
    for t in m["teile"]:
        basis = len(verts)
        pos, nor, idx = t["pos"], t["nor"], t["idx"]
        verts += [(pos[i] / 1000.0, pos[i + 1] / 1000.0, pos[i + 2] / 1000.0) for i in range(0, len(pos), 3)]
        slots.append(_material(t["mat"], t["farbe"], t.get("emit", 0)))
        for j in range(0, len(idx), 3):
            faces.append((basis + idx[j], basis + idx[j + 1], basis + idx[j + 2]))
            fmats.append(len(slots) - 1)
            for k in idx[j:j + 3]:
                normalen.append(Vector((nor[3 * k], nor[3 * k + 1], nor[3 * k + 2])).normalized())
    me = bpy.data.meshes.new("_json_" + m["id"])
    me.from_pydata(verts, [], faces)
    me.polygons.foreach_set("material_index", fmats)
    me.polygons.foreach_set("use_smooth", [True] * len(faces))
    me.normals_split_custom_set(normalen)
    for s in slots:
        me.materials.append(s)
    obj = bpy.data.objects.new("_json_" + m["id"], me)
    obj["pruef"] = 1
    obj.location = ort
    coll.objects.link(obj)
    return obj


def _kopie(mid, coll, ort, drehung=0.0):
    """Verknüpfte Kopie des Blender-Modells mid (teilt das Mesh)."""
    quelle = bpy.data.collections[mid]
    obj = next(o for o in quelle.objects if o.get("sturmfrei"))
    neu = obj.copy()
    del neu["sturmfrei"]
    neu["pruef"] = 0
    neu.location = ort
    neu.rotation_euler = (0.0, 0.0, math.radians(drehung))
    coll.objects.link(neu)
    return neu


def _rendern(eintraege, ordner, hinten=False):
    """eintraege: [(bildname, collection, art)] → <ordner>/<bildname>.png"""
    st = ex.studio()
    bpy.context.view_layer.update()
    alle = ex.modell_collections() + [c for _, c, _ in eintraege]
    os.makedirs(ordner, exist_ok=True)
    try:
        for name, coll, art in eintraege:
            ex.vorschau_rendern(coll, os.path.join(ordner, name + ".png"), st, alle, art=art, hinten=hinten)
    finally:
        for c in alle:
            c.hide_render = False
        bpy.context.scene.render.filepath = "//../previews/"


def aufraeumen():
    wurzel = bpy.data.collections.get(PRUEF)
    if wurzel is not None:
        kinder = list(wurzel.children_recursive)
        for c in kinder + [wurzel]:
            for o in list(c.objects):
                me = o.data if o.get("pruef") else None
                bpy.data.objects.remove(o, do_unlink=True)
                if me is not None and me.users == 0:
                    bpy.data.meshes.remove(me)
        for c in kinder:
            bpy.data.collections.remove(c)
        bpy.data.collections.remove(wurzel)
    for mat in list(bpy.data.materials):
        if mat.name.startswith("_pruef.") and mat.users == 0:
            bpy.data.materials.remove(mat)


def json_bogen(ids, ordner, hinten=False, name="json", spalten=5):
    """Modelle so, wie das Spiel sie aus models.json bekommt (ganze mm, exportierte Normalen)."""
    with open(os.path.join(ex.repo_ordner(), "models.json"), encoding="utf-8") as f:
        daten = json.load(f)["models"]
    aufraeumen()
    wurzel = _coll(PRUEF, bpy.context.scene.collection)
    eintraege = []
    ids = [mid for mid in ids if mid in daten]
    try:
        for i, mid in enumerate(ids):
            ort = Vector((i * ABSTAND, 90.0, 0.0))
            c = _coll("_json_" + mid, wurzel)
            c.instance_offset = ort
            json_objekt(daten[mid], c, ort)
            eintraege.append((mid, c, spez.SPEZ[mid]["art"]))
        _rendern(eintraege, ordner, hinten)
    finally:
        aufraeumen()
    return ex.uebersicht(ids, os.path.join(ordner, name + ".png"), spalten=spalten, ordner=ordner)


def bogen(ids, ordner, hinten=False, name="blender", spalten=5):
    """Die Blender-Modelle selbst, wahlweise von hinten."""
    eintraege = [(c.name, c, None) for c in ex.modell_collections(ids)]
    _rendern(eintraege, ordner, hinten)
    return ex.uebersicht([e[0] for e in eintraege], os.path.join(ordner, name + ".png"), spalten=spalten,
                         ordner=ordner)


# (Rahmen, Teil, Winkel): Teil wird an jedem Andockpunkt des Rahmens eingesetzt, dessen Name mit Teil beginnt
MONTAGE = [("tuer_zarge", "zimmertuer_blatt", (0, -70)), ("haustuer_zarge", "haustuer_blatt", (0, -70)),
           ("kleiderschrank", "kleiderschrank_tuer", (0, -100)), ("kuehlschrank", "kuehlschrank_tuer", (0, -100)),
           ("sicherungskasten", "sicherungskasten_tuer", (0, -100))]


def montage(ordner, name="montage", auswahl=None):
    """Bewegliche Teile an den Andockpunkten (punkte) ihres Rahmens, zu und offen."""
    aufraeumen()
    wurzel = _coll(PRUEF, bpy.context.scene.collection)
    eintraege, namen = [], []
    try:
        i = 0
        for rahmen, teil, winkel in MONTAGE:
            if auswahl and rahmen not in auswahl:
                continue
            rc = bpy.data.collections.get(rahmen)
            if rc is None or bpy.data.collections.get(teil) is None or not rc.get("punkte"):
                continue
            p = rc["punkte"].to_dict()
            orte = [v for k, v in sorted(p.items()) if k.startswith(teil)]
            for w in winkel:
                ort = Vector((i * ABSTAND, 100.0, 0.0))
                bild = "%s_%s_%d" % (rahmen, teil, abs(w))
                c = _coll("_m_" + bild, wurzel)
                c.instance_offset = ort
                _kopie(rahmen, c, ort)
                for pt in orte:
                    _kopie(teil, c, ort + Vector(tuple(pt)), w)
                art = spez.SPEZ[rahmen]["art"]
                eintraege.append((bild, c, "frei" if art == "zarge" else art))
                namen.append(bild)
                i += 1
        _rendern(eintraege, ordner)
    finally:
        aufraeumen()
    return ex.uebersicht(namen, os.path.join(ordner, name + ".png"), spalten=4, ordner=ordner)
