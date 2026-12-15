"""Caixa retangular simples usada por hitboxes, hurtboxes e pushboxes."""


class Box:
    __slots__ = ("x", "y", "w", "h")

    def __init__(self, x, y, w, h):
        self.x, self.y, self.w, self.h = x, y, w, h

    @property
    def left(self):
        return self.x

    @property
    def right(self):
        return self.x + self.w

    @property
    def top(self):
        return self.y

    @property
    def bottom(self):
        return self.y + self.h

    @property
    def cx(self):
        return self.x + self.w / 2

    @property
    def cy(self):
        return self.y + self.h / 2

    def overlaps(self, o):
        return (self.x < o.x + o.w and o.x < self.x + self.w and
                self.y < o.y + o.h and o.y < self.y + self.h)

    def overlap_center(self, o):
        l, r = max(self.left, o.left), min(self.right, o.right)
        t, b = max(self.top, o.top), min(self.bottom, o.bottom)
        return (l + r) / 2, (t + b) / 2

    def __repr__(self):
        return "Box(%.1f, %.1f, %.1f, %.1f)" % (self.x, self.y, self.w, self.h)


def clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


def approach(v, target, step):
    if v < target:
        return min(v + step, target)
    return max(v - step, target)
