"""Deterministic PBR sheets for static props. Only optional PNG inputs need bpy.

bake(family, palette, output, size, seed) returns the usable pixel rectangles
in top-left coordinates. The caller owns the mesh and the UV remapping.
"""
from contextlib import ExitStack
from math import isqrt
from pathlib import Path
import operator
import re
import struct
import tempfile
import zlib

import numpy as np

import relief as detail_relief


# Defaults: metallic, perceptual roughness, wear strength.
_DEFAULTS = {
    "paint":   (.04, .45, .13),
    "metal":   (.92, .34, .11),
    "wood":    (.00, .61, .10),
    "rubber":  (.00, .76, .06),
    "stone":   (.00, .82, .10),
    "glass":   (.00, .13, .02),
    "fabric":  (.00, .81, .07),
    "leaf":    (.00, .49, .05),
    "plastic": (.00, .39, .07),
}
_MAPS = ("BaseColor", "Normal", "ORM", "Mask")
_BAND = 96


class _Png:
    """Stream 8-bit PNG rows directly, independent of render color management."""
    def __init__(self, file, size, kind):
        self.file = file
        self.rows = size
        self.z = zlib.compressobj(4)
        file.write(b"\x89PNG\r\n\x1a\n")
        channels = 6 if kind == "Mask" else 2  # RGBA and RGB PNG color types.
        self.chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, channels, 0, 0, 0))
        if kind == "BaseColor":
            self.chunk(b"sRGB", b"\0")

    def chunk(self, kind, data):
        self.file.write(struct.pack(">I", len(data)))
        self.file.write(kind)
        self.file.write(data)
        self.file.write(struct.pack(">I", zlib.crc32(data, zlib.crc32(kind))))

    def write(self, pixels):
        h, w, channels = pixels.shape
        self.rows -= h
        scan = np.empty((h, 1+w*channels), np.uint8)
        scan[:, 0] = 1  # Sub: unsigned byte differences to the previous pixel.
        out = scan[:, 1:].reshape(pixels.shape)
        out[:, 0] = pixels[:, 0]
        np.subtract(pixels[:, 1:], pixels[:, :-1], out=out[:, 1:])
        data = self.z.compress(scan)
        if data:
            self.chunk(b"IDAT", data)

    def finish(self):
        if self.rows:
            raise ValueError("Incomplete atlas image")
        self.chunk(b"IDAT", self.z.flush())
        self.chunk(b"IEND", b"")


def _settings(name, entry):
    if not isinstance(entry, dict) or not re.fullmatch(r"#[0-9a-fA-F]{6}", str(entry.get("color", ""))):
        raise ValueError(f"{name}: color must be #RRGGBB")
    kind = entry.get("kind", "paint")
    if kind not in _DEFAULTS:
        raise ValueError(f"{name}: unknown material kind {kind!r}")
    cfg = {"kind": kind, "rgb": tuple(c / 255 for c in bytes.fromhex(entry["color"][1:]))}
    for key, default in zip(("metal", "rough", "wear", "relief"), (*_DEFAULTS[kind], 1.0)):
        value = float(entry.get(key, default))
        if not 0 <= value <= (2 if key == "relief" else 1):
            raise ValueError(f"{name}: invalid {key}={value}")
        cfg[key] = value
    cfg["details"] = detail_relief.detail_plan(name, entry)
    source = entry.get("swatch")
    if source is not None:
        if not isinstance(source, dict):
            root = Path(source)
            source = {k:root / (k+".png") for k in ("basecolor", "normal", "orm", "mask")}
            if not source["mask"].is_file():
                del source["mask"]
        if not {"basecolor", "normal", "orm"} <= set(source) <= {"basecolor", "normal", "orm", "mask"}:
            raise ValueError(f"{name}: swatch requires basecolor, normal, orm and optionally mask")
        paths = {}
        for key, filename in source.items():
            path = Path(filename).expanduser().resolve(strict=True)
            if path.suffix.lower() != ".png" or not path.is_file():
                raise ValueError(f"{name}: expected PNG for {key}")
            paths[key] = path
        cfg["swatch"] = paths
    return cfg


def _swatch(cfg, w, h):
    """Decode one source at a time. Non-Color preserves even the sRGB file bytes."""
    import bpy
    tile = np.empty((h, w, 10), np.uint8)
    tile[:, :, 9] = round(255 * cfg["wear"])
    for key, path in cfg["swatch"].items():
        image = bpy.data.images.load(str(path), check_existing=False)
        try:
            image.alpha_mode = "CHANNEL_PACKED"
            image.colorspace_settings.name = "Non-Color"
            if not all(image.size):
                raise ValueError(f"Unreadable swatch {path}")
            resized = tuple(image.size) != (w,h)
            if resized:
                image.scale(w,h)
            data = np.empty(w*h*4, np.float32)
            image.pixels.foreach_get(data)
            raw = data.reshape(h,w,4)[::-1]
            if key == "mask":
                src = raw[:, :, 2]
                dst = tile[:, :, 9]
            else:
                start = {"basecolor":0, "normal":3, "orm":6}[key]
                src = raw[:, :, :3]
                dst = tile[:, :, start:start+3]
            if resized and key == "normal":
                _normalize_resized(src)
            np.clip(src, 0, 1, out=src)
            np.multiply(src, np.float32(255), out=src)
            np.rint(src, out=src)
            dst[:] = src
            del src, dst, raw, data
        finally:
            bpy.data.images.remove(image)
    if cfg["details"]:
        _overlay_swatch(tile, cfg)
    return tile


def _overlay_swatch(tile, cfg):
    """Add surface gradients to an existing OpenGL normal without re-encoding untouched pixels."""
    h, w = tile.shape[:2]
    for first in range(0, h, _BAND):
        band = tile[first:first+_BAND]
        sx, sy = np.zeros((2, len(band), w), np.float32)
        detail_relief.apply(cfg["details"], band, first, w, h, cfg["relief"], sx, sy)
        changed = (sx != 0) | (sy != 0)
        if not changed.any():
            continue
        normals = band[:,:,3:6]
        v = normals[changed].astype(np.float32) / 127.5 - 1
        v[:,0] += v[:,2]*sx[changed]
        v[:,1] += v[:,2]*sy[changed]
        v /= np.maximum(1e-6, np.linalg.norm(v,axis=1,keepdims=True))
        normals[changed] = _byte(.5 + .5*v)


def _normalize_resized(src):
    """Restore unit directions after filtering, keeping 1:1 PNG data untouched."""
    for i in range(0, len(src), _BAND):
        block = src[i:i+_BAND]
        block *= 2
        block -= 1
        length = np.sqrt(np.sum(block*block, axis=2))
        block /= np.maximum(length, 1e-6)[:, :, None]
        block[length < 1e-6] = (0,0,1)
        block += 1
        block *= .5


def _field(rng, nx, ny):
    return 2*rng.random((ny,nx), dtype=np.float32)-1


def _noise(grid, u, v):
    """Periodic value noise with a cubic interpolation at each lattice point."""
    def axis(t, n):
        f = t * n
        base = np.floor(f)
        index = base.astype(np.int32)
        f -= base
        return index % n, (index+1) % n, f*f*(3-2*f)

    x, x1, dx = axis(u, grid.shape[1])
    y, y1, dy = axis(v, grid.shape[0])
    a = grid[y,x]*(1-dx) + grid[y,x1]*dx
    b = grid[y1,x]*(1-dx) + grid[y1,x1]*dx
    return a + (b-a)*dy


def _unit(field):
    return np.clip(field, 0, 1)


def _byte(field):
    return np.rint(255*_unit(field)).astype(np.uint8)


class _Surface:
    """Shared fields for this swatch, with one-pixel halos on each work band."""
    def __init__(self, name, cfg, w, h, seed):
        self.cfg = cfg
        self.w, self.h = w,h
        # Do not depend on Python's randomized hash or palette insertion order.
        mix = zlib.crc32(name.encode("utf8"), seed & 0xffffffff)
        rng = np.random.default_rng([mix, (seed >> 32) & 0xffffffff])
        self.u = (np.arange(-1,w+1,dtype=np.float32)[None,:]+.5)/w
        self.broad = _field(rng, 5, 4)
        self.mottle = _field(rng, min(w//4,17), min(h//4,19))
        self.grain = _field(rng, max(4,w//3), max(4,h//3))
        self.drag = _field(rng, max(3,w//72), max(4,h//4))

    def sample(self, first, stop):
        c = self.cfg
        kind = c["kind"]
        u = self.u
        v = (np.arange(first-1,stop+1,dtype=np.float32)[:,None]+.5)/self.h
        low = _noise(self.broad,u,v)
        mid = _noise(self.mottle,u,v)
        dot = _noise(self.grain,u,v)
        line = _noise(self.drag,u,v)
        tau = np.float32(2*np.pi)
        # Wear is a local material pattern. There is no object curvature in a swatch.
        streak = _unit((line-.4)*4) * _unit(.55+mid)
        spot = _unit((.62*mid+.38*low+.35*dot-.49)*5)
        wear = _unit(c["wear"]*(.24+.10*low+.10*mid+.08*dot+1.8*spot+1.1*streak))
        exposed = _unit(c["wear"]*(2.4*spot+.85*streak))
        shade = .024*low + .015*mid + .018*dot
        relief = .15*dot + .13*mid
        change = .032*mid + .025*dot
        tint = (.57,.53,.47)
        if kind == "metal":
            # Brushed tracks run on U, with a few dulled oxidized flecks.
            brushed = .68*line + .32*dot
            shade = .052*low + .045*brushed + .015*mid
            relief = .12*brushed + .05*mid
            change += .064*line
            tint = (.40,.32,.24)
        elif kind == "wood":
            wave = min(19, self.h//8)
            knot = np.exp(-11*(np.sin(np.pi*(u-.31))**2 + 3*np.sin(np.pi*(v-.59))**2))
            bands = np.sin(tau*(wave*v+.38*low+.09*mid+.57*knot))
            latewood = _unit((bands-.5)*2)
            shade = .082*low + .033*bands - .112*latewood + .05*line - .074*knot
            relief = .43*bands - .11*latewood + .18*line + .083*dot
            change += .048*latewood
            tint = (.71,.56,.36)
        elif kind == "stone":
            fissure = _unit(1-17*np.abs(low+.37*mid+.09*dot))
            speckle = _unit((dot-.53)*4)
            shade = .13*low + .083*mid + .091*dot - .113*fissure + .097*speckle
            relief = .79*mid + .48*dot - .41*fissure + .16*speckle
            change += .048*dot
            tint = (.47,.46,.44)
        elif kind == "rubber":
            pores = _unit((-dot-.35)*2)
            relief = .17*dot - .29*pores
            shade = .06*mid + .04*dot - .12*pores
            change += .043*pores
            tint = (.37,.37,.36)
        elif kind == "fabric":
            threads = max(2, (min(self.w,self.h)//14)*2)
            warp = np.cos(tau*threads*u)
            weft = np.cos(tau*threads*v)
            cross = np.cos(.5*tau*threads*u)*np.cos(.5*tau*threads*v)
            weave = np.maximum(warp+.44*cross, weft-.44*cross)-.55
            shade += .086*weave
            relief = .28*weave + .16*dot
            tint = (.67,.64,.60)
        elif kind == "leaf":
            distance = np.abs((u % 1)-.5)
            midrib = _unit(1-51*distance)
            branch = (v*8 + distance*3.4 + .06*mid) % 1
            veins = _unit(1-13*np.abs(branch-.5))*(1-1.9*distance)
            shade = .082*low + .039*mid + .151*midrib + .095*veins + .025*dot
            relief = .7*midrib + .31*veins + .09*dot
            change -= .041*veins
            tint = (.66,.54,.22)
        elif kind == "glass":
            shade = .015*low + .004*dot
            relief = .014*dot + .023*line
            change = .01*mid + .006*dot
            tint = (.74,.79,.78)
        elif kind == "paint":
            # Sparse scuffs reveal a dull primer instead of a uniform dirt wash.
            relief = .093*dot + .072*mid - .58*exposed
            tint = (.49,.50,.49)
        else:  # molded plastic
            shade *= .69
            relief *= .56

        inner = np.s_[1:-1,1:-1]
        out = np.empty((stop-first, self.w, 10), np.uint8)
        abrasion = exposed[inner] * (.64 if kind in ("paint","metal") else .32)
        for k, base in enumerate(c["rgb"]):
            raw = base*(1+shade[inner]) + .009*dot[inner]
            out[:,:,k] = _byte(raw + (tint[k]-raw)*abrasion)
        # PNG row numbers grow down, whereas OpenGL texture V grows up.
        gain = .5*c["relief"]
        x = gain*(relief[1:-1,:-2]-relief[1:-1,2:])
        y = gain*(relief[2:,1:-1]-relief[:-2,1:-1])
        cavity = _unit(-.45*mid[inner]-.5*dot[inner])
        out[:,:,6] = _byte(1-.043*cavity-.087*wear[inner])
        out[:,:,7] = _byte(c["rough"] + change[inner] + .115*wear[inner])
        if kind == "metal":
            out[:,:,8] = _byte(c["metal"]*(1-.59*abrasion))
        else:
            out[:,:,8] = round(255*c["metal"])
        out[:,:,9] = _byte(wear[inner])
        if c["details"]:
            detail_relief.apply(c["details"], out, first, self.w, self.h, c["relief"], x, y)
        z = 1/np.sqrt(1+x*x+y*y)
        out[:,:,3] = _byte(.5+.5*x*z)
        out[:,:,4] = _byte(.5+.5*y*z)
        out[:,:,5] = _byte(.5+.5*z)
        return out


def _write_band(writers,band):
    writers["BaseColor"].write(band[:,:,:3])
    writers["Normal"].write(band[:,:,3:6])
    writers["ORM"].write(band[:,:,6:9])
    mask = band[:,:,[8,6,9,7]]
    mask[:,:,3] = 255-mask[:,:,3]
    writers["Mask"].write(mask)


def _render(writers, palette, size, seed, buffer=None):
    # Full cells are independent squares. Empty cells are an inert neutral material.
    keys = sorted(palette)
    count = isqrt(len(keys)-1)+1
    edges = [i*size//count for i in range(count+1)]
    pad = size//256
    if edges[1] < 2*pad+16:
        raise ValueError("Too many palette entries for this resolution")
    layout = {}
    for row in range(count):
        height = edges[row+1]-edges[row]
        h = height - 2*pad
        tiles = []
        for col, name in enumerate(keys[row*count:(row+1)*count]):
            left, right = edges[col:col+2]
            w = right-left-2*pad
            cfg = palette[name]
            source = _swatch(cfg,w,h) if "swatch" in cfg else _Surface(name,cfg,w,h,seed)
            tiles.append((left,right,source))
            layout[name] = [left+pad, edges[row]+pad, w, h]
        for start in range(0,height,_BAND):
            stop = min(height,start+_BAND)
            band = np.empty((stop-start,size,10), np.uint8)
            band[:] = (112,117,120,128,128,255,255,150,0,0)
            lines = np.clip(np.arange(start,stop)-pad,0,h-1)
            first, end = int(lines[0]), int(lines[-1])+1
            for left, right, source in tiles:
                if isinstance(source, _Surface):
                    pixels = source.sample(first,end)
                else:
                    pixels = source[first:end]
                region = band[:,left:right]
                region[:,pad:-pad] = pixels[lines-first]
                # Duplicate both rows and columns, including all four diagonal corners.
                region[:,:pad] = region[:,pad:pad+1]
                region[:,-pad:] = region[:,-pad-1:-pad]
            if buffer is None:
                _write_band(writers,band)
            else:
                buffer[edges[row]+start:edges[row]+stop] = band
    return layout


def source_tiles(palette, size, seed):
    """Build private texture coordinates and pixels for a later seam bake."""
    settings = {name:_settings(name,entry) for name,entry in palette.items()}
    pixels = np.empty((size,size,10),np.uint8)
    layout = _render(None,settings,size,seed,buffer=pixels)
    return pixels,layout


def write_packed(family, pixels, output):
    """Write a packed family in the caller's unpublished build directory."""
    size = len(pixels)
    target = Path(output)/"Textures"
    with ExitStack() as files:
        writers = {kind: _Png(files.enter_context((target/f"{family}_{kind}.png").open("wb")),size,kind)
                   for kind in _MAPS}
        for first in range(0,size,_BAND):
            _write_band(writers,pixels[first:first+_BAND])
        for writer in writers.values():
            writer.finish()


def bake(family, palette, output, size, seed):
    """Write four PNGs to output/Textures. Return {name: [left, top, width, height]}."""
    if not isinstance(family, str) or not family.strip() or re.search(r'[<>:"/\\|?*\x00-\x1f]',family):
        raise ValueError("family must be a nonempty file name stem")
    if not isinstance(palette, dict) or not palette or not all(isinstance(k,str) and k for k in palette):
        raise ValueError("palette must contain named materials")
    size, seed = operator.index(size), operator.index(seed)
    if size not in (1024,2048,4096):
        raise ValueError("size must be 1024, 2048 or 4096")
    settings = {name:_settings(name,entry) for name,entry in palette.items()}
    target = Path(output) / "Textures"
    target.mkdir(parents=True,exist_ok=True)
    # Publish only after every writer has finished, even if a swatch cannot be read.
    with tempfile.TemporaryDirectory(prefix=".atlas-",dir=target) as temp:
        paths = {kind: Path(temp) / f"{family}_{kind}.png" for kind in _MAPS}
        with ExitStack() as files:
            writers = {kind: _Png(files.enter_context(path.open("wb")),size,kind)
                       for kind,path in paths.items()}
            layout = _render(writers,settings,size,seed)
            for writer in writers.values():
                writer.finish()
        for path in paths.values():
            path.replace(target / path.name)
    return layout
