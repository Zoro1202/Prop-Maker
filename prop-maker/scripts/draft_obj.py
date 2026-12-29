"""Plain Python, editable Wavefront geometry with flat palette colours."""
import re

from geometry import add, identifier, point


def _linear(channel):
    """Convert an sRGB palette channel to a diffuse reflectance."""
    v = channel / 255
    return v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4


def write(kit, folder):
    for prop in kit.props.values():
        key = identifier(prop.key)
        palette = kit.palettes[prop.family]
        names = {}
        with (folder / (key+".mtl")).open("w", encoding="ascii") as mtl:
            for material in sorted({m for part in prop.parts for m in part.mats}):
                color = palette[material].get("color", "")
                if not re.fullmatch(r"#[0-9a-fA-F]{6}", str(color)):
                    raise ValueError(f"{material}: color must be #RRGGBB")
                # A material label is never an OBJ directive or a filename.
                label = re.sub(r"[^A-Za-z0-9_]", "_", material)[:32]
                names[material] = f"M{len(names)}_{label}"
                rgb = " ".join(f"{_linear(c):.8f}" for c in bytes.fromhex(color[1:]))
                mtl.write(f"newmtl {names[material]}\nKd {rgb}\n\n")
        with (folder / (key+".obj")).open("w", encoding="ascii") as obj:
            obj.write(f"# Shape draft in metres, +Y up, -Z front. No baked UVs.\nmtllib {key}.mtl\n")
            base = 1  # OBJ uses file-wide, one-based indices even across objects.
            for part in prop.parts:
                name = key if len(prop.parts)==1 else key+"_"+identifier(part.name)
                obj.write(f"o {name}\n")
                for vert in part.verts:
                    x,y,z = point(add(vert, part.pivot))
                    obj.write(f"v {x} {y} {z}\n")
                last_mat = last_smooth = None
                for face,mat,smooth in zip(part.faces, part.mats, part.smooth, strict=True):
                    if mat != last_mat:
                        obj.write(f"usemtl {names[mat]}\n")
                        last_mat = mat
                    if smooth != last_smooth:
                        obj.write("s 1\n" if smooth else "s off\n")
                        last_smooth = smooth
                    obj.write("f " + " ".join(str(base+i) for i in face) + "\n")
                base += len(part.verts)
