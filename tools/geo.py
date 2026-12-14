"""Geometry helpers: point-in-polygon, simplification, distances. Standard library only."""
import math


def ring_contains(ring, x, y):
    """Ray casting on a flat ring [x0,y0,x1,y1,...] (or list of pairs)."""
    inside = False
    if ring and not isinstance(ring[0], (list, tuple)):
        n = len(ring) // 2
        j = n - 1
        for i in range(n):
            xi, yi = ring[2 * i], ring[2 * i + 1]
            xj, yj = ring[2 * j], ring[2 * j + 1]
            if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                inside = not inside
            j = i
        return inside
    n = len(ring)
    j = n - 1
    for i in range(n):
        xi, yi = ring[i][0], ring[i][1]
        xj, yj = ring[j][0], ring[j][1]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def polygon_contains(polygon, x, y):
    """polygon = [outer, hole1, hole2, ...]. A point in a hole is outside."""
    if not polygon or not ring_contains(polygon[0], x, y):
        return False
    for hole in polygon[1:]:
        if ring_contains(hole, x, y):
            return False
    return True


def multipolygon_contains(polygons, x, y):
    return any(polygon_contains(p, x, y) for p in polygons)


def bbox_of_rings(rings):
    xs0 = ys0 = 1e9
    xs1 = ys1 = -1e9
    for r in rings:
        for i in range(0, len(r), 2):
            x, y = r[i], r[i + 1]
            if x < xs0: xs0 = x
            if x > xs1: xs1 = x
            if y < ys0: ys0 = y
            if y > ys1: ys1 = y
    return [xs0, ys0, xs1, ys1]


def _perp2(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    if dx == 0 and dy == 0:
        return (px - ax) ** 2 + (py - ay) ** 2
    t = ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)
    t = max(0.0, min(1.0, t))
    cx, cy = ax + t * dx, ay + t * dy
    return (px - cx) ** 2 + (py - cy) ** 2


def douglas_peucker(pts, tol):
    """Iterative Douglas-Peucker on a list of (x, y). Keeps first and last."""
    n = len(pts)
    if n <= 2:
        return list(pts)
    keep = [False] * n
    keep[0] = keep[-1] = True
    tol2 = tol * tol
    stack = [(0, n - 1)]
    while stack:
        a, b = stack.pop()
        if b <= a + 1:
            continue
        ax, ay = pts[a]
        bx, by = pts[b]
        best, idx = -1.0, -1
        for i in range(a + 1, b):
            d = _perp2(pts[i][0], pts[i][1], ax, ay, bx, by)
            if d > best:
                best, idx = d, i
        if best > tol2:
            keep[idx] = True
            stack.append((a, idx))
            stack.append((idx, b))
    return [p for p, k in zip(pts, keep) if k]


def simplify_ring(ring, tol):
    """ring = list of (x, y), closed (first == last). Returns a closed ring with >= 4 points or None."""
    if len(ring) > 1 and ring[0] == ring[-1]:
        ring = ring[:-1]
    if len(ring) < 3:
        return None
    # split at the farthest point from the start so DP is stable on closed loops
    sx, sy = ring[0]
    far = max(range(len(ring)), key=lambda i: (ring[i][0] - sx) ** 2 + (ring[i][1] - sy) ** 2)
    if far == 0:
        far = len(ring) // 2
    a = douglas_peucker(ring[: far + 1], tol)
    b = douglas_peucker(ring[far:] + [ring[0]], tol)
    out = a[:-1] + b[:-1]
    if len(out) < 3:
        return None
    out.append(out[0])
    return out


def haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0088
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lon2 - lon1)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(h))


def point_segment_km(lat, lon, lat1, lon1, lat2, lon2):
    """Approximate distance (km) from a point to a segment, local equirectangular projection."""
    k = math.cos(math.radians(lat))
    px, py = (lon) * k * 111.320, lat * 110.574
    ax, ay = lon1 * k * 111.320, lat1 * 110.574
    bx, by = lon2 * k * 111.320, lat2 * 110.574
    return math.sqrt(_perp2(px, py, ax, ay, bx, by))


def ring_distance_km(ring, lat, lon):
    """Minimum distance from a point to a flat ring's edges."""
    best = 1e18
    n = len(ring) // 2
    for i in range(n - 1):
        d = point_segment_km(lat, lon, ring[2 * i + 1], ring[2 * i], ring[2 * i + 3], ring[2 * i + 2])
        if d < best:
            best = d
    return best
