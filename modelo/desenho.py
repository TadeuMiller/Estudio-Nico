from functools import lru_cache
import skia as sk

from pathlib import Path
base = Path(__file__).parent
ink = "241934"
cream = "fff5dc"
gold = "ffda36"
teal = "13bbac"
dark = "087887"
red = "fa5146"
white = "ffffff"
skin = "c8794c"
hair = "402535"
c = None
face = sk.Typeface.MakeFromFile(str(base / "Montserrat_700Bold.ttf"))


@lru_cache(2048)
def _paint(hexcolor, w=0, a=255):
    p = sk.Paint(Color=(a << 24) + int(hexcolor, 16), AntiAlias=True)
    if w:
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeJoin(sk.Paint.kRound_Join)
        p.setStrokeCap(sk.Paint.kRound_Cap)
    return p


def paint(hexcolor, w=0, a=1):
    return _paint(hexcolor, w, int(round(max(0, min(1, a)) * 31)) * 255 // 31)


def oval(x, y, a, b, col, w=5):
    r = sk.Rect.MakeXYWH(x - a, y - b, a * 2, b * 2)
    c.drawOval(r, paint(col))
    if w:
        c.drawOval(r, paint(ink, w))


def rect(x, y, a, b, col, r=10, w=5):
    bounds = sk.Rect.MakeXYWH(x, y, a, b)
    c.drawRoundRect(bounds, r, r, paint(col))
    if w:
        c.drawRoundRect(bounds, r, r, paint(ink, w))


def line(x, y, u, v, col=ink, w=5):
    c.drawLine(x, y, u, v, paint(col, w))


def path(points, col, w=5):
    shape = sk.Path()
    shape.moveTo(*points[0])
    for pt in points[1:]:
        shape.lineTo(*pt)
    shape.close()
    c.drawPath(shape, paint(col))
    if w:
        c.drawPath(shape, paint(ink, w))


def arc(x, y, u, v, a, b, w=5, col=ink):
    shape = sk.Path()
    shape.moveTo(x, y)
    shape.quadTo(u, v, a, b)
    c.drawPath(shape, paint(col, w))


def at(x, y, z=1, angle=0):
    c.save()
    c.translate(x, y)
    c.rotate(angle)
    c.scale(z, z)


def bolt(x, y, z=1):
    at(x, y, z)
    path(
        [(-6, -19), (11, -19), (3, -4), (16, -4), (-10, 21), (-4, 4), (-17, 4)], gold, 3
    )
    c.restore()


ROUPAS = {"casual": ("ff822e", "dc5041", teal)}
