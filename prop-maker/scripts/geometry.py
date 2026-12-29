"""Indexed hard-surface primitives and a small, Blender-independent prop recipe API."""
import copy
from itertools import product
from math import cos, sin, radians, sqrt, pi, isfinite
import re

from relief import detail_plan

_RESERVED = {'CON','AUX','PRN','NUL',*(prefix+str(n) for prefix in ('COM','LPT') for n in range(1,10))}

def identifier(value, slug=False):
    pattern = r'[a-z][a-z0-9-]{0,47}' if slug else r'[A-Za-z][A-Za-z0-9_]{0,47}'
    if not isinstance(value, str) or not re.fullmatch(pattern, value) or value.upper() in _RESERVED:
        raise ValueError(f'Invalid {"slug" if slug else "identifier"} {value!r}')
    return value


def point(v):
    v = tuple(float(n) for n in v)
    if len(v) != 3 or not all(isfinite(n) for n in v):
        raise ValueError(f'Expected three finite values, got {v}')
    return v


X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
AXES=(X,Y,Z)
FRONT=(0,0,-1)
ZERO=(0,0,0)
TAU=2*pi


def add(a,b): return (a[0]+b[0],a[1]+b[1],a[2]+b[2])
def sub(a,b): return (a[0]-b[0],a[1]-b[1],a[2]-b[2])
def mul(a,s): return (a[0]*s,a[1]*s,a[2]*s)
def dot(a,b): return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def length(a): return sqrt(dot(a,a))
def cross(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def mix(a,b,t): return add(a,mul(sub(b,a),t))
def unit(a):
    l=length(a)
    if l<1.e-10: raise ValueError('zero vector')
    return mul(a,1/l)


def rotate(v,rot):
    x,y,z=v
    a,b,c=map(radians,rot)
    y,z=y*cos(a)-z*sin(a),y*sin(a)+z*cos(a)
    x,z=x*cos(b)+z*sin(b),-x*sin(b)+z*cos(b)
    return x*cos(c)-y*sin(c),x*sin(c)+y*cos(c),z


def frame(n,up=Z):
    if abs(dot(n,up))>.9999: up=Y if abs(n[1])<.96 else X
    u=unit(cross(up,n))
    return u,cross(n,u)


def corner(p,u,v,a,b):
    return add(add(p,mul(u,a)),mul(v,b))


def bounds(points):
    dims=list(zip(*points))
    return tuple(map(min,dims)),tuple(map(max,dims))


def projected(poly):
    # Orient upright wall patterns by gravity. Caps instead use the local horizontal plane.
    e=sub(poly[1],poly[0])
    normal=cross(e,sub(poly[-1],poly[0]))
    if length(normal)<1e-10:
        normal=max((cross(e,sub(p,poly[0])) for p in poly[2:]),key=length)
    n=unit(normal)
    up=Y if abs(n[1])<.89 else Z
    right=unit(cross(n,up))
    up=cross(right,n)
    u=[dot(p,right) for p in poly]
    v=[dot(p,up) for p in poly]
    x,y=min(u),min(v)
    w,h=max(u)-x,max(v)-y
    if min(w,h)<1e-8: raise ValueError('Degenerate projected polygon')
    return [((a-x)/w,(b-y)/h) for a,b in zip(u,v)]


def orient(verts,faces):
    """Give each closed shell a consistent, outward winding in numeric XYZ."""
    return _winding(verts,faces)[0]


def _winding(verts,faces):
    paired={}
    closed=set()
    neighbours=[[] for _ in faces]
    for i,f in enumerate(faces):
        if len(set(f))!=len(f) or len(f)<3:
            raise ValueError('Invalid face')
        for a,b in zip(f,f[1:]+f[:1]):
            edge=(min(a,b),max(a,b))
            if min(edge)<0 or max(edge)>=len(verts) or edge in closed:
                raise ValueError(f'Nonmanifold or invalid edge {edge}')
            if edge in paired:
                closed.add(edge)
                j,d=paired.pop(edge)
                reverse=d==(a<b)
                neighbours[i].append((j,reverse))
                neighbours[j].append((i,reverse))
            else:
                paired[edge]=(i,a<b)
    if paired:
        raise ValueError(f'Shell has {len(paired)} open edges')
    reverse={}
    shells=0
    for i in range(len(faces)):
        if i in reverse:continue
        shells+=1
        island=[i]
        reverse[i]=False
        vol=0
        p=verts[faces[i][0]]
        for fi in island:
            for j,flip in neighbours[fi]:
                winding=reverse[fi]^flip
                if j not in reverse:
                    reverse[j]=winding
                    island.append(j)
                elif winding!=reverse[j]:
                    raise ValueError('Non-orientable surface')
            f=faces[fi]
            v0=sub(verts[f[0]],p)
            for j in range(1,len(f)-1):
                vol+=(-1 if reverse[fi] else 1)*dot(v0,cross(sub(verts[f[j]],p),sub(verts[f[j+1]],p)))
        if abs(vol)<1.e-13:
            raise ValueError('Zero volume')
        if vol<0:
            for j in island:reverse[j]=not reverse[j]
    return reverse,shells


class Part:
    """Closed shells in the part's own pivot space. One part is one rigid object."""
    def __init__(self, name, pivot=ZERO):
        self.name=identifier(name)
        self.pivot=point(pivot)
        self.joint=None
        self.verts=[]
        self.faces=[]
        self.mats=[]
        self.uv=[]
        self.smooth=[]
        self.seams=set()
        self.profile_seams=set()
        # Like the vertex buffer, this list is shared by rigid instances.
        # Each solid records its edge-connected shell count. A patch records zero.
        self._blocks=[]

    @property
    def components(self):
        return sum(self._blocks)

    @property
    def patches(self):
        return self._blocks.count(0)

    def seam(self, ids, closed=False):
        """Mark a path of existing edges without splitting geometry."""
        path = list(ids)
        if len(path) < 2:
            raise ValueError("A seam needs two or more vertices")
        if closed:
            path.append(path[0])
        for a,b in zip(path,path[1:]):
            self.seams.add((min(a,b),max(a,b)))

    def _append(self,verts,faces,mats,uv=None,smooth=False,solid=True):
        if len(faces)!=len(mats):raise ValueError((self.name,len(faces),len(mats)))
        rev,shells=_winding(verts,faces) if solid else ({},0)
        base=len(self.verts)
        self.verts.extend(verts)
        for i,f in enumerate(faces):
            tex=uv[i] if uv is not None else projected([verts[p] for p in f])
            if rev.get(i):
                f=f[::-1]
                tex=tex[::-1]
            self.faces.append(tuple(p+base for p in f))
            self.mats.append(mats[i])
            self.uv.append(tex)
            self.smooth.append(smooth if isinstance(smooth,bool) else smooth[i])
        self._blocks.append(shells)

    def mesh(self,verts,faces,mat):
        faces=[tuple(f) for f in faces]
        colors=[mat]*len(faces) if isinstance(mat,str) else list(mat)
        self._append([tuple(p) for p in verts],faces,colors)

    def box(self,p,size,mat,b=0,rot=ZERO,*,face_mats=None):
        if min(size)<=0 or b<0 or b*2>=min(size):
            raise ValueError(f'{self.name} invalid box {p} {size} cut={b}')
        if face_mats is None:
            face_mats={}
        if not isinstance(face_mats,dict) or set(face_mats)-{"+X","-X","+Y","-Y","+Z","-Z"}:
            raise ValueError("Use signed local box axes, such as -Z, for face_mats")
        # A single chamfer loop crosses each of the twelve edges, no overlapping inner boxes.
        verts=[]
        faces=[]
        ids={}
        local=[]
        overrides={}
        half=mul(size,.5)
        for signs in product((-1,1),repeat=3):
            for k in (range(3) if b else [0]):
                q=tuple(signs[i]*(half[i]-(b if i!=k else 0)) for i in range(3))
                ids[signs,k]=len(verts)
                local.append(q)
                verts.append(add(p,rotate(q,rot) if rot!=ZERO else q))
            if b:faces.append(tuple(ids[signs,i] for i in range(3)))
        loop=((-1,-1),(1,-1),(1,1),(-1,1))
        for i in range(3):
            j,k=(i+1)%3,(i+2)%3
            for s in (-1,1):
                f=[]
                for a,c in loop:
                    signs=[0,0,0]
                    signs[i],signs[j],signs[k]=s,a,c
                    f.append(ids[tuple(signs),i if b else 0])
                side=("+" if s>0 else "-")+"XYZ"[i]
                if side in face_mats:
                    # Establish the outward local normal before projecting. Turning
                    # the object must never mirror or rotate its printed details.
                    if s<0:
                        f.reverse()
                    overrides[len(faces)]=face_mats[side]
                faces.append(tuple(f))
            if b:
                for a,c in loop:
                    signs=[0,0,0]
                    signs[i],signs[j],signs[k]=-1,a,c
                    lo=tuple(signs)
                    signs[i]=1
                    hi=tuple(signs)
                    faces.append((ids[lo,j],ids[hi,j],ids[hi,k],ids[lo,k]))
        if not overrides:
            self.mesh(verts,faces,mat)
            return
        colors=[overrides.get(i,mat) for i in range(len(faces))]
        uv=[projected([(local if i in overrides else verts)[v] for v in f])
            for i,f in enumerate(faces)]
        self._append(verts,faces,colors,uv)

    def beam(self,a,b,w,d,mat,cut=0):
        u,v=frame(unit(sub(b,a)))
        x,y=w*.5,d*.5
        if min(x,y)<=cut or cut<0:raise ValueError(f'{self.name} beam {(w,d,cut)}')
        t=cut
        outline=[(-x,-y),(x,-y),(x,y),(-x,y)] if not t else [
            (-x+t,-y),(x-t,-y),(x,-y+t),(x,y-t),(x-t,y),(-x+t,y),(-x,y-t),(-x,-y+t)]
        rings=[[corner(p,u,v,s,h) for s,h in outline] for p in (a,b)]
        self.loft(rings,mat,continuous=False)

    def loft(self,rings,mat,continuous=False,smooth=False,loop=False,*,join_uv=False,caps=(None,None)):
        """A station-to-station surface, capped or closed back on itself."""
        count=len(rings)
        n=len(rings[0]) if rings else 0
        if count < (3 if loop else 2) or n<3 or not all(len(r)==n for r in rings):
            raise ValueError('Need matching, nonempty cross-sections')
        if len(caps)!=2 or (loop and any(caps)):
            raise ValueError('Supply two cap materials only on a non-looping loft')
        if not isinstance(mat,str) and len(mat)!=count:
            raise ValueError('Supply one material or one entry per station')
        if join_uv and (not continuous or (not isinstance(mat,str) and not all(isinstance(m,str) for m in mat))):
            raise ValueError('join_uv needs continuous UVs with a single material per station')
        verts=[v for row in rings for v in row]
        faces=[]; keys=[]; soft=[]; uv=[]
        rows=count if loop else count-1
        lengths=[0.]
        for j in range(rows):
            lengths.append(lengths[-1]+sum(length(sub(a,b)) for a,b in zip(rings[j],rings[(j+1)%count]))/n)
        if lengths[-1]<=1.e-8:raise ValueError(f'{self.name} collapsed sweep')
        def push(f,key,sm,st=None):
            faces.append(f); keys.append(key); soft.append(sm)
            uv.append(st if st is not None else projected([verts[i] for i in f]))
        def key(j,i):
            s=mat if isinstance(mat,str) else mat[j]
            return s if isinstance(s,str) else s[i]
        # A UV run shares the V value on both sides of an internal edge loop.
        # At a new tile, restart at zero. Keep the old per-band mapping by default.
        run_end=0
        for j in range(rows):
            low=j*n
            high=((j+1)%count)*n
            v0,v1=lengths[j]/lengths[-1],lengths[j+1]/lengths[-1]
            if join_uv and not isinstance(mat,str):
                if j==run_end:
                    start=lengths[j]
                    run_end=j+1
                    while run_end<rows and mat[(run_end+1)%count]==mat[(j+1)%count]:
                        run_end+=1
                    distance=lengths[run_end]-start
                    if distance<=1.e-8:raise ValueError('Collapsed UV run')
                v0,v1=(lengths[j]-start)/distance,(lengths[j+1]-start)/distance
            elif isinstance(mat,(list,tuple)) and isinstance(mat[(j+1)%count],str):
                v0,v1=0.,1.
            for i in range(n):
                k=(i+1)%n
                st=[(i/n,v0),((i+1)/n,v0),((i+1)/n,v1),(i/n,v1)] if continuous else None
                push((low+i,low+k,high+k,high+i),key((j+1)%count,i),smooth,st)
        if not loop:
            push(tuple(range(n-1,-1,-1)),caps[0] or key(0,0),False)
            push(tuple(range((count-1)*n,count*n)),caps[1] or key(count-1,0),False)
        base=len(self.verts)
        self._append(verts,faces,keys,uv,soft)
        # Supply a longitudinal opening and end cuts for stand-alone sweeps.
        # A hand-authored seam network overrides these suggestions.
        for j in range(rows):
            a,b=base+j*n,base+((j+1)%count)*n
            self.profile_seams.add((min(a,b),max(a,b)))
        for j in ((0,) if loop else (0,count-1)):
            start=base+j*n
            self.profile_seams.update((start+i,start+i+1) for i in range(n-1))
            self.profile_seams.add((start,start+n-1))

    def lathe(self,base,axis,profile,n=16,*,join_uv=False,caps=(None,None)):
        axis=unit(axis)
        u,v=frame(axis)
        rings=[]
        for h,r,_ in profile:
            if r<=0:raise ValueError(f'{self.name} radius {r}')
            p=add(base,mul(axis,h))
            rings.append([corner(p,u,v,r*cos(i*TAU/n),r*sin(i*TAU/n)) for i in range(n)])
        self.loft(rings,[s[2] for s in profile],True,n>=10,join_uv=join_uv,caps=caps)

    def rod(self,a,b,r,mat,n=12,r2=None):
        axis=sub(b,a)
        self.lathe(a,axis,[(0,r,mat),(length(axis),r if r2 is None else r2,mat)],n)

    def ring(self,p,axis,r,t,mat,n=16,k=6):
        axis=unit(axis)
        if r<=t or t<=0 or min(n,k)<3:raise ValueError("Invalid torus profile")
        axis=unit(axis)
        u,v=frame(axis)
        rings=[]
        for i in range(n):
            q=add(mul(u,cos(i*TAU/n)),mul(v,sin(i*TAU/n)))
            rings.append([corner(p,q,axis,r+t*cos(j*TAU/k),t*sin(j*TAU/k)) for j in range(k)])
        self.loft(rings,mat,True,True,True)

    def pipe(self,points,r,mat,n=8,*,up=None,join_uv=False):
        """Sweep one closed tube. Radii and materials may be given per station."""
        radii=list(r) if isinstance(r,(tuple,list)) else [r]*len(points)
        if (n<3 or len(points)<2 or len(radii)!=len(points) or
                any(not isfinite(x) or x<=0 for x in radii)):
            raise ValueError('Pipe requires 2+ stations, a positive radius per station and 3+ sides')
        if not isinstance(mat,str) and len(mat)!=len(points):
            raise ValueError('Supply one material or one per pipe station')
        if up is not None:
            up=unit(point(up))
        tangents=[unit(sub(b,a)) for a,b in zip(points,points[1:])]
        rings=[]
        u,v=frame(tangents[0])
        for i,p in enumerate(points):
            a=tangents[max(0,i-1)]; b=tangents[min(i,len(tangents)-1)]
            tangent=unit(add(a,b))
            if up is None:
                new_u=sub(u,mul(tangent,dot(tangent,u)))
                u=unit(new_u) if length(new_u)>1.e-5 else frame(tangent)[0]
            else:
                u=unit(cross(up,tangent))
            v=cross(tangent,u)
            radius=radii[i]
            rings.append([corner(p,u,v,radius*cos(j*TAU/n),radius*sin(j*TAU/n)) for j in range(n)])
        self.loft(rings,mat,True,True,join_uv=join_uv)


    def patch(self, center, right, up, mat):
        """A single printed face. Supply full-width and full-height vectors."""
        if length(cross(right,up))<1.e-9:
            raise ValueError("Flat artwork needs two independent directions")
        coords=[(0,0),(0,1),(1,1),(1,0)]
        self._append([corner(center,right,up,x-.5,y-.5) for x,y in coords],
                     [(0,1,2,3)],[mat],[coords],solid=False)


class Prop(Part):
    def __init__(self,key,label,family,group,mount,view):
        super().__init__('Body')
        self.key=identifier(key)
        self.label=label
        self.family=identifier(family)
        self.group=group
        self.mount=mount
        self.view=unit(point(view))
        self.parts=[self]

    def part(self,name,pivot,like=None,*,joint=None):
        """Declare a moving rigid body. Instances inherit the source joint by default."""
        if any(p.name.casefold()==name.casefold() for p in self.parts):
            raise ValueError(f'Duplicate part {name} in {self.key}')
        if len(self.key)+len(name)>58:
            raise ValueError(f'Shorten the part name {name} to preserve it in Blender')
        if like is not None:
            if like not in self.parts[1:]:
                raise ValueError('Use a movable part of this prop as the source')
            obj=copy.copy(like)
            obj.name=identifier(name)
            obj.pivot=point(pivot)
        else:
            obj=Part(name,pivot)
        if joint is not None:
            if joint == "ball":
                obj.joint={"type":"ball"}
            elif isinstance(joint,(tuple,list)) and len(joint)==2 and joint[0] in ("rotate","slide"):
                obj.joint={"type":joint[0],"axis":list(unit(point(joint[1])))}
            else:
                raise ValueError(f"{self.key}/{name}: use joint=('rotate', axis), ('slide', axis) or 'ball'")
        self.parts.append(obj)
        return obj

    def info(self):
        topology={}
        sources={}
        for obj in self.parts:
            if not obj.faces or not obj.components:
                raise ValueError(f'{self.key}/{obj.name} has no closed solid')
            counts=dict(shells=obj.components,patches=obj.patches,vertices=len(obj.verts),
                        triangles=sum(len(f)-2 for f in obj.faces))
            if obj.joint:
                counts["joint"]=obj.joint
            source=sources.setdefault(id(obj.verts),obj.name)
            if source!=obj.name:
                counts["sharedWith"]=source
            topology[obj.name]=counts
        lo,hi=bounds(add(point(p),part.pivot) for part in self.parts for p in part.verts)
        ref={'ground':lo[1],'wall':hi[2],'ceiling':hi[1]}.get(self.mount)
        if ref is None or abs(ref)>.0001 or (self.mount=='wall' and abs(lo[1])>.0001):
            raise ValueError(f'{self.key} fails {self.mount} pivot check {lo} to {hi}')
        def xyz(p):return [round(n,6) for n in p]
        return dict(id=self.key,label=str(self.label),family=self.family,group=str(self.group),
                    mount=self.mount,min=xyz(lo),max=xyz(hi),size=xyz(sub(hi,lo)),
                    view=list(self.view),parts=[p.name for p in self.parts],
                    pivots={p.name:xyz(p.pivot) for p in self.parts},
                    topology=topology,
                    triangles=sum(p["triangles"] for p in topology.values()),
                    vertices=sum(p["vertices"] for p in topology.values()),
                    surfaces=sorted({m for p in self.parts for m in p.mats}))


def place(key,position=ZERO,yaw=0,scale=1):
    if not isfinite(yaw) or not isfinite(scale) or scale<=0:
        raise ValueError('Placement expects finite yaw and positive scale')
    return dict(id=identifier(key),p=list(point(position)),yaw=yaw,scale=scale)


class Kit:
    def __init__(self,slug,title,*,unwrap=True):
        self.slug=identifier(slug,True)
        self.title=str(title)
        self.unwrap=unwrap
        self.palettes={}
        self.props={}
        self.clusters=[]
        self._ids=set()

    def palette(self,key,swatches):
        identifier(key)
        if not swatches or key.casefold() in (v.casefold() for v in self.palettes):
            raise ValueError('Empty or duplicate atlas '+key)
        self.palettes[key]=swatches

    def _reserve(self,key):
        folded=identifier(key).casefold()
        if folded in self._ids:
            raise ValueError('Duplicate prop or layout '+key)
        self._ids.add(folded)

    def prop(self,key,label,family,group='Props',mount='ground',view=(.72,.46,-1)):
        self._reserve(key)
        obj=Prop(key,label,family,group,mount,view)
        self.props[key]=obj
        return obj

    def cluster(self,key,label,items,view=(.55,.55,-1),mount='ground'):
        self._reserve(key)
        if not items or mount not in ('ground','ceiling','wall'):
            raise ValueError(f'Invalid layout {key}')
        self.clusters.append(dict(id=key,label=str(label),mount=mount,
                                  view=list(unit(point(view))),items=list(items)))

    def _check_geometry(self):
        """UV mapping never changes which surfaces must be connected."""
        from surface import check_edges, check_surface
        checked=set()
        for p in self.props.values():
            for part in p.parts:
                name=f"{p.key}/{part.name}"
                if part is not p and not part.joint:
                    raise ValueError(f"{name}: missing joint. Extend the body's open loops for fixed "
                                     "features. Declare a joint only for independent motion.")
                if id(part.verts) in checked:
                    continue
                checked.add(id(part.verts))
                if part.components!=1 or part.patches:
                    raise ValueError(f"{name}: {part.components} closed shells, {part.patches} open patches. "
                                     "Build one continuous shell with shared boundary indices.")
                check_surface(part.verts,part.faces,part.seams,name)
            # Shared meshes can still collide when placed at different pivots.
            check_edges((f"{p.key}/{part.name}", [add(v,part.pivot) for v in part.verts], part.faces)
                        for part in p.parts)

    def manifest(self,size):
        if not self.props:raise ValueError('No props in the recipe')
        self._check_geometry()
        detailed={}
        for family,palette in self.palettes.items():
            detailed[family]=set()
            for name,spec in palette.items():
                plan=detail_plan(name,spec)
                if plan and float(spec.get("relief",1))>0 and any(d["height"] for d in plan[1]):
                    detailed[family].add(name)
        rows=[p.info() for p in self.props.values()]
        for entry in rows:
            family=entry['family']
            if family not in self.palettes:raise ValueError(f'Missing palette {family}')
            missing=set(entry['surfaces'])-self.palettes[family].keys()
            if missing:raise ValueError(f'{entry["id"]} missing swatches {missing}')
            entry['normalDetails']=sorted(detailed[family].intersection(entry['surfaces']))
        for layout in self.clusters:
            for spec in layout['items']:
                if spec['id'] not in self.props:raise ValueError(f'Unknown placement {spec["id"]}')
                place(spec['id'],spec['p'],spec['yaw'],spec['scale'])
        return dict(format=1,slug=self.slug,title=self.title,units='metre',up='+Y',front='-Z',
                    atlases=[dict(id=k,size=size) for k in self.palettes],assets=rows,clusters=self.clusters)
