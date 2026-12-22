# The malang: a wandering dervish in a patchwork robe, standing where zero would be.
# He whirls once for every step of a calculation. Ask him, and he tells you
# something true about the number on the screen.
# Waleed Khan

import math

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainterPath, QPen, QPolygonF

from engine import show
from theme import CREAM, MARIGOLD, THREAD

PATCHES = [MARIGOLD, QColor("#2E7D5B"), CREAM, THREAD, QColor("#1D5C74"), MARIGOLD,
           QColor("#8E2F4A"), CREAM, QColor("#2E7D5B"), THREAD]
SKIN, HAIR, SHIRT = QColor("#B97F55"), QColor("#2A1A14"), QColor("#2E7D5B")


def draw(p, at, height, turn, speed):
    """turn is how far he has whirled, in radians. speed 0 to 1 lifts the robe."""
    p.save()
    p.translate(at)
    p.scale(height / 100, height / 100)
    p.setPen(Qt.PenStyle.NoPen)

    # The robe is a cone cut into patches. Only patches facing us are drawn.
    waist, hem = 9, 27 + 25 * speed
    low, sway = 44 - 10 * speed, 4 + 5 * speed
    slices = 4                                  # small pieces make the hem round
    count = len(PATCHES) * slices
    for i in range(count):
        a, b = (2 * math.pi * k / count + turn for k in (i, i + 1.06))
        if math.cos((a + b) / 2) < 0:
            continue
        p.setBrush(PATCHES[i // slices])
        p.drawPolygon(QPolygonF([
            QPointF(waist * math.sin(a), 0), QPointF(waist * math.sin(b), 0),
            QPointF(hem * math.sin(b), low + sway * math.cos(b)),
            QPointF(hem * math.sin(a), low + sway * math.cos(a))]))

    # One hand open to the sky, one to the earth.
    sleeve = QPen(SHIRT, 7, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
    for hand, elbow in ((QPointF(-29, -36), QPointF(-21, -16)), (QPointF(29, -3), QPointF(19, -19))):
        arm = QPainterPath(QPointF(0, -20))
        arm.quadTo(elbow, hand)
        p.setPen(sleeve)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawPath(arm)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(SKIN)
        p.drawEllipse(hand, 3.6, 3.6)
    p.setBrush(SHIRT)
    p.drawRoundedRect(QRectF(-10, -25, 20, 27), 6, 6)
    p.setBrush(THREAD)
    p.drawRect(QRectF(-10, -3, 20, 4))

    # Long hair, head, and a tall felt cap.
    p.setBrush(HAIR)
    p.drawRoundedRect(QRectF(-9, -42, 18, 22), 7, 7)
    p.setBrush(SKIN)
    p.drawEllipse(QPointF(0, -35), 6.5, 7.5)
    p.setBrush(MARIGOLD)
    p.drawPolygon(QPolygonF([QPointF(-8, -39), QPointF(8, -39), QPointF(5, -56), QPointF(-5, -56)]))
    p.setBrush(THREAD)
    p.drawRect(QRectF(-8, -41, 16, 3))
    p.restore()


def factors(n):
    found, d = [], 2
    while d * d <= n:
        while n % d == 0:
            found.append(d)
            n //= d
        d += 1 if d == 2 else 2
    return found + [n] if n > 1 else found


def tell(value):
    """Something true about a number."""
    name = show(value)
    if value == 0:
        return "Zero. Add it to anything and nothing changes."
    if value < 0:
        return f"{name} is as far from zero as {show(-value)}, facing the other way."
    if abs(value) >= 10**12:
        return f"{value.adjusted() + 1} digits before the point. I can't walk that far."
    if value != value.to_integral_value():
        if show(value).replace(",", "") != f"{value.normalize():f}":
            return "This one keeps going. The screen only shows its beginning."
        top, bottom = value.as_integer_ratio()
        exact = bottom & (bottom - 1) == 0      # is the bottom a power of two?
        return f"{name} is {top:,}/{bottom:,}. Binary {'can' if exact else 'can never'} write it exactly."
    n = int(value)
    if n == 1:
        return "One. It divides every whole number."
    if n in (6, 28, 496, 8128, 33550336):
        return f"{name} is perfect: its smaller divisors add up to it."
    parts = factors(n)
    if len(parts) == 1:
        return f"{name} is prime. Only 1 and itself divide it."
    root = math.isqrt(n)
    if root * root == n:
        return f"{name} is a square: {root:,} × {root:,}."
    return f"{name} is made of " + " × ".join(f"{q:,}" for q in parts) + "."
