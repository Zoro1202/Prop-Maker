"""Offline model catalog. Import write(output, manifest) or run catalog.py OUTPUT [--lang en|ko]."""
import argparse
import json
from pathlib import Path
import re
from statistics import median
from struct import unpack


_TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "catalog.html"
_MARKER = "__CATALOG_DATA__"


def _identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", value):
        raise ValueError(f"Invalid identifier: {value!r}")
    return value


def _prepare(root, manifest):
    """Only expose public fields and known files, never arbitrary manifest URLs."""
    if manifest.get("format") != 1:
        raise ValueError("Expected manifest format 1")
    slug = manifest["slug"]
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", slug):
        raise ValueError("The slug must be a filename stem")

    def link(name):
        path = root / name
        if path.is_file() and path.resolve().is_relative_to(root):
            return name
        return None

    def bundle(stem):
        return [link(f"Blender/{stem}.blend"), link(f"GLB/{stem}.glb")]

    def entry(row, ratios):
        key = _identifier(row["id"])
        if key.casefold() in seen:
            raise ValueError(f"Duplicate preview identifier: {key}")
        seen.add(key.casefold())
        image = link(f"Previews/{key}.png")
        if image:
            # Read only the PNG header. The browser loads visible previews on demand.
            with (root / image).open("rb") as stream:
                header = stream.read(24)
            if len(header) == 24 and header.startswith(b"\x89PNG\r\n\x1a\n"):
                width, height = unpack(">II", header[16:24])
                if width and height:
                    ratios.append(width / height)
        # Early format-1 exports used "ko" for display names in every language.
        return dict(id=key, label=row.get("label") or row.get("ko") or key, image=image)

    seen, models, layouts, sheets = set(), [], [], []
    model_ratios, layout_ratios = [], []
    for row in manifest["assets"]:
        model = entry(row, model_ratios)
        for field in ("group", "family", "mount", "size", "min", "max",
                      "vertices", "triangles", "parts"):
            model[field] = row[field]
        model["pivots"] = row.get("pivots", {})
        if row.get("topology"):
            topology = {}
            for part in row["parts"]:
                stats = row["topology"].get(part)
                if not stats:
                    continue
                topology[part] = {k: stats[k] for k in ("shells", "patches", "triangles", "vertices")}
                if "joint" in stats:
                    joint = stats["joint"]
                    topology[part]["joint"] = {k: joint[k] for k in ("type","axis") if k in joint}
                if "glbVertices" in stats:
                    topology[part]["glbVertices"] = stats["glbVertices"]
                if stats.get("sharedWith") in row["parts"]:
                    topology[part]["sharedWith"] = stats["sharedWith"]
                if "uvIslands" in stats:
                    topology[part].update(uvIslands=stats["uvIslands"],seamEdges=stats["seamEdges"])
            if topology:
                model["topology"] = topology
        if row.get("normalDetails"):
            model["normalDetails"] = [k for k in row["normalDetails"] if isinstance(k, str)]
        model["fbx"] = link(f"Models/{model['id']}.fbx")
        models.append(model)
    ids = {a["id"] for a in models}
    for row in manifest.get("clusters", []):
        layout = entry(row, layout_ratios)
        layout["items"] = []
        for item in row["items"]:
            if item["id"] not in ids:
                raise ValueError(f"Unknown model in layout {layout['id']}: {item['id']}")
            layout["items"].append({k: item[k] for k in ("id", "p", "yaw", "scale")})
        layouts.append(layout)
    for atlas in manifest.get("atlases", []):
        key = _identifier(atlas["id"])
        maps = [link(f"Textures/{key}_{k}.png") for k in ("BaseColor", "Normal", "Mask", "ORM")]
        sheets.append(dict(id=key, size=atlas["size"], maps=maps, uv=link(f"UV/{key}.svg"),
                           coverage=atlas.get("uvArea"), islands=atlas.get("uvIslands")))
    return dict(title=manifest.get("title") or slug, models=models, layouts=layouts,
                sheets=sheets, main=bundle(slug), shared=bundle("Layouts") if layouts else [],
                manifest=link("Manifest.json"),
                ratios=[median(model_ratios or [1.25]), median(layout_ratios or [1.6])])


def write(output, manifest, language="en"):
    """Write a localized index.html next to the exported files without modifying the manifest."""
    if language not in ("en", "ko"):
        raise ValueError("Expected catalog language en or ko")
    root = Path(output).resolve()
    data = _prepare(root, manifest)
    template = _TEMPLATE.read_text(encoding="utf-8")
    translations = None
    if language == "ko":
        translations = json.loads(_TEMPLATE.with_name("catalog_ko.json").read_text(encoding="utf-8"))
        if manifest["slug"] == "printshop" and data["title"] == "Print studio props":
            sample = translations["printshop"]
            data["title"] = sample["title"]
            for row in data["models"] + data["layouts"]:
                row["label"] = sample["labels"].get(row["label"], row["label"])
            for row in data["models"]:
                row["group"] = sample["groups"].get(row["group"], row["group"])

    # Translate marked template text before inserting any user-authored strings.
    def translate(match):
        source = match[1]
        return translations["ui"][source] if translations else source

    template = re.sub(r"\{\{([^{}\n]+)\}\}", translate, template)
    text = json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    # The HTML parser recognizes closing script tags even in JSON data blocks.
    text = text.replace("<", r"\u003c").replace(">", r"\u003e").replace("&", r"\u0026")
    if template.count(_MARKER) != 1:
        raise ValueError("Expected exactly one catalog data block")
    root.mkdir(parents=True, exist_ok=True)
    out = root / "index.html"
    out.write_text(template.replace(_MARKER, text), encoding="utf-8")
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Directory containing Manifest.json")
    parser.add_argument("--lang", choices=("en", "ko"), default="en", help="Offline catalog language")
    args = parser.parse_args()
    manifest = json.loads((args.output / "Manifest.json").read_text(encoding="utf-8-sig"))
    print(write(args.output, manifest, language=args.lang))
