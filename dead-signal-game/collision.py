"""Reusable collision helpers.

Movement is resolved one axis at a time (move X, push out; move Y, push out)
so the player slides along walls instead of sticking on corners.
"""
import math
import pygame


def feet_rect(x, y, w, h):
    """Collision box centred on x, with its bottom edge at y (the feet)."""
    return pygame.Rect(int(math.floor(x - w / 2)), int(math.floor(y - h)), w, h)


def _new_hits(rect, blockers, already):
    return [h for h in blockers(rect) if tuple(h) not in already]


def move(x, y, dx, dy, size, blockers):
    """Move a feet-anchored box from (x, y) by (dx, dy), axis by axis.

    size is (w, h); blockers(rect) returns solid rects overlapping rect.
    Returns the new (x, y) and whether X / Y movement was blocked.
    """
    w, h = size
    already = {tuple(r) for r in blockers(feet_rect(x, y, w, h))}
    blocked_x = blocked_y = False
    if dx:
        nx = x + dx
        hits = _new_hits(feet_rect(nx, y, w, h), blockers, already)
        if hits:
            blocked_x = True
            if dx > 0:
                nx = min(r.left for r in hits) - w / 2 - 0.001
            else:
                nx = max(r.right for r in hits) + w / 2 + 0.001
            # never move backwards because of the snap, and make sure we are clear
            if (dx > 0 and nx < x) or (dx < 0 and nx > x):
                nx = x
            for _ in range(3):
                if not _new_hits(feet_rect(nx, y, w, h), blockers, already):
                    break
                nx -= math.copysign(1, dx)
            else:
                nx = x
        x = nx
    if dy:
        ny = y + dy
        hits = _new_hits(feet_rect(x, ny, w, h), blockers, already)
        if hits:
            blocked_y = True
            if dy > 0:
                ny = min(r.top for r in hits) - 0.001
            else:
                ny = max(r.bottom for r in hits) + h + 0.001
            if (dy > 0 and ny < y) or (dy < 0 and ny > y):
                ny = y
            for _ in range(3):
                if not _new_hits(feet_rect(x, ny, w, h), blockers, already):
                    break
                ny -= math.copysign(1, dy)
            else:
                ny = y
        y = ny
    return x, y, blocked_x, blocked_y


def distance(ax, ay, bx, by):
    return math.hypot(ax - bx, ay - by)


def normalize(x, y):
    length = math.hypot(x, y)
    if length == 0:
        return 0.0, 0.0
    return x / length, y / length


def circle_rect(cx, cy, r, rect):
    nx = max(rect.left, min(cx, rect.right))
    ny = max(rect.top, min(cy, rect.bottom))
    return (cx - nx) ** 2 + (cy - ny) ** 2 <= r * r
