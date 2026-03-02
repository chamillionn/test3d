#!/usr/bin/env python3
"""
Generate a T-Rex dinosaur 3D model in STL format.
Uses basic geometric primitives combined to form the dinosaur shape.
"""
import math
import struct

def normalize(v):
    length = math.sqrt(v[0]**2 + v[1]**2 + v[2]**2)
    if length < 1e-10:
        return (0, 0, 1)
    return (v[0]/length, v[1]/length, v[2]/length)

def cross(a, b):
    return (
        a[1]*b[2] - a[2]*b[1],
        a[2]*b[0] - a[0]*b[2],
        a[0]*b[1] - a[1]*b[0]
    )

def sub(a, b):
    return (a[0]-b[0], a[1]-b[1], a[2]-b[2])

def compute_normal(v1, v2, v3):
    edge1 = sub(v2, v1)
    edge2 = sub(v3, v1)
    n = cross(edge1, edge2)
    return normalize(n)

def ellipsoid_point(cx, cy, cz, rx, ry, rz, theta, phi):
    x = cx + rx * math.sin(phi) * math.cos(theta)
    y = cy + ry * math.sin(phi) * math.sin(theta)
    z = cz + rz * math.cos(phi)
    return (x, y, z)

def generate_ellipsoid(cx, cy, cz, rx, ry, rz, n_lon=16, n_lat=12):
    """Generate triangles for an ellipsoid."""
    triangles = []
    for i in range(n_lon):
        for j in range(n_lat):
            theta1 = 2 * math.pi * i / n_lon
            theta2 = 2 * math.pi * (i + 1) / n_lon
            phi1 = math.pi * j / n_lat
            phi2 = math.pi * (j + 1) / n_lat

            p1 = ellipsoid_point(cx, cy, cz, rx, ry, rz, theta1, phi1)
            p2 = ellipsoid_point(cx, cy, cz, rx, ry, rz, theta2, phi1)
            p3 = ellipsoid_point(cx, cy, cz, rx, ry, rz, theta2, phi2)
            p4 = ellipsoid_point(cx, cy, cz, rx, ry, rz, theta1, phi2)

            triangles.append((p1, p2, p3))
            triangles.append((p1, p3, p4))
    return triangles

def generate_cylinder(x1, y1, z1, x2, y2, z2, r, n_seg=12):
    """Generate triangles for a cylinder between two points."""
    triangles = []
    dx, dy, dz = x2-x1, y2-y1, z2-z1
    length = math.sqrt(dx*dx + dy*dy + dz*dz)
    if length < 1e-10:
        return triangles

    # Find perpendicular vectors
    if abs(dx) < abs(dy):
        perp = (0, -dz, dy)
    else:
        perp = (-dz, 0, dx)
    perp = normalize(perp)

    axis = normalize((dx, dy, dz))
    perp2 = cross(axis, perp)
    perp2 = normalize(perp2)

    for i in range(n_seg):
        a1 = 2 * math.pi * i / n_seg
        a2 = 2 * math.pi * (i + 1) / n_seg

        cos1, sin1 = math.cos(a1), math.sin(a1)
        cos2, sin2 = math.cos(a2), math.sin(a2)

        # Bottom circle points
        bx1 = x1 + r * (cos1 * perp[0] + sin1 * perp2[0])
        by1 = y1 + r * (cos1 * perp[1] + sin1 * perp2[1])
        bz1 = z1 + r * (cos1 * perp[2] + sin1 * perp2[2])

        bx2 = x1 + r * (cos2 * perp[0] + sin2 * perp2[0])
        by2 = y1 + r * (cos2 * perp[1] + sin2 * perp2[1])
        bz2 = z1 + r * (cos2 * perp[2] + sin2 * perp2[2])

        # Top circle points
        tx1 = x2 + r * (cos1 * perp[0] + sin1 * perp2[0])
        ty1 = y2 + r * (cos1 * perp[1] + sin1 * perp2[1])
        tz1 = z2 + r * (cos1 * perp[2] + sin1 * perp2[2])

        tx2 = x2 + r * (cos2 * perp[0] + sin2 * perp2[0])
        ty2 = y2 + r * (cos2 * perp[1] + sin2 * perp2[1])
        tz2 = z2 + r * (cos2 * perp[2] + sin2 * perp2[2])

        # Side faces
        triangles.append(((bx1, by1, bz1), (bx2, by2, bz2), (tx2, ty2, tz2)))
        triangles.append(((bx1, by1, bz1), (tx2, ty2, tz2), (tx1, ty1, tz1)))

        # Cap faces
        triangles.append(((x1, y1, z1), (bx2, by2, bz2), (bx1, by1, bz1)))
        triangles.append(((x2, y2, z2), (tx1, ty1, tz1), (tx2, ty2, tz2)))

    return triangles

def generate_tapered_cylinder(x1, y1, z1, x2, y2, z2, r1, r2, n_seg=12):
    """Generate triangles for a tapered cylinder (cone-like)."""
    triangles = []
    dx, dy, dz = x2-x1, y2-y1, z2-z1
    length = math.sqrt(dx*dx + dy*dy + dz*dz)
    if length < 1e-10:
        return triangles

    if abs(dx) < abs(dy):
        perp = (0, -dz, dy)
    else:
        perp = (-dz, 0, dx)
    perp = normalize(perp)

    axis = normalize((dx, dy, dz))
    perp2 = cross(axis, perp)
    perp2 = normalize(perp2)

    for i in range(n_seg):
        a1 = 2 * math.pi * i / n_seg
        a2 = 2 * math.pi * (i + 1) / n_seg

        cos1, sin1 = math.cos(a1), math.sin(a1)
        cos2, sin2 = math.cos(a2), math.sin(a2)

        bx1 = x1 + r1 * (cos1 * perp[0] + sin1 * perp2[0])
        by1 = y1 + r1 * (cos1 * perp[1] + sin1 * perp2[1])
        bz1 = z1 + r1 * (cos1 * perp[2] + sin1 * perp2[2])

        bx2 = x1 + r1 * (cos2 * perp[0] + sin2 * perp2[0])
        by2 = y1 + r1 * (cos2 * perp[1] + sin2 * perp2[1])
        bz2 = z1 + r1 * (cos2 * perp[2] + sin2 * perp2[2])

        tx1 = x2 + r2 * (cos1 * perp[0] + sin1 * perp2[0])
        ty1 = y2 + r2 * (cos1 * perp[1] + sin1 * perp2[1])
        tz1 = z2 + r2 * (cos1 * perp[2] + sin1 * perp2[2])

        tx2 = x2 + r2 * (cos2 * perp[0] + sin2 * perp2[0])
        ty2 = y2 + r2 * (cos2 * perp[1] + sin2 * perp2[1])
        tz2 = z2 + r2 * (cos2 * perp[2] + sin2 * perp2[2])

        triangles.append(((bx1, by1, bz1), (bx2, by2, bz2), (tx2, ty2, tz2)))
        triangles.append(((bx1, by1, bz1), (tx2, ty2, tz2), (tx1, ty1, tz1)))

        # Caps
        if r1 > 0.01:
            triangles.append(((x1, y1, z1), (bx2, by2, bz2), (bx1, by1, bz1)))
        if r2 > 0.01:
            triangles.append(((x2, y2, z2), (tx1, ty1, tz1), (tx2, ty2, tz2)))

    return triangles

def generate_box(cx, cy, cz, sx, sy, sz):
    """Generate triangles for an axis-aligned box."""
    hx, hy, hz = sx/2, sy/2, sz/2
    # 8 corners
    corners = [
        (cx-hx, cy-hy, cz-hz),  # 0
        (cx+hx, cy-hy, cz-hz),  # 1
        (cx+hx, cy+hy, cz-hz),  # 2
        (cx-hx, cy+hy, cz-hz),  # 3
        (cx-hx, cy-hy, cz+hz),  # 4
        (cx+hx, cy-hy, cz+hz),  # 5
        (cx+hx, cy+hy, cz+hz),  # 6
        (cx-hx, cy+hy, cz+hz),  # 7
    ]
    faces = [
        (0,3,2,1), (4,5,6,7),  # bottom, top
        (0,1,5,4), (2,3,7,6),  # front, back
        (0,4,7,3), (1,2,6,5),  # left, right
    ]
    triangles = []
    for f in faces:
        c = [corners[i] for i in f]
        triangles.append((c[0], c[1], c[2]))
        triangles.append((c[0], c[2], c[3]))
    return triangles

def generate_spike(base_x, base_y, base_z, tip_x, tip_y, tip_z, base_r, n_seg=6):
    """Generate a spike/cone shape."""
    return generate_tapered_cylinder(base_x, base_y, base_z, tip_x, tip_y, tip_z, base_r, 0.0, n_seg)

def generate_trex():
    """Generate a T-Rex dinosaur model."""
    all_triangles = []

    # ===== BODY (main torso) =====
    # Ellipsoid centered at origin, elongated along X
    all_triangles += generate_ellipsoid(0, 0, 5, 4.5, 3.0, 3.5, 20, 14)

    # ===== CHEST/UPPER BODY =====
    all_triangles += generate_ellipsoid(3.5, 0, 6, 3.0, 2.5, 3.0, 16, 12)

    # ===== NECK =====
    # Series of tapered cylinders from upper body to head
    all_triangles += generate_tapered_cylinder(5.5, 0, 7.5, 7, 0, 9, 2.0, 1.6, 14)
    all_triangles += generate_tapered_cylinder(7, 0, 9, 8.5, 0, 10.5, 1.6, 1.3, 14)

    # ===== HEAD =====
    # Main skull
    all_triangles += generate_ellipsoid(10.5, 0, 10.5, 3.5, 2.0, 2.0, 18, 12)

    # Snout - elongated front part
    all_triangles += generate_ellipsoid(13, 0, 10.5, 2.5, 1.5, 1.5, 16, 10)

    # ===== LOWER JAW =====
    all_triangles += generate_ellipsoid(11.5, 0, 9.0, 3.0, 1.3, 0.8, 16, 10)

    # ===== TEETH (upper jaw) =====
    teeth_positions = [
        (12.0, 1.2, 9.8), (13.0, 1.1, 9.8), (14.0, 0.9, 9.8),
        (12.0, -1.2, 9.8), (13.0, -1.1, 9.8), (14.0, -0.9, 9.8),
        (14.8, 0.5, 9.8), (14.8, -0.5, 9.8),
    ]
    for tx, ty, tz in teeth_positions:
        all_triangles += generate_spike(tx, ty, tz, tx, ty, tz - 0.8, 0.15, 6)

    # ===== TEETH (lower jaw) =====
    lower_teeth = [
        (12.0, 1.0, 8.8), (13.0, 0.9, 8.8), (14.0, 0.7, 8.8),
        (12.0, -1.0, 8.8), (13.0, -0.9, 8.8), (14.0, -0.7, 8.8),
    ]
    for tx, ty, tz in lower_teeth:
        all_triangles += generate_spike(tx, ty, tz, tx, ty, tz + 0.7, 0.12, 6)

    # ===== EYES =====
    # Brow ridges
    all_triangles += generate_ellipsoid(10.0, 1.8, 11.8, 0.8, 0.5, 0.5, 10, 8)
    all_triangles += generate_ellipsoid(10.0, -1.8, 11.8, 0.8, 0.5, 0.5, 10, 8)
    # Eyeballs
    all_triangles += generate_ellipsoid(10.2, 2.0, 11.2, 0.5, 0.4, 0.5, 10, 8)
    all_triangles += generate_ellipsoid(10.2, -2.0, 11.2, 0.5, 0.4, 0.5, 10, 8)

    # ===== NOSTRILS =====
    all_triangles += generate_ellipsoid(15.0, 0.6, 11.0, 0.25, 0.2, 0.2, 8, 6)
    all_triangles += generate_ellipsoid(15.0, -0.6, 11.0, 0.25, 0.2, 0.2, 8, 6)

    # ===== TAIL =====
    # Multiple tapered segments for a long curved tail
    tail_segments = [
        ((-4, 0, 4.5), (-7, 0, 4.0), 2.8, 2.2),
        ((-7, 0, 4.0), (-10, 0, 3.5), 2.2, 1.6),
        ((-10, 0, 3.5), (-13, 0, 3.5), 1.6, 1.1),
        ((-13, 0, 3.5), (-16, 0, 4.0), 1.1, 0.7),
        ((-16, 0, 4.0), (-18.5, 0, 4.5), 0.7, 0.4),
        ((-18.5, 0, 4.5), (-20.5, 0, 5.0), 0.4, 0.15),
        ((-20.5, 0, 5.0), (-22, 0, 5.3), 0.15, 0.05),
    ]
    for (x1, y1, z1), (x2, y2, z2), r1, r2 in tail_segments:
        all_triangles += generate_tapered_cylinder(x1, y1, z1, x2, y2, z2, r1, r2, 14)

    # ===== RIGHT LEG (upper) =====
    all_triangles += generate_tapered_cylinder(1.0, 2.5, 3.0, 1.5, 3.5, -0.5, 1.8, 1.2, 14)
    # Right leg (lower/shin)
    all_triangles += generate_tapered_cylinder(1.5, 3.5, -0.5, 1.0, 3.2, -4.5, 1.2, 0.8, 12)
    # Right foot
    all_triangles += generate_ellipsoid(1.0, 3.2, -5.0, 1.8, 1.2, 0.6, 12, 8)
    # Right toes
    all_triangles += generate_tapered_cylinder(1.0, 3.2, -5.2, 3.0, 3.8, -5.5, 0.4, 0.15, 8)
    all_triangles += generate_tapered_cylinder(1.0, 3.2, -5.2, 3.0, 3.0, -5.5, 0.4, 0.15, 8)
    all_triangles += generate_tapered_cylinder(1.0, 3.2, -5.2, 3.0, 2.2, -5.5, 0.4, 0.15, 8)
    # Toe claws
    all_triangles += generate_spike(3.0, 3.8, -5.5, 3.6, 4.0, -5.2, 0.15, 6)
    all_triangles += generate_spike(3.0, 3.0, -5.5, 3.6, 3.0, -5.2, 0.15, 6)
    all_triangles += generate_spike(3.0, 2.2, -5.5, 3.6, 2.0, -5.2, 0.15, 6)

    # ===== LEFT LEG (upper) =====
    all_triangles += generate_tapered_cylinder(1.0, -2.5, 3.0, 1.5, -3.5, -0.5, 1.8, 1.2, 14)
    # Left leg (lower/shin)
    all_triangles += generate_tapered_cylinder(1.5, -3.5, -0.5, 1.0, -3.2, -4.5, 1.2, 0.8, 12)
    # Left foot
    all_triangles += generate_ellipsoid(1.0, -3.2, -5.0, 1.8, 1.2, 0.6, 12, 8)
    # Left toes
    all_triangles += generate_tapered_cylinder(1.0, -3.2, -5.2, 3.0, -3.8, -5.5, 0.4, 0.15, 8)
    all_triangles += generate_tapered_cylinder(1.0, -3.2, -5.2, 3.0, -3.0, -5.5, 0.4, 0.15, 8)
    all_triangles += generate_tapered_cylinder(1.0, -3.2, -5.2, 3.0, -2.2, -5.5, 0.4, 0.15, 8)
    # Toe claws
    all_triangles += generate_spike(3.0, -3.8, -5.5, 3.6, -4.0, -5.2, 0.15, 6)
    all_triangles += generate_spike(3.0, -3.0, -5.5, 3.6, -3.0, -5.2, 0.15, 6)
    all_triangles += generate_spike(3.0, -2.2, -5.5, 3.6, -2.0, -5.2, 0.15, 6)

    # ===== RIGHT ARM (tiny T-Rex arms!) =====
    all_triangles += generate_tapered_cylinder(5.0, 2.0, 7.0, 6.5, 3.0, 5.5, 0.7, 0.5, 10)
    # Right forearm
    all_triangles += generate_tapered_cylinder(6.5, 3.0, 5.5, 7.5, 3.5, 4.5, 0.5, 0.35, 10)
    # Right hand claws
    all_triangles += generate_spike(7.5, 3.5, 4.5, 8.2, 3.7, 3.8, 0.15, 6)
    all_triangles += generate_spike(7.5, 3.5, 4.5, 8.0, 3.2, 3.8, 0.15, 6)

    # ===== LEFT ARM =====
    all_triangles += generate_tapered_cylinder(5.0, -2.0, 7.0, 6.5, -3.0, 5.5, 0.7, 0.5, 10)
    # Left forearm
    all_triangles += generate_tapered_cylinder(6.5, -3.0, 5.5, 7.5, -3.5, 4.5, 0.5, 0.35, 10)
    # Left hand claws
    all_triangles += generate_spike(7.5, -3.5, 4.5, 8.2, -3.7, 3.8, 0.15, 6)
    all_triangles += generate_spike(7.5, -3.5, 4.5, 8.0, -3.2, 3.8, 0.15, 6)

    # ===== BACK RIDGES/SPINES =====
    ridge_positions = [
        (-2, 0, 8.2, 0.5), (0, 0, 8.5, 0.6), (2, 0, 8.5, 0.55),
        (4, 0, 8.8, 0.5), (6, 0, 9.5, 0.4), (8, 0, 10.8, 0.3),
        (-4, 0, 7.0, 0.4), (-6, 0, 6.0, 0.35), (-8, 0, 5.5, 0.3),
        (-10, 0, 5.0, 0.25), (-12, 0, 4.8, 0.2),
    ]
    for rx, ry, rz, rh in ridge_positions:
        all_triangles += generate_spike(rx, ry, rz, rx, ry, rz + rh * 2, rh * 0.6, 6)

    # ===== MUSCULAR DETAILS =====
    # Hip muscles
    all_triangles += generate_ellipsoid(0, 2.8, 3.5, 1.5, 1.5, 2.0, 10, 8)
    all_triangles += generate_ellipsoid(0, -2.8, 3.5, 1.5, 1.5, 2.0, 10, 8)

    # Thigh muscles
    all_triangles += generate_ellipsoid(1.3, 3.0, 1.2, 1.0, 1.3, 2.0, 10, 8)
    all_triangles += generate_ellipsoid(1.3, -3.0, 1.2, 1.0, 1.3, 2.0, 10, 8)

    # Crest/ridge on head
    all_triangles += generate_ellipsoid(9.5, 0, 12.2, 1.5, 0.8, 0.6, 10, 8)

    return all_triangles

def write_binary_stl(filename, triangles):
    """Write triangles to a binary STL file."""
    with open(filename, 'wb') as f:
        # Header (80 bytes)
        header = b'T-Rex Dinosaur 3D Model - Generated by Python' + b'\0' * 34
        f.write(header[:80])

        # Number of triangles
        f.write(struct.pack('<I', len(triangles)))

        for tri in triangles:
            v1, v2, v3 = tri
            normal = compute_normal(v1, v2, v3)

            # Normal vector
            f.write(struct.pack('<3f', *normal))
            # Vertices
            f.write(struct.pack('<3f', *v1))
            f.write(struct.pack('<3f', *v2))
            f.write(struct.pack('<3f', *v3))
            # Attribute byte count
            f.write(struct.pack('<H', 0))

    print(f"Written {len(triangles)} triangles to {filename}")
    print(f"File size: {80 + 4 + len(triangles) * 50} bytes")

def main():
    print("Generating T-Rex dinosaur 3D model...")
    triangles = generate_trex()
    print(f"Total triangles: {len(triangles)}")

    output_file = "dinosaur_trex.stl"
    write_binary_stl(output_file, triangles)
    print(f"Done! Model saved as '{output_file}'")
    print("\nModel dimensions (approximate):")
    print("  Length (tail to snout): ~37 units")
    print("  Height (feet to top): ~17 units")
    print("  Width: ~8 units")
    print("\nYou can view this file in any 3D viewer that supports STL format,")
    print("such as MeshLab, Blender, Windows 3D Viewer, or online viewers.")

if __name__ == "__main__":
    main()
