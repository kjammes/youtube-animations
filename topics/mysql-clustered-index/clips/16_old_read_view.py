"""16 · Two sessions, one row: session A took its read view before the change,
so it follows the roll pointer and still reads 250.

Article: "Seeing an old version".
"""
from cindex import *

clip = Clip("16_old_read_view", "reading an old version", number=16)
CX, CW = -4.65, 4.9


class Session:
    def __init__(self, name, y, h, t):
        self.y, self.h = y, h
        self.g = clip.box(CW, h, PANEL, LINE, 0.025, x=CX, y=y, radius=0.1)
        self.g.show(t)
        clip.text(name, CX - CW / 2 + 0.02, y + h / 2 + 0.3, 0.3, WHITE, weight="bold").show(t)
        self.n = 0
    def say(self, t, *lines, color=WHITE):
        for s in lines:
            clip.text(s, CX - CW / 2 + 0.25, self.y + self.h / 2 - 0.36 - 0.41 * self.n, 0.27, color, "left", "medium").rise(t, 0.1)
            self.n += 1
        clip.sfx(t, "note")


A = Session("session A", 1.02, 2.8, 0.2)
B = Session("session B", -2.1, 1.15, 0.3)
iv = InnoView(clip, rows=[(2, 751, "U1", "invincible", 250, "live")], sec=False, capacity=1, undo_capacity=2, left=-1.45, y=2.1,
              size=0.35, row_h=0.6, pad=0.21, vgap=1.45, cols=["id", "trx_id", "roll_ptr", "owner", "balance"],
              undo_cols=["record", "old value", "old trx_id", "old roll_ptr"], primary_note="the newest version",
              undo_rows=[("U1", "id 2", "balance 200", 750, "-")])
P, U = iv.primary, iv.undo
P.rows[2]["cells"][P.col_index("roll_ptr")].tint(0.0, BLUE, 0.0)
iv.show(0.4)

clip.steps([
    (0.5, "session A takes its read view now"),
    (2.6, "session B changes the row and commits"),
    (5.3, "A reads the row, but its read view can't see 752"),
    (7.4, "so it follows the roll pointer into the undo log"),
    (9.1, "751 is visible: A gets the version with 250"),
    (11.0, "once A commits, the same query returns 290"),
])
A.say(1.0, "START TRANSACTION", "  WITH CONSISTENT SNAPSHOT;")
t = 2.8
B.say(t, "UPDATE accounts SET balance = 290", "  WHERE id = 2;")
iv.add_undo(("U2", "id 2", "balance 250", 751, "U1"), t=t + 0.5)
U.rows["U2"]["cells"][3].tint(t + 0.55, BLUE, 0.01)
P.set(t + 1.2, 2, "balance", 290, RED, settle=1.2)
P.set(t + 1.4, 2, "trx_id", 752, RED, settle=1.2)
P.set(t + 1.6, 2, "roll_ptr", "U2", BLUE)
t = 5.4
A.say(t, "SELECT balance FROM accounts", "  WHERE id = 2;")
P.flash(t + 0.6, 2, RED, 0.09, hold=1.2); clip.sfx(t + 0.6, "tick")
no = clip.pill("752: not in A's read view", P.x0 + 0.02, P.y0 - P.H - 0.42, 0.26, RED, BG, align="left"); no.pop(t + 0.9, sfx="error")
xr = max(P.x0 + P.W, U.x0 + U.W) + 0.06
a = clip.arrow(P.row_right(2, dx=0.06), U.row_right("U2", dx=0.06), (0.75, 0), (0.75, 0), color=BLUE)
a.draw(7.5, 0.6)
U.mark(8.1, "U2", WHITE, 0.05)
t = 9.1
U.flash(t, "U2", GREEN, 0.09, hold=None)
yes = clip.pill("751: visible to A", P.x0 + 0.02, U.y0 - U.H - 0.4, 0.26, GREEN, BG, align="left"); yes.pop(t + 0.2, sfx="confirm")
res = clip.pill("250", CX + CW / 2 - 0.25, A.y + A.h / 2 - 0.36 - 0.41 * 3, 0.27, GREEN, BG, align="right"); res.pop(t + 0.7)
t = 11.0
A.say(t + 0.1, "COMMIT;")
A.say(t + 0.5, "the same SELECT again", color=MUTED)
a.fade(t, 0.25); no.hide(t); yes.hide(t); U.unmark(t, "U2")
P.flash(t + 0.6, 2, GREEN, 0.09, hold=None)
clip.pill("290", CX + CW / 2 - 0.25, A.y + A.h / 2 - 0.36 - 0.41 * 5, 0.27, GREEN, BG, align="right").pop(t + 0.9, sfx="confirm")
clip.finish(hold=1.8)
