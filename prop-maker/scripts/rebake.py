"""Reproject ten channels into a shared, non-overlapping UV atlas on the CPU."""
import numpy as np


# Four distinct positions along both axes also catch narrow, axis-aligned strips.
_SAMPLES = np.array([(-1,-3), (3,-1), (-3,1), (1,3)]) / 8
_ROWS = 64
_SRGB = np.arange(256,dtype=np.float32)/255
_LINEAR = np.where(_SRGB<=.04045, _SRGB/12.92, ((_SRGB+.055)/1.055)**2.4)


def _sample(source, uv):
    """Bilinear samples at texture pixel centres. PNG rows run downwards."""
    h,w = source.shape[:2]
    x = np.clip(uv[:,0]*w-.5,0,w-1)
    y = np.clip((1-uv[:,1])*h-.5,0,h-1)
    i,j = x.astype(np.int32),y.astype(np.int32)
    i1,j1 = np.minimum(i+1,w-1),np.minimum(j+1,h-1)
    dx,dy = (x-i).astype(np.float32)[:,None],(y-j).astype(np.float32)[:,None]
    top = source[j,i]*(1-dx)+source[j,i1]*dx
    bottom = source[j1,i]*(1-dx)+source[j1,i1]*dx
    return top + (bottom-top)*dy


def _encode_normals(vectors):
    lengths = np.linalg.norm(vectors,axis=1,keepdims=True)
    vectors /= np.maximum(1e-7,lengths)
    vectors[lengths[:,0]<1e-7] = (0,0,1)
    return (vectors+1)*127.5


def triangle(source, dest, occupied, old, new, basis, *, row=0, samples=None):
    """Rasterize a triangle, carrying its original sampling UVs and corner frames."""
    height,size = occupied.shape[:2]
    p = new.astype(np.float64)*size-.5
    p[:,1] = size-1-p[:,1]-row
    pad = .5 if samples is not None else 1e-7
    left,top = np.maximum(np.ceil(p.min(axis=0)-pad).astype(int),0)
    right,bottom = np.minimum(np.floor(p.max(axis=0)+pad).astype(int),(size-1,height-1))
    if left>right or top>bottom:
        return
    ab,ac = p[1]-p[0],p[2]-p[0]
    det = ab[0]*ac[1]-ab[1]*ac[0]
    if abs(det)<1.e-10:
        raise ValueError("Collapsed UV triangle")
    dx = np.arange(left,right+1)[None,:]-p[0,0]
    if samples is not None:
        dx = dx[...,None]+samples[:,0]
    for first in range(top,bottom+1,_ROWS):
        dy = np.arange(first,min(first+_ROWS,bottom+1))[:,None]-p[0,1]
        if samples is not None:
            dy = dy[...,None]+samples[:,1]
        b = (dx*ac[1]-dy*ac[0])/det
        c = (dy*ab[0]-dx*ab[1])/det
        keep = (b>=-1e-8)&(c>=-1e-8)&(b+c<=1+1e-8)
        hit = np.nonzero(keep)
        if not hit[0].size:
            continue
        s,t = b[hit],c[hit]
        weights = np.column_stack((1-s-t,s,t)).astype(np.float32)
        rgba = _sample(source,weights@old)
        # Both frames have the same normal. Rotate or reflect XY into the
        # destination tangent/bitangent basis, then restore a unit vector.
        a11,a12,a21,a22 = (weights@basis).T
        x,y,z = (rgba[:,3:6]-127.5).T
        normal = np.stack((a11*x+a12*y,a21*x+a22*y,z),axis=1)
        rgba[:,3:6] = _encode_normals(normal)
        index = (hit[0]+first, hit[1]+left, *hit[2:])
        dest[index] = np.rint(np.clip(rgba,0,255)).astype(np.uint8)
        occupied[index] = True


def _rasterize(source, triangles):
    """Resolve only covered samples. Empty atlas space must never darken a seam."""
    size = len(source)
    dest = np.empty_like(source)
    dest[:] = (112,117,120,128,128,255,255,150,0,0)
    mask = np.zeros(dest.shape[:2],bool)
    # Bin by image row so even a 4K bake needs just one band of extra samples.
    bands = [[] for row in range(0,size,_ROWS)]
    for tri in triangles:
        y = (1-tri[1][:,1].astype(np.float64))*size
        for band in range(int(y.min())//_ROWS, min(int(y.max())//_ROWS+1,len(bands))):
            bands[band].append(tri)
    for row,band in zip(range(0,size,_ROWS),bands):
        if not band:
            continue
        rows = slice(row,row+_ROWS)
        covered = np.zeros((*mask[rows].shape,len(_SAMPLES)),bool)
        pixels = np.zeros((*covered.shape,10),np.uint8)
        for tri in band:
            triangle(source,pixels,covered,*tri,row=row,samples=_SAMPLES)
        count = covered.sum(axis=2,dtype=np.float32)
        used = count>0
        # Only base color is sRGB. Blend it in linear light to avoid dark
        # outlines at material boundaries, then restore unit tangent normals.
        rgba = pixels.sum(axis=2,dtype=np.float32)[used]
        rgba[:,:3] = _LINEAR[pixels[...,:3]].sum(axis=2)[used]
        rgba /= count[used,None]
        rgb = rgba[:,:3]
        rgba[:,:3] = 255*np.where(rgb<=.0031308, 12.92*rgb, 1.055*rgb**(1/2.4)-.055)
        rgba[:,3:6] = _encode_normals(rgba[:,3:6]-127.5)
        dest[rows][used] = np.rint(rgba).astype(np.uint8)
        mask[rows] = used
    return dest,mask


def bleed(pixels, mask, width):
    """Extrude the nearest chart boundary, never replacing another chart's texels."""
    h,w = mask.shape
    interior = mask.copy()
    interior[1:] &= mask[:-1]
    interior[:-1] &= mask[1:]
    interior[:,1:] &= mask[:,:-1]
    interior[:,:-1] &= mask[:,1:]
    y,x = np.nonzero(mask & ~interior)
    for _ in range(width):
        if not len(y):
            break
        next_y,next_x = [],[]
        for dy,dx in ((0,-1),(0,1),(-1,0),(1,0),(-1,-1),(-1,1),(1,-1),(1,1)):
            a,b = np.clip(y+dy,0,h-1),np.clip(x+dx,0,w-1)
            free = ~mask[a,b]
            a,b = a[free],b[free]
            pixels[a,b] = pixels[y[free],x[free]]
            mask[a,b] = True
            next_y.append(a)
            next_x.append(b)
        y,x = np.concatenate(next_y),np.concatenate(next_x)


def _tangents(mesh, name):
    mesh.calc_tangents(uvmap=name)
    n = len(mesh.loops)
    tangent = np.empty(3*n, np.float32)
    sign = np.empty(n, np.float32)
    mesh.loops.foreach_get("tangent",tangent)
    mesh.loops.foreach_get("bitangent_sign",sign)
    mesh.free_tangents()
    return tangent.reshape(-1,3), sign


def _change_of_basis(mesh):
    old,sign_old = _tangents(mesh,"Source")
    new,sign_new = _tangents(mesh,"UVMap")
    normal = np.empty(3*len(mesh.loops),np.float32)
    mesh.loops.foreach_get("normal",normal)
    normal = normal.reshape(-1,3)
    before = np.cross(normal,old)*sign_old[:,None]
    after = np.cross(normal,new)*sign_new[:,None]
    return np.stack([np.sum(a*b,axis=1) for a in (new,after) for b in (old,before)],axis=1)


def transfer(meshes, source):
    """Keep only the packed UV set once all maps have been transferred."""
    from seam_uv import coords
    meshes = tuple(meshes)
    triangles = []
    for mesh in meshes:
        old,new = coords(mesh,"Source"),coords(mesh,"UVMap")
        basis = _change_of_basis(mesh)
        for tri in mesh.loop_triangles:
            ix = list(tri.loops)
            triangles.append((old[ix],new[ix],basis[ix]))
    dest,mask = _rasterize(source,triangles)
    for mesh in meshes:
        mesh.uv_layers.remove(mesh.uv_layers["Source"])
        mesh.uv_layers.active_index = 0
        mesh.uv_layers.active.active_render = True
        mesh.update()
    bleed(dest,mask,max(4,len(source)//256))
    return dest
