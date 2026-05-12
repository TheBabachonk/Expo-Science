from PIL import Image, ImageDraw
from PIL import ImageColor
from perlin_noise import PerlinNoise
import random
import math
import os
import color

z_offset = random.random()

def get_stress(x, y):
    stress = abs(noise([x/500, y/500, z_offset]))*1.5
    return stress

def random_colour(listofcolours):
    return random.choice(listofcolours)

canvas_width = 600
canvas_height = 600
canvas_colour = "white"
colors = color.colors
canvas = Image.new("RGBA", size=(canvas_width, canvas_height), color=canvas_colour)
draw = ImageDraw.Draw(canvas)
noise = PerlinNoise(octaves=random.randint(1, 10), seed=random.randint(0, 1000))

def clear_canvas():
    global canvas, draw, noise, z_offset
    canvas = Image.new("RGBA", size=(canvas_width, canvas_height), color=canvas_colour)
    draw = ImageDraw.Draw(canvas)
    z_offset = random.random()
    noise = PerlinNoise(octaves=random.randint(1, 10), seed=random.randint(0, 1000))

def rotate_polygon(points, angle, cx, cy):
    if cx is None or cy is None:
        cx = sum(x for x, y in points) / len(points)
        cy = sum(y for x, y in points) / len(points)
    rotated_points = []
    for x, y in points:
        x -= cx
        y -= cy
        new_x = x * math.cos(math.radians(angle)) - y * math.sin(math.radians(angle))
        new_y = x * math.sin(math.radians(angle)) + y * math.cos(math.radians(angle))
        rotated_points.append((new_x + cx, new_y + cy))
    return rotated_points

def rotate_line(point, angle, cx, cy):
    if cx is None or cy is None:
        cx, cy = point
    px, py = point
    x = px - cx
    y = py- cy
    new_x = x * math.cos(math.radians(angle)) - y * math.sin(math.radians(angle))
    new_y = x * math.sin(math.radians(angle)) + y * math.cos(math.radians(angle))
    return (new_x + cx, new_y + cy)

def draw_thing_from_coords(x, y, points, colour, scalex, scaley, linet, linecolour, mirror=False, angle=0, cx=None, cy=None):
    coords = []
    stress = get_stress(x, y)
    
    for px, py in points:
        if mirror:
            px = -px
        fx = x + (px * scalex)
        fy = y + (py * scaley)
        coords.append((fx, fy))  

    if angle != 0:
        rot_cx = cx if cx is not None else x
        rot_cy = cy if cy is not None else y
        coords = rotate_polygon(coords, angle, rot_cx, rot_cy)

    fill_colour(coords, colour, stress) 

    prev_x, prev_y = None, None
    for curr_x, curr_y in coords:
        if prev_x is not None and prev_y is not None:
            stresss = get_stress(curr_x, curr_y)
            if stresss > 0.6:
                break
            if 0.3 < stresss < 0.5:
                natural_line(prev_x, prev_y, curr_x, curr_y, linecolour, random.randint(*linet), 0)
            else:
                draw.line([(prev_x, prev_y), (curr_x, curr_y)], fill=linecolour, width=random.randint(*linet))
        prev_x = curr_x
        prev_y = curr_y

def random_image_picker(folder, x, y, sizex, sizey):
    stress = get_stress(x, y)
    files = os.listdir(folder)
    random_file = random.choice(files)
    Img = Image.open(os.path.join(folder, random_file))
    img = Img.resize((max(0, int(sizex)), max(0, int(sizey))), Image.Resampling.LANCZOS)
    canvas.paste(img, (int(x - sizex // 2), int(y - sizey // 2)), img)



def fill_colour(points, colour, stress=0):
    fillcoords = []
    p = []
    segments = 5
    for i in range(len(points)-1):
        points1 = points[i]
        points2 = points[i+1]
        distance = points2[0] - points1[0]
        pente = (points1[1] - points2[1]) / (points1[0] - points2[0]) if (points1[0] - points2[0]) != 0 else 0
        b = points1[1] - pente * points1[0]
        for x in range(segments):
            t = distance * (x/segments)
            y = pente * (points1[0] + t) + b
            p.append((points1[0] + t, y))
            pass


    if 0.6 < stress:
        return
    
    if 0.4 < stress < 0.6:
        if len(p) > 10:
            weight = [1, 2]
        else:
            weight = [0.5, 0.5]
        for i in range(len(p)-1):
            colourornot = random.choices([True, False], weights=weight, k=1)[0]
            if colourornot:
                fillcoords.append(p[i])
            else:
                continue

        if len(fillcoords) > 2:
            draw.polygon(fillcoords, fill=colour, outline=None)

    if stress < 0.4: 
        draw.polygon(points, fill=colour, outline=None)


def natural_line(ix1, iy1, ix2, iy2, colour=None, linerange=5, angle=0):
    stress = get_stress((ix1+ix2)/2, (iy1+iy2)/2)
    points = []
    cx = (ix1 + ix2) / 2
    cy = (iy1 + iy2) / 2
    dy = iy2-iy1
    dx = ix2-ix1
    segments = int(math.sqrt(((dx)**2)+((dy)**2)))
    dangle = math.atan2(dy, dx)
    a = math.radians(angle)
    if stress < 0.3:
        distortionx = random.uniform(0, 10)
        distortiony = random.uniform(0, 10)
    elif 0.3 <= stress < 0.5:
        distortionx = random.uniform(20, 50)
        distortiony = random.uniform(20, 50)
    if 0.5 <= stress < 0.6:
        distortionx = random.uniform(50, 100)
        distortiony = random.uniform(50, 100)

    for p in range(segments):
        t = p/segments if segments > 0 else 1
        n_val = noise([p/200])
        lx = dx * t
        ly = dy * t
        cur_x = ix1 + lx
        cur_y = iy1 + ly
        if stress > 0.6:
            s = get_stress(ix1 + lx, iy1 + ly)
            if s < 0.3:
                distortionx = random.uniform(0, 10)
                distortiony = random.uniform(0, 10)
            elif 0.3 <= s < 0.5:
                distortionx = random.uniform(20, 50)
                distortiony = random.uniform(20, 50)
            if 0.5 <= s < 0.6:
                distortionx = random.uniform(50, 100)
                distortiony = random.uniform(50, 100)
            else:
                distortionx = random.uniform(100, 200)
                distortiony = random.uniform(100, 200)
        offset_angle = dangle + a + (math.pi / 2)
        ox = math.cos(offset_angle) * n_val * distortionx
        oy = math.sin(offset_angle) * n_val * distortiony
        cur_x -= cx
        cur_y -= cy
        rx = cur_x * math.cos(a) - cur_y * math.sin(a)
        ry = cur_x * math.sin(a) + cur_y * math.cos(a)
        fx = cx + rx + ox
        fy = cy + ry + oy
        points.append((fx, fy))

    if len(points) >= 2:
        draw.line(points, fill=colour, width=linerange)
#redo coordinates so its more sclalbele sum coords needs to be 1
def draw_hand(x, y, scalex, scaley, handcolour, linet, linecolour=None, angle=0, cx=None ,cy=None):
    if cx is None or cy is None:
        cx, cy = x, y
    hand_points = [
        (0, 50), (-50, 50), (-70, 10), (-100, -10), (-60, -20), 
        (-50, -80), (-30, -80), (-20, -30), (-15, -90), (5, -90), 
        (10, -30), (15, -85), (35, -85), (40, -20), (50, -60), 
        (65, -60), (70, 20), (50, 50), (0, 50)
    ]
    points = rotate_polygon(hand_points, angle, cx, cy)

    draw_thing_from_coords(x, y, points, handcolour, scalex, scaley, linet, linecolour)

def draw_curved_line(ix, iy, fx, fy, cx, cy, curvecolour, linet, linecolour=None, angle=0, centerx=None, centery=None):
    if centerx is None or centery is None:
        centerx = (ix + fx) / 2
        centery = (iy + fy) / 2
    points = []

    dx = fx-ix
    dy = fy-iy

    d = math.sqrt((dx**2)+(dy**2))

    segments = int(d)

    for p in range(segments):
        t = p/segments

        inv_t = 1 - t

        bx = (inv_t**2 * ix) + (2 * inv_t * t * cx) + (t**2 * fx)
        by = (inv_t**2 * iy) + (2 * inv_t * t * cy) + (t**2 * fy)

        tx = 2 * (inv_t) * (cx - ix) + 2 * t * (fx - cx)
        ty = 2 * (inv_t) * (cy - iy) + 2 * t * (fy - cy)
        tangle = math.atan2(ty, tx)

        n_val = noise([p/200])

        final_x = bx + math.cos(tangle + math.pi/2) * n_val
        final_y = by + math.sin(tangle + math.pi/2) * n_val
        
        points.append((final_x, final_y))
    final_points = rotate_polygon(points, angle, centerx, centery)
    fill_colour(final_points, curvecolour, get_stress((ix+fx)/2, (iy+fy)/2))
    for i in range(len(final_points)-1):
        natural_line(final_points[i][0], final_points[i][1], final_points[i+1][0], final_points[i+1][1], linecolour, random.randint(*linet), 0)

def draw_circular_shape(x, y, rx, ry, colour=None, linet=(5,5), linecolour="black", angle=0, cx=None, cy=None):
    if cx is None or cy is None:
        cx, cy = x, y
    segemnts = 20
    points = []
    for i in range(segemnts):
        t = i/segemnts
        tangle = t * 2 * math.pi
        ex = x + rx * math.cos(tangle)
        ey = y + ry * math.sin(tangle)
        points.append((ex, ey))
        pass
    final_points = rotate_polygon(points, angle, cx, cy)
    fill_colour(final_points, colour, get_stress(x,y))
    for i in range(len(final_points)-1):
        natural_line(final_points[i][0], final_points[i][1], final_points[i+1][0], final_points[i+1][1], linecolour, random.randint(*linet), 0)

def draw_eye(x, y, height, width, irirs_h, iris_w, eyec, irisc, linet, linecolour=None, angle=0, cx=None, cy=None):
    if cx is None or cy is None:
        cx, cy = x, y
    stress = get_stress(x, y)
    if stress < 0.5:
        half_w = width / 2
        half_h = height / 2
    else:
        half_w = (width / 2) * random.uniform(0.5, 1.5)
        half_h = (height / 2) * random.uniform(0.5, 1.5)
    eix = x - half_w
    efx = x + half_w
    ecy1 = y - half_h
    ecy2 = y + half_h
    draw_curved_line(eix, y, efx, y, x, ecy1, eyec, linet, linecolour, angle, cx, cy)
    draw_curved_line(eix, y, efx, y, x, ecy2, eyec, linet, linecolour, angle, cx, cy)
    draw_circular_shape(x,y, irirs_h, iris_w, irisc, linet, linecolour, angle, cx, cy)

def draw_square(x,y,width, height, squarecolour, linet, linecolour=None, angle=0, cx=None, cy=None):
    if cx is None and cy is None:
        cx, cy = x, y
    stress = get_stress(x, y)
    if stress < 0.5:
        half_w = width / 2
        half_h = height / 2
    else:
        half_w = (width / 2) * random.uniform(0.5, 1.5)
        half_h = (height / 2) * random.uniform(0.5, 1.5)
    x1 = x - half_w
    x2 = x + half_w
    y1 = y - half_h
    y2 = y + half_h
    points = [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]
    final_points = rotate_polygon(points, angle, cx, cy)

    fill_colour(final_points, squarecolour, stress)
    natural_line(final_points[0][0], final_points[0][1], final_points[1][0], final_points[1][1], linecolour, random.randint(*linet), 0)
    natural_line(final_points[1][0], final_points[1][1], final_points[2][0], final_points[2][1], linecolour, random.randint(*linet), 0)
    natural_line(final_points[2][0], final_points[2][1], final_points[3][0], final_points[3][1], linecolour, random.randint(*linet), 0)
    natural_line(final_points[3][0], final_points[3][1], final_points[0][0], final_points[0][1], linecolour, random.randint(*linet), 0)

def draw_cross(x, y, width, height, linet, linecolour=None, angle=0):
    half_w = width / 2
    half_h = height / 2

    x1, y1 = x - half_w, y - half_h
    x2, y2 = x + half_w, y + half_h
    
    x3, y3 = x + half_w, y - half_h
    x4, y4 = x - half_w, y + half_h

    natural_line(x1, y1, x2, y2, linecolour, random.randint(*linet), angle)
    natural_line(x3, y3, x4, y4, linecolour, random.randint(*linet), angle)

def draw_squaremouth(x, y, lw, lh, lt, lipc, teethc, linet, linecolour=None, angle=0, cx=None, cy=None):
    innerlipw = lw-lt
    innerliph = lh-lt
    teethlinex1 = x-(innerlipw/2)
    teethlinex2 = x+(innerlipw/2)
    teethliney1 = y-(innerliph/2)
    teethliney2 = y+(innerliph/2)
    teethlinex = teethlinex2-teethlinex1
    numberofteeth = random.randint(4, 8)
    draw_square(x, y, lw, lh, lipc, linet, linecolour, angle, cx, cy)
    draw_square(x, y, innerlipw, innerliph, teethc, linet, linecolour, angle, cx, cy)
    teeth_line_coords1 = rotate_line((teethlinex1, y), angle, cx, cy)
    teeth_line_coords2 = rotate_line((teethlinex2, y), angle, cx, cy)
    natural_line(teeth_line_coords1[0], teeth_line_coords1[1], teeth_line_coords2[0], teeth_line_coords2[1], linecolour, random.randint(*linet), 0)

    for n in range(numberofteeth):
        tx = (n*(teethlinex/numberofteeth))+teethlinex1
        v_top = rotate_line((tx, teethliney1), angle, cx, cy)
        v_bottom = rotate_line((tx, teethliney2), angle, cx, cy)
        natural_line(v_top[0],v_top[1], v_bottom[0], v_bottom[1], linecolour, random.randint(*linet), 0)

def draw_nose(x, y, scalex, scaley, nose_colour, linet, mirror=False, linecolour=None, angle=0, cx=None, cy=None):
    nose_points = [(0.25, -0.5), (0.375, -0.25), (0.5, 0), (0.5, 0.25), (0.25, 0.5), (-0.25, 0.5), (-0.5, 0.25), (-0.5, 0), (-0.375, -0.25), (-0.25, -0.5)]
    
    draw_thing_from_coords(x, y, nose_points, nose_colour, scalex, scaley, linet, linecolour, mirror, angle, cx, cy)

def draw_circular_mouth(x,y,radiusx, radiusy, nt, lipt, lipc, teethc, linet, linecolour=None, angle=0, cx=None, cy=None):
    if cx is None or cy is None:
        cx, cy = x, y
    teeth_radiusx = radiusx - lipt
    teeth_radiusy = radiusy - lipt
    tlinex1 = x + teeth_radiusx
    tlinex2 = x - teeth_radiusx
    draw_circular_shape(x, y, radiusx, radiusy, lipc, linet, linecolour, angle, cx, cy)
    draw_circular_shape(x, y, radiusx-lipt, radiusy-lipt, teethc, linet, linecolour, angle, cx, cy)
    teeth_line_coords1 = rotate_line((tlinex1, y), angle, cx, cy)
    teeth_line_coords2 = rotate_line((tlinex2, y), angle, cx, cy)
    natural_line(teeth_line_coords1[0], teeth_line_coords1[1], teeth_line_coords2[0], teeth_line_coords2[1], linecolour, random.randint(*linet), 0)
    p = []

    for i in range(nt):
        t = i/nt
        angle1 = t * math.pi
        rel_x = teeth_radiusx * math.cos(angle1)
        y1 = y + math.sqrt((teeth_radiusy**2)*max(0, (1-((rel_x**2)/(teeth_radiusx**2)))))
        y2 = y - math.sqrt((teeth_radiusy**2)*max(0, (1-((rel_x**2)/(teeth_radiusx**2)))))
        x1 = x + rel_x
        final_x1, final_y1 = rotate_line((x1, y1), angle, cx, cy)
        final_x2, final_y2 = rotate_line((x1, y2), angle, cx, cy)
        p.append((final_x1, final_y1, final_x2, final_y2))
        natural_line(final_x1, final_y1, final_x2, final_y2, linecolour, random.randint(*linet), 0)
        pass
    print(p)
    pass

def draw_square_ear(x, y, scalex, scaley, earcolour, linet, mirror=False, linecolour=None, angle=0, cx=None, cy=None):
    if cx is None or cy is None:
        cx, cy = x, y
    if mirror:
        a = -1
    else:
        a = 1
    x1 = x - a*(scalex/2)
    x2 = x + a*(scalex/2)
    x3 = x + a*(scalex*0.33)
    y1 = y - (scaley/2)
    y2 = y + (scaley/2)
    y3 = y2 - (scaley*0.33)
    y4 = y1 + (scaley*0.33)
    points = [(x1, y1), (x2, y1), (x2, y2), (x1, y2), (x1, y3), (x3, y3), (x3, y4), (x1, y4)]
    points = rotate_polygon(points, angle, cx, cy)
    c_points = [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]
    c_points = rotate_polygon(c_points, angle, cx, cy)


    fill_colour(c_points, earcolour)

    natural_line(points[0][0], points[0][1], points[1][0], points[1][1], linecolour, random.randint(*linet), 0)
    natural_line(points[1][0], points[1][1], points[2][0], points[2][1], linecolour, random.randint(*linet), 0)
    natural_line(points[2][0], points[2][1], points[3][0], points[3][1], linecolour, random.randint(*linet), 0)
    natural_line(points[3][0], points[3][1], points[4][0], points[4][1], linecolour, random.randint(*linet), 0)
    natural_line(points[4][0], points[4][1], points[5][0], points[5][1], linecolour, random.randint(*linet), 0)
    natural_line(points[5][0], points[5][1], points[6][0], points[6][1], linecolour, random.randint(*linet), 0)
    natural_line(points[6][0], points[6][1], points[7][0], points[7][1], linecolour, random.randint(*linet), 0)

def draw_square_eye(x, y, height, width, iris_h, iris_w, irisc, eyec, linet, linecolour=None, angle=0, cx=None, cy=None):
    draw_square(x, y, width, height, eyec, linet, linecolour, angle, cx, cy)
    draw_square(x, y, iris_w, iris_h, irisc, linet, linecolour, angle, cx, cy)

def draw_circle_eye(x, y, sizex, sizey, iris_h, iris_w, irisc, eyec, linet, linecolour=None, angle=0, cx=None, cy=None):
    draw_circular_shape(x, y, sizex/2, sizey/2, eyec, linet, linecolour, angle, cx, cy)
    draw_circular_shape(x, y, iris_w, iris_h, irisc, linet, linecolour, angle, cx, cy)

def draw_parabolic_hair(x,y,sizex,sizey,hairdensity,hairlength, linet, linecolour=None, angle=0, cx=None, cy=None):
    a1 = x+(sizex/2)
    a2 = x-(sizex/2)
    tipx = x
    tipy = y-(sizey/2)
    length = a1-a2
    increments = ((length)/hairdensity)
    a = (tipy-y)/((a1-tipx)*(a2-tipx))
    for i in range(hairdensity+1):
        hx = a2+(i*increments)
        hy = y + a*((hx-a1)*(hx-a2))
        h_top = rotate_line((hx, hy), angle, cx, cy)
        h_bottom = rotate_line((hx, hy-hairlength), angle, cx, cy)
        natural_line(h_top[0], h_top[1], h_bottom[0], h_bottom[1], linecolour, random.randint(*linet), 0)
        pass
    pass

def draw_circular_hair(x,y,rx, ry,hairdensity,hairlength,linet, linecolour=None, angle=0, cx=None, cy=None):
    if cx is None or cy is None:
        cx, cy = x, y
    for i in range(hairdensity):
        t = i/hairdensity
        tangle = math.pi + (t * math.pi)

        hx = x + rx * math.cos(tangle)
        hy = y + ry * math.sin(tangle)

        end_x = hx + math.cos(tangle) * hairlength
        end_y = hy + math.sin(tangle) * hairlength 
        h_top = rotate_line((hx, hy), angle, cx, cy)
        h_bottom = rotate_line((end_x, end_y), angle, cx, cy)
        natural_line(h_top[0], h_top[1], h_bottom[0], h_bottom[1], linecolour, random.randint(*linet), 0)
        pass
    pass

def draw_square_hair(x, y, sizex, sizey, hairlength, hairdensity, linet, linecolour=None, angle=0, cx=None, cy=None):
    segments = sizex/hairdensity
    for i in range(hairdensity):
        hx = x - (sizex/2) + (i*segments)
        hy = y - (sizey/2)
        h_top = rotate_line((hx, hy), angle, cx, cy)
        h_bottom = rotate_line((hx, hy-hairlength), angle, cx, cy)
        natural_line(h_top[0], h_top[1], h_bottom[0], h_bottom[1], linecolour, random.randint(*linet), 0)
    pass

def offset(size, range):
    direction = random.choice([-1, 1])
    return random.uniform(*range) * size * direction

def smile(x, y, sizex, sizey, lipt, nt, lipc, teethc, linet, linecolour="black", angle=0, cx=None, cy=None):
    if cx is None or cy is None:
        cx, cy = x, y
    rx, ry = sizex / 2, sizey / 2
    
    mx = rx - lipt
    my = ry - lipt

    def get_bezier_y(t, start_y, control_y, end_y):
        return ((1 - t)**2 * start_y) + (2 * (1 - t) * t * control_y) + (t**2 * end_y)
    
    l_corner = rotate_line((x - rx, y), angle, cx, cy)
    r_corner = rotate_line((x + rx, y), angle, cx, cy)
    
    top_lip_ctrl = rotate_line((x, y - (ry * 0.5)), angle, cx, cy)
    bot_lip_ctrl = rotate_line((x, y + (ry * 2.0)), angle, cx, cy)

    draw_curved_line(l_corner[0], l_corner[1], r_corner[0], r_corner[1], top_lip_ctrl[0], top_lip_ctrl[1], lipc, linet, linecolour, 0, cx, cy)

    draw_curved_line(l_corner[0], l_corner[1], r_corner[0], r_corner[1], bot_lip_ctrl[0], bot_lip_ctrl[1], lipc, linet, linecolour, 0, cx, cy)

    l_inner = rotate_line((x - mx, y), angle, cx, cy)
    r_inner = rotate_line((x + mx, y), angle, cx, cy)
    
    top_teeth_ctrl = rotate_line((x, y - (my * 0.2)), angle, cx, cy)
    bot_teeth_ctrl = rotate_line((x, y + (my * 1.5)), angle, cx, cy)

    draw_curved_line(l_inner[0], l_inner[1], r_inner[0], r_inner[1], top_teeth_ctrl[0], top_teeth_ctrl[1], teethc, linet, linecolour, 0, cx, cy)
    draw_curved_line(l_inner[0], l_inner[1], r_inner[0], r_inner[1], bot_teeth_ctrl[0], bot_teeth_ctrl[1], teethc, linet, linecolour, 0, cx, cy)

    for i in range(nt + 1):
        t = i / nt

        if t == 0 or t == 1:
            continue
        stress = get_stress(x + (mx * (2*t - 1)), y)
        
        tx = (x - mx) + (t * (2 * mx))
        
        ty_top = get_bezier_y(t, y, y - (my * 0.2), y)
        ty_bottom = get_bezier_y(t, y, y + (my * 1.5), y)

        s_top = rotate_line((tx, ty_top), angle, cx, cy)
        s_bottom = rotate_line((tx, ty_bottom), angle, cx, cy)

        natural_line(s_top[0], s_top[1], s_bottom[0], s_bottom[1], linecolour, random.randint(*linet), 0)


def draw_face(x,y, sx, sy, angle):
    stress = get_stress(x,y)
    print(stress)

    faces = []
    mouths = []
    eyes = []
    ears = []
    hairs = []
    noses = []

    eyex = x + (sx*0.25)
    eyey = y - (sy*0.25)
    earx = x+sx*0.6

    linecolour = None
    linet = None

    skintones = color.skintones
    iristones = color.iristones
    hairtones = color.hairtones
    liptones = color.liptones
    teethtones = color.teethtones
    scleratones = color.scleratones
    fucked_skin = color.fucked_skin
    fucked_hairtones = color.fucked_hairtones
    fucked_teethtones = color.fucked_teethtones
    fucked_iristones = color.fucked_iristones
    fucked_liptones = color.fucked_liptones
    fucked_scleratones = color.fucked_scleratones
    all_colours = color.colors

    linet = (5,5)
    linecolour = "black"
    skintone_options = [random_colour(skintones)]
    liptone_options = [random_colour(liptones)]
    teethtones_options = [random_colour(teethtones)]
    iristone_options = [random_colour(iristones)]
    scleratone_options = [random_colour(scleratones)]
    hairtone_options = [random_colour(hairtones)]
    head_size_x = sx*random.uniform(0.6, 1.5)
    head_size_y = sy*random.uniform(0.6, 1.5)
    ear_size_x = sx*random.uniform(0.1, 0.33)
    ear_size_y = sy*random.uniform(0.3, 0.5)
    offset_range = (0.0, 0.0)
    head_x = x
    head_y = y

    faces = [lambda x, y, sizex, sizey, angle: draw_square(x+offset(sizex, offset_range), y+offset(sizey, offset_range), sizex, sizey, random.choice(skintone_options), linet, linecolour, angle, head_x, head_y),
                lambda x, y, sizex, sizey, angle: draw_circular_shape(x+offset(sizex, offset_range), y+offset(sizey, offset_range), sizex/2, sizey/2, random.choice(skintone_options), linet, linecolour, angle, head_x, head_y),]
    
    mouths = [lambda x, y, sizex, sizey, angle: draw_circular_mouth(x+offset(sizex, offset_range), y+offset(sizey, offset_range), sizex/2, sizey/2, random.randint(4, 10), ((sizex+sizey)/2)*random.uniform(0.1, 0.8), random.choice(liptone_options), random.choice(teethtones_options), linet, linecolour, angle, head_x, head_y),
                lambda x, y, sizex, sizey, angle: draw_squaremouth(x+offset(sizex, offset_range), y+offset(sizey, offset_range), sizex, sizey, ((sizex+sizey)/2)*random.uniform(0.1, 0.8), random.choice(liptone_options), random.choice(teethtones_options), linet, linecolour, angle, head_x, head_y),
                lambda x,y,sizex,sizey,angle: smile(x+offset(sizex, offset_range), y+offset(sizey, offset_range), sizex, sizey, ((sizex+sizey)/2)*random.uniform(0.01, 0.1), random.randint(4, 10), random.choice(liptone_options), random.choice(teethtones_options), linet, linecolour, angle, head_x, head_y),]
    noses = [lambda x, y, sizex, sizey, angle: draw_nose(x+offset(sizex, offset_range), y+offset(sizey, offset_range), sizex, sizey, random.choice(skintone_options), linet, False, "black", angle, head_x, head_y)]

    eyes = [lambda x, y, sizex, sizey, angle: draw_eye(x+offset(sizex, offset_range), y+offset(sizey, offset_range), sizex, sizey, sizey*random.uniform(0.1, 0.3), sizey*random.uniform(0.1, 0.3), random.choice(scleratone_options), random.choice(iristone_options), linet, linecolour, angle, head_x, head_y),]

    ears = [lambda x, y, mirror, sizex, sizey, angle: draw_square_ear(x+offset(sizex, offset_range), y+offset(sizey, offset_range), sizex, sizey, random.choice(skintone_options), linet, mirror, linecolour, angle, head_x, head_y),]

    hairs = [lambda x,y, sizex, sizey, angle: draw_parabolic_hair(x+offset(sizex, offset_range), y+offset(sizey, offset_range), sizex/2, sizey/2, random.randint(20, 100), random.uniform(head_size_y*0.25, head_size_y*0.75), linet, random.choice(hairtone_options), angle, head_x, head_y),
                lambda x, y, sizex, sizey, angle: draw_circular_hair(x+offset(sizex, offset_range), y+offset(sizey, offset_range), sizex/2, sizey/2, random.randint(20, 100), random.uniform(head_size_y*0.25, head_size_y*0.75), linet, random.choice(hairtone_options), angle, head_x, head_y),
                lambda x, y, sizex, sizey, angle: draw_square_hair(x+offset(sizex, offset_range), y+offset(sizey, offset_range), sizex*0.25, sizey/2, random.uniform(head_size_y*0.25, head_size_y*0.75), random.randint(20, 100), linet, random.choice(hairtone_options), angle, head_x, head_y),
                lambda x, y, sizex, sizey, angle: draw_square_hair(x+offset(sizex, offset_range), y+offset(sizey, offset_range), sizex, sizey*0.25, random.uniform(head_size_y*0.25, head_size_y*0.75), random.randint(20, 100), linet, random.choice(hairtone_options), angle, head_x, head_y),]



    if stress < 0.1:
        pass

    if 0.1 < stress:
        linet = (5,6)
        #mouths.append(lambda x,y,sizex,sizey: random_image_picker(r"Assets\Bodyparts\Mouth", x+offset(sizex, offset_range), y+offset(sizey, offset_range), sizex, sizey))
        #noses.append(lambda x, y, sizex, sizey: random_image_picker(r"Assets\Bodyparts\Nose", x+offset(sizex, offset_range), y+offset(sizey, offset_range), sizex, sizey))
        #eyes.append(lambda x, y, sizex, sizey: random_image_picker(r"Assets\Bodyparts\Eyes", x+offset(sizex, offset_range), y+offset(sizey, offset_range), sizex, sizey))

    if 0.15 < stress:
        skintone_options.append(random_colour(fucked_skin))
        liptone_options.append(random_colour(fucked_liptones))
        teethtones_options.append(random_colour(fucked_teethtones))
        hairtone_options.append(random_colour(fucked_hairtones))
        scleratone_options.append(random_colour(fucked_scleratones))
        iristone_options.append(random_colour(fucked_iristones))

    if 0.2 < stress:
        linet = (4,6)
        skintone_options.remove(skintone_options[0])
        liptone_options.remove(liptone_options[0])
        teethtones_options.remove(teethtones_options[0])
        hairtone_options.remove(hairtone_options[0])
        scleratone_options.remove(scleratone_options[0])
        iristone_options.remove(iristone_options[0])
        offset_range = (0.05, 0.2)

    if 0.25 < stress:
        linet = (2, 10)
        skintone_options.append(random_colour(skintones))
        skintone_options.append(random_colour(all_colours))
        liptone_options.append(random_colour(liptones))
        liptone_options.append(random_colour(all_colours)) 
        teethtones_options.append(random_colour(teethtones))
        teethtones_options.append(random_colour(all_colours))
        hairtone_options.append(random_colour(hairtones))
        hairtone_options.append(random_colour(all_colours))
        scleratone_options.append(random_colour(scleratones))
        scleratone_options.append(random_colour(all_colours))
        iristone_options.append(random_colour(iristones))
        iristone_options.append(random_colour(all_colours))
        offset_range = (0.025, 0.3)

    hair = random.choice(hairs)
    hair(x, y, head_size_x, head_size_y, angle)
    face = random.choice(faces)
    face(x,y, head_size_x, head_size_y, angle)
    mouth = random.choice(mouths)
    mouth(x, (y+(head_size_y/2)), (head_size_x)*random.uniform(0.3, 0.9), head_size_y*random.uniform(0.25, 0.5), angle)
    nose = random.choice(noses)
    nose(x, (y+(head_size_y/2)*0.25), head_size_x*random.uniform(0.1, 0.4), head_size_y*random.uniform(0.1, 0.4), angle)
    eye = random.choice(eyes)
    eye(eyex, eyey, head_size_y*random.uniform(0.15, 0.3), head_size_x*random.uniform(0.15, 0.3), angle)
    eye(2*x - eyex, eyey, head_size_y*random.uniform(0.15, 0.3), head_size_x*random.uniform(0.15, 0.3), angle)
    ear = random.choice(ears)
    ear((x + (head_size_x/2)+(ear_size_x/2)), y, False, ear_size_x, ear_size_y, angle)
    ear((x - (head_size_x/2)-(ear_size_x/2)), y, True, ear_size_x, ear_size_y, angle)
    pass

draw_face(canvas_width/2, canvas_height/2, canvas_width*0.4, canvas_height*0.4, angle=random.uniform(0, 360))
#smile(canvas_width/2, canvas_height/2, canvas_width*0.4, canvas_height*0.4, canvas_width*0.01, random.randint(4, 10), "red", "white", (5,5), "black", 0)
#canvas.show()
#input("Press Enter to continue...")
piece = canvas.tobytes()

