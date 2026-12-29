"""Build the offline pattern viewer directly from the bundled Python recipes."""
import json
from pathlib import Path
import sys

from patterns import ArchedOpening

ASSETS = Path(__file__).resolve().parents[1]/"assets"


def _part(part, palette):
    # Use authored polygons for wire display. Export triangle counts separately.
    colors = {key:palette[key]["color"] for key in set(part.mats)}
    return dict(pivot=part.pivot, vertices=[[round(x,8) for x in v] for v in part.verts],
                faces=part.faces, colors=[colors[m] for m in part.mats],
                seams=sorted(part.seams))


def _sample(kit, key, label, recipe):
    row = next(a for a in kit.manifest(2048)["assets"] if a["id"]==key)
    prop = kit.props[key]
    return dict(label=label,recipe=recipe,dimensions=row["size"],
                vertices=row["vertices"],triangles=row["triangles"],
                parts=[_part(p,kit.palettes[prop.family]) for p in prop.parts])


def examples():
    sys.path.insert(0,str(ASSETS))
    try:
        import access_cover, boxer_six, canopy, flat_six, portal, printshop, sash
    finally:
        sys.path.pop(0)

    passages = []
    for w,h,depth in ((.82,1.65,.2),(1.16,1.76,.28),(1.56,2.12,.39)):
        wall_w,wall_h = (2.64,2.83) if w==1.16 else (round(2.4*w,2),round(h+w,2))
        arch = ArchedOpening(w,h,wall_w,wall_h,depth)
        code = ("from patterns import ArchedOpening\nfrom portal import build as entry\n\n"
                f"def build():\n    arch = ArchedOpening({w}, {h}, {wall_w}, {wall_h}, {depth})\n"
                '    return entry(arch, leaf_name="Leaf")')
        passages.append(_sample(portal.build(arch),"Portal",f"{w:g} m",code))

    def variants(module, key, parameter, values, unit=""):
        samples = []
        for value in values:
            kit = module.build(**{parameter:value})
            recipe = (f"from {module.__name__} import build as example\n\n"
                      f"def build():\n    return example({parameter}={value})")
            samples.append(_sample(kit,key,str(value)+unit,recipe))
        return samples

    return {
        "ArchedOpening":passages,
        "roof_courses":variants(canopy,"Canopy","rows",(3,6,12)),
        "panel_profile":variants(sash,"Sash","width",(1.0,1.52,2.4)," m"),
        "fin_stack":variants(access_cover,"AccessCover","count",(1,5,9)),
        "transition_2to1":[
            _sample(flat_six.build(),"FlatSix","FlatSix","from flat_six import build"),
            _sample(boxer_six.build(),"BoxerSix","BoxerSix","from boxer_six import build")],
        "wound_lead":[_sample(printshop.build(),"CordReel","", "from printshop import build")],
    }


def write(path, language="en"):
    target = Path(path)
    if target.suffix.lower()!=".html":
        raise ValueError("Choose a new .html file for the pattern gallery")
    if target.exists():
        raise FileExistsError(f"Choose a new path, already exists: {target}")
    template = (ASSETS/"pattern_gallery.html").read_text(encoding="utf-8")
    data = json.dumps(examples(),separators=(",",":"),allow_nan=False).replace("<","\\u003c")
    page = template.replace("__LANG__",language).replace("__PATTERNS__",data)
    with target.open("x",encoding="utf-8",newline="\n") as stream:
        stream.write(page)
    print("OK",target)
