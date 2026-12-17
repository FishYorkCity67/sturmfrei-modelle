# -*- coding: utf-8 -*-
"""
Sturmfrei – backt Ambient Occlusion in die Ecken jedes Modells (Blender 5.2, Cycles).

    import ao_backen; ao_backen.backen()              # alle
    ao_backen.backen(["sofa", "kuechenzeile"])         # nur diese

Pro Modell: Farbattribut „ao“ (Punkt-Domain, Float), Cycles-Bake Typ AO mit 64 Samples, Abstand 0,3 m
(kleine Dinge – größte Abmessung höchstens 0,35 m – 0,05 m). Gebacken wird jedes Modell allein (alle anderen
Collections und das Vorschau-Studio sind für den Render ausgeblendet), alle Teile eines Modells zusammen.
Der Export schreibt den Wert als „ao“ (0–255) in jedes Teil; leuchtende Teile (emit > 0) bekommen keins.
"""
import time

import bpy
from mathutils import Vector

SAMPLES = 64
ABSTAND = 0.3
ABSTAND_KLEIN = 0.05
KLEIN = 0.35


def _modell_collections(ids=None):
    out = [c for c in bpy.data.collections if c.get("sturmfrei_id")]
    if ids:
        out = [c for c in out if c.name in ids]
    return out


def _groesst(objekte):
    pts = [o.matrix_world @ Vector(c) for o in objekte for c in o.bound_box]
    if not pts:
        return 0.0
    return max(max(p[i] for p in pts) - min(p[i] for p in pts) for i in range(3))


def _vorbereiten():
    sc = bpy.context.scene
    alt = {"engine": sc.render.engine}
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = SAMPLES
    sc.cycles.device = 'CPU'
    try:
        sc.cycles.use_denoising = False
    except AttributeError:
        pass
    if sc.world is None:
        sc.world = bpy.data.worlds.new("_Bake-Welt")
    alt["distanz"] = sc.world.light_settings.distance
    return alt


def _aufraeumen(alt, versteckt):
    sc = bpy.context.scene
    sc.render.engine = alt["engine"]
    sc.world.light_settings.distance = alt["distanz"]
    for c, h in versteckt.items():
        c.hide_render = h


def backen(ids=None):
    sc = bpy.context.scene
    alle = _modell_collections()
    liste = _modell_collections(ids)
    # alles, was rendert, merken und ausblenden
    versteckt = {c: c.hide_render for c in bpy.data.collections}
    alt = _vorbereiten()
    bericht = []
    try:
        for c in bpy.data.collections:
            c.hide_render = True
        # Eltern-Collections der Modelle müssen sichtbar sein
        eltern = {}
        for c in bpy.data.collections:
            for k in c.children:
                eltern[k] = c
        for coll in liste:
            t0 = time.time()
            for c in alle:
                c.hide_render = True
            coll.hide_render = False
            p = eltern.get(coll)
            while p is not None:
                p.hide_render = False
                p = eltern.get(p)
            objekte = [o for o in coll.all_objects if o.type == 'MESH']
            if not objekte:
                continue
            sc.world.light_settings.distance = ABSTAND_KLEIN if _groesst(objekte) <= KLEIN else ABSTAND
            for o in sc.objects:
                o.select_set(False)
            # Gebacken wird eine verschweißte Kopie: Die Bausteine eines Modells liegen als getrennte Flächen
            # aneinander, an solchen Nähten träfe ein Strahl sofort das Nachbarteil (AO 0). Die Werte gehen
            # danach über die Position an die Ecken des Modells zurück.
            kopie = _verschweisste_kopie(objekte, coll)
            for o in objekte:
                o.hide_render = True
            kopie.select_set(True)
            bpy.context.view_layer.objects.active = kopie
            erg = bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
            werte = _zurueck(kopie, objekte)
            for o in objekte:
                o.hide_render = False
            _loeschen(kopie)
            bericht.append({"id": coll.name, "ok": "FINISHED" in erg, "abstand": sc.world.light_settings.distance,
                            "min": round(min(werte), 3), "mittel": round(sum(werte) / len(werte), 3),
                            "s": round(time.time() - t0, 2)})
    finally:
        _aufraeumen(alt, versteckt)
    return bericht


SCHWEISS = 0.0003       # Ecken näher als 0,3 mm werden für das Backen zusammengelegt


def _verschweisste_kopie(objekte, coll):
    import bmesh
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    for o in objekte:
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        tmp = bmesh.new()
        tmp.from_mesh(me)
        tmp.transform(o.matrix_world)
        ev.to_mesh_clear()
        me2 = bpy.data.meshes.new("_ao_tmp")
        tmp.to_mesh(me2)
        tmp.free()
        bm.from_mesh(me2)
        bpy.data.meshes.remove(me2)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=SCHWEISS)
    for f in bm.faces:
        f.smooth = True
    me = bpy.data.meshes.new("_ao_kopie")
    bm.to_mesh(me)
    bm.free()
    a = me.color_attributes.new("ao", 'FLOAT_COLOR', 'POINT')
    me.color_attributes.active_color = a
    ob = bpy.data.objects.new("_ao_kopie", me)
    coll.objects.link(ob)
    ob.hide_render = False
    return ob


def _zurueck(kopie, objekte):
    from mathutils.kdtree import KDTree
    km = kopie.data
    kd = KDTree(len(km.vertices))
    for v in km.vertices:
        kd.insert(v.co, v.index)
    kd.balance()
    quelle = km.color_attributes["ao"].data
    alle = []
    for o in objekte:
        me = o.data
        a = me.color_attributes.get("ao")
        if a is not None and (a.domain != 'POINT' or a.data_type != 'FLOAT_COLOR'):
            me.color_attributes.remove(a)
            a = None
        if a is None:
            a = me.color_attributes.new("ao", 'FLOAT_COLOR', 'POINT')
        mw = o.matrix_world
        for v in me.vertices:
            _, i, _ = kd.find(mw @ v.co)
            w = quelle[i].color[0]
            a.data[v.index].color = (w, w, w, 1.0)
            alle.append(w)
        me.color_attributes.active_color = a
    return alle


def _loeschen(ob):
    me = ob.data
    bpy.data.objects.remove(ob, do_unlink=True)
    if me is not None and me.users == 0:
        bpy.data.meshes.remove(me)
