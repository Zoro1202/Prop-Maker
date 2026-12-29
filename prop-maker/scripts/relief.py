"""Local, metre-scale relief on a dedicated UV tile. Validation needs no NumPy."""
from math import cos, isfinite, radians, sin
import re


def detail_plan(name, spec):
    """Validate the physical extents even when only inspecting a recipe."""
    shapes = spec.get("details", ())
    if not isinstance(shapes, (tuple, list)):
        raise ValueError(f"{name}: details must be a sequence")
    if not shapes:
        return None
    def number(value):
        if not isinstance(value, (int, float)) or not isfinite(value):
            raise ValueError(f"{name}: expected a finite dimension")
        return float(value)

    def pair(value):
        if not isinstance(value, (list, tuple)) or len(value) != 2:
            raise ValueError(f"{name}: supply two dimensions")
        return tuple(map(number, value))

    span = pair(spec.get("span"))
    if min(span) <= 0:
        raise ValueError(f"{name}: positive UV span in metres required")
    layers = []
    for raw in shapes:
        if not isinstance(raw, dict):
            raise ValueError(f"{name}: detail must be a dictionary")
        item = dict(raw)
        kind = item.get("kind")
        fields = {"kind", "height", "color", "metal", "rough"}
        height = number(item.get("height"))
        if kind == "line":
            fields.update(("along", "offset", "width"))
            along = item.setdefault("along", "u")
            offset = number(item.setdefault("offset", 0))
            width = number(item.get("width"))
            if along not in ("u","v") or width <= 0 or 2*abs(offset)+width > span[int(along=="u")]+1e-9:
                raise ValueError(f"{name}: line outside tile or invalid width/axis")
        elif kind in ("screw", "strip", "ring"):
            fields.add("center")
            x, y = pair(item.setdefault("center", (0, 0)))
            if kind == "screw":
                fields.update(("radius", "angle"))
                a = b = number(item.get("radius"))
                angle = radians(number(item.get("angle", 0)))
                if height <= 0:
                    raise ValueError(f"{name}: a screw head needs positive height")
            elif kind == "ring":
                fields.update(("radius", "width"))
                radius = number(item.get("radius"))
                width = number(item.get("width"))
                if not 0 < width < 2*radius:
                    raise ValueError(f"{name}: invalid ring dimensions")
                a = b = radius+width/2
            else:
                fields.update(("size", "bevel"))
                w, h = pair(item.get("size"))
                a, b = w/2, h/2
                bevel = number(item.setdefault("bevel", min(w,h)*.15))
                if not 0 < bevel <= min(a,b):
                    raise ValueError(f"{name}: invalid strip bevel")
            if min(a,b) <= 0 or abs(x)+a > span[0]/2+1e-9 or abs(y)+b > span[1]/2+1e-9:
                raise ValueError(f"{name}: {kind} outside tile")
        else:
            raise ValueError(f"{name}: unknown detail kind {kind!r}")
        if item.keys()-fields:
            raise ValueError(f"{name}: unexpected detail keys {sorted(item.keys()-fields)}")
        if kind == "screw":
            item["axis"] = (cos(angle),sin(angle))
        if "color" in item:
            if not re.fullmatch(r"#[0-9a-fA-F]{6}", str(item["color"])):
                raise ValueError(f"{name}: invalid detail color")
            item["color"] = tuple(bytes.fromhex(item["color"][1:]))
        for k in ("metal", "rough"):
            if k in item and not 0 <= number(item[k]) <= 1:
                raise ValueError(f"{name}: invalid {k}")
        layers.append(item)
    return span, layers


def apply(plan, out, first, w, h, gain, sx, sy):
    """Add slopes before normalization. Sample one extra row/column on all sides."""
    import numpy as np

    span, layers = plan
    du, dv = span[0]/(w-1), span[1]/(h-1)
    u = (np.arange(-1, w+1, dtype=np.float32)-(w-1)*.5)[None,:]*du
    v = ((h-1)*.5-np.arange(first-1, first+len(out)+1, dtype=np.float32))[:,None]*dv
    height = np.zeros((len(out)+2,w+2), dtype=np.float32)
    inner = np.s_[1:-1,1:-1]

    def smooth(t):
        t = np.clip(t, 0, 1)
        return t*t*(3-2*t)

    for item in layers:
        kind = item["kind"]
        if kind in ("line", "ring"):
            if kind == "line":
                distance = (v if item["along"]=="u" else u) - item["offset"]
            else:
                cx, cy = item["center"]
                distance = np.hypot(u-cx,v-cy)-item["radius"]
            phase = np.clip(distance/item["width"], -.5, .5)
            weight = .5 + .5*np.cos(2*np.pi*phase)
            height += item["height"]*weight
            mask = np.broadcast_to(weight, height.shape)[inner]
            cavity = mask*.32 if item["height"] < 0 else 0.
        else:
            cx, cy = item["center"]
            x, y = u-cx, v-cy
            if kind == "strip":
                a, b = item["size"]
                r = item["bevel"]
                dx, dy = np.abs(x)-a/2+r, np.abs(y)-b/2+r
                distance = np.hypot(np.maximum(dx,0), np.maximum(dy,0)) + np.minimum(np.maximum(dx,dy),0) - r
                weight = smooth(-distance/r)
                height += item["height"]*weight
                mask = smooth(.5-distance[inner]/max(du,dv))
                cavity = weight[inner]*.25 if item["height"] < 0 else 0.
            else:
                radius = item["radius"]
                radial = np.hypot(x,y)/radius
                edge = smooth((1-radial)/.17)
                rim = smooth((radial-.77)/.13)*edge
                c, s = item["axis"]
                slot = smooth((.15-np.abs(y*c-x*s)/radius)/.09) * smooth((.73-radial)/.14)
                height += item["height"]*(edge*(1-.32*np.minimum(radial,1)**2)-rim-.86*slot)
                mask = edge[inner]
                cavity = (.6*rim+.72*slot)[inner]

        def mix(channel, value):
            base = out[:,:,channel]
            base[:] = np.rint(base + (np.float32(value)-base)*mask)
        for i, color in enumerate(item.get("color", ())):
            mix(i, color)
        for field, channel in (("rough",7), ("metal",8)):
            if field in item:
                mix(channel, 255*item[field])
        if not np.isscalar(cavity):
            out[:,:,6] = np.rint(out[:,:,6]*(1-cavity))
            # The base colour carries a subtle recess shadow in viewers without AO.
            out[:,:,:3] = np.rint(out[:,:,:3]*(1-.62*cavity[:,:,None]))

    # PNG rows increase downward. OpenGL's bitangent points toward increasing V.
    sx += gain*(height[1:-1,:-2]-height[1:-1,2:])/(2*du)
    sy += gain*(height[2:,1:-1]-height[:-2,1:-1])/(2*dv)
