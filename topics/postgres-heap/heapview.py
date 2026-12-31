"""
Widgets specific to the postgres-heap topic: the free space map bar. HeapView,
the article's running example (two indexes + heap page 0), is shared with the
other database topics and lives in common/dbviews.py.
"""
from dbviews import *


def fsm_bar(clip, x, y, frac, label="page 0", note=None, width=4.6):
    """Free space map: a title and one bar of free space for a page.
    Returns (group, fill); fill.scale_x(t, f) changes the free fraction."""
    g = Group(clip, x, y, Z_PANEL, name=clip._name("FSM"))
    clip.text("free space map", 0.02, 0.0, 0.25, WHITE, weight="bold", parent=g)
    clip.text(note or "approx. free space per page", 0.02 + 15 * clip.ADV * 0.25, 0.0, 0.2, MUTED, parent=g)
    clip.text(label, 0.02, -0.58, 0.22, WHITE, weight="medium", parent=g)
    bx = 0.02 + (len(label) + 1.5) * clip.ADV * 0.22
    clip.rect(width, 0.28, PANEL_HI, x=bx, y=-0.58, z=0.0, parent=g, anchor="left", radius=0.05)
    fill = clip.rect(width, 0.28, GREEN, x=bx, y=-0.58, z=0.05, parent=g, anchor="left", radius=0.05)
    fill.obj.scale.x = frac
    clip.text("free", bx + width + 0.18, -0.58, 0.2, GREEN, weight="medium", parent=g)
    return g, fill
