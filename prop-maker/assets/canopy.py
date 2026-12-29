"""Static slate canopy. One continuous slope with no moving parts.

The eave and each raised lip change the silhouette. The staggered joints
within each row belong to the normal map. U follows the eave.
"""
from math import hypot

from geometry import Kit
from patterns import roof_courses
from surface import Surface


def build(*, width=2.4, run=1.32, rise=.74, rows=6, lip=.018, thickness=.115, columns=9):
    kit = Kit("canopy","Slate canopy")
    panel = kit.prop("Canopy","Slate canopy","Roof",mount="wall",view=(.76,.53,-1))
    s = Surface()
    roof_courses(s,width=width,run=run,rise=rise,rows=rows,lip=lip,thickness=thickness,
                 tiles=("tileA","tileB"),edge="fascia",soffit="underside")
    s.finish(panel)

    if type(columns) is not int or columns<2:
        raise ValueError("Use two or more tiles across the eave")
    step = width/columns
    span = width,hypot(run/rows,rise/rows-lip)

    def slate(offset,color):
        joints = [dict(kind="line",along="v",offset=(i+offset)*step-width/2,
                       width=min(.015,step/5),height=-.004,color="#1B242A")
                  for i in range(columns) if i+offset>0]
        return dict(kind="stone",color=color,rough=.73,span=span,details=joints)

    kit.palette("Roof",{
        "tileA":slate(0,"#516574"),
        "tileB":slate(.5,"#607584"),
        "fascia":dict(kind="stone",color="#354352",rough=.82),
        "underside":dict(kind="wood",color="#966241",rough=.74)})
    return kit
