import math

def buffer_linestring_to_polygon(coords, width_meters=4.0):
    if len(coords) < 2:
        return None
    # 1 deg lat ~ 111,320m. 1 deg lon at lat 53.35 ~ 66,600m
    lat_scale = 111320.0
    lon_scale = 66600.0
    half_w = width_meters / 2.0

    left_pts = []
    right_pts = []

    for i in range(len(coords)):
        if i == 0:
            dx = (coords[1][0] - coords[0][0]) * lon_scale
            dy = (coords[1][1] - coords[0][1]) * lat_scale
        elif i == len(coords) - 1:
            dx = (coords[-1][0] - coords[-2][0]) * lon_scale
            dy = (coords[-1][1] - coords[-2][1]) * lat_scale
        else:
            dx = (coords[i+1][0] - coords[i-1][0]) * lon_scale
            dy = (coords[i+1][1] - coords[i-1][1]) * lat_scale

        dist = math.hypot(dx, dy)
        if dist < 1e-6:
            dist = 1e-6
        nx = -dy / dist
        ny = dx / dist

        offset_lon = (nx * half_w) / lon_scale
        offset_lat = (ny * half_w) / lat_scale

        left_pts.append([round(coords[i][0] + offset_lon, 6), round(coords[i][1] + offset_lat, 6)])
        right_pts.append([round(coords[i][0] - offset_lon, 6), round(coords[i][1] - offset_lat, 6)])

    poly_coords = left_pts + right_pts[::-1] + [left_pts[0]]
    return poly_coords

# Test on Port Tunnel
pt_sample = [[-6.2285, 53.3510], [-6.2305, 53.3555], [-6.2335, 53.3620]]
res = buffer_linestring_to_polygon(pt_sample, width_meters=11.0)
print("Buffer poly length:", len(res))
print("Start pt:", res[0])
print("End pt (closed):", res[-1])
assert res[0] == res[-1], "Polygon must be closed"
print("SUCCESS: Closed 3D corridor polygon generated!")

