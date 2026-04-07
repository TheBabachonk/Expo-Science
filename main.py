from PIL import Image, ImageDraw
from PIL import ImageColor
from perlin_noise import PerlinNoise
import random
import math
import os

z_offset = random.random()

def get_stress(x, y):
    stress = abs(noise([x/500, y/500, z_offset]))*1.5
    return stress

def random_colour(listofcolours):
    return random.choice(listofcolours)

canvas_width = 600
canvas_height = 600
canvas_colour = "white"
colors = list(ImageColor.colormap.keys())
canvas = Image.new("RGBA", size=(canvas_width, canvas_height), color=canvas_colour)
draw = ImageDraw.Draw(canvas)
noise = PerlinNoise(octaves=random.randint(1, 10), seed=random.randint(0, 1000))

def clear_canvas():
    global canvas, draw, noise, z_offset
    canvas = Image.new("RGBA", size=(canvas_width, canvas_height), color=canvas_colour)
    draw = ImageDraw.Draw(canvas)
    z_offset = random.random()
    noise = PerlinNoise(octaves=random.randint(1, 10), seed=random.randint(0, 1000))

def draw_thing_from_coords(x, y, points, colour, scalex, scaley, linet, linecolour, mirror=False):
    coords = []
    stress = get_stress(x, y)
    for px, py in points:
        if mirror:
            px = -px
        cx = x + (px * scalex)
        cy = y + (py * scaley)
        coords.append((cx, cy))  

    fill_colour(coords, colour, stress) 

    prev_x, prev_y = None, None
    for curr_x, curr_y in coords:
        if prev_x is not None and prev_y is not None:
            stresss = get_stress(curr_x, curr_y)
            if stresss > 0.6:
                break
            elif 0.5 < stresss < 0.6:
                pass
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
    points = [(ix1, iy1)]
    dy = iy2-iy1
    dx = ix2-ix1
    segments = int(math.sqrt(((dx)**2)+((dy)**2)))
    dangle = math.atan2(dy, dx)
    a = math.radians(angle)
    fangle = dangle + a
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
        rx = lx * math.cos(a) - ly * math.sin(a)
        ry = lx * math.sin(a) + ly * math.cos(a)
        cx = ix1 + rx
        cy = iy1 + ry
        cx += math.cos(fangle + math.pi/2) * n_val * distortionx
        cy += math.sin(fangle + math.pi/2) * n_val * distortiony
        points.append((cx, cy))

    draw.line(points, fill=colour, width=linerange)
#redo coordinates so its more sclalbele sum coords needs to be 1
def draw_hand(x, y, scalex, scaley, handcolour, linet, linecolour=None):
    hand_points = [
        (0, 50), (-50, 50), (-70, 10), (-100, -10), (-60, -20), 
        (-50, -80), (-30, -80), (-20, -30), (-15, -90), (5, -90), 
        (10, -30), (15, -85), (35, -85), (40, -20), (50, -60), 
        (65, -60), (70, 20), (50, 50), (0, 50)
    ]

    draw_thing_from_coords(x, y, hand_points, handcolour, scalex, scaley, linet, linecolour)

def draw_curved_line(ix, iy, fx, fy, cx, cy, curvecolour, linet, linecolour=None):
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
        angle = math.atan2(ty, tx)

        n_val = noise([p/200])

        final_x = bx + math.cos(angle + math.pi/2) * n_val
        final_y = by + math.sin(angle + math.pi/2) * n_val
        
        points.append((final_x, final_y))
    fill_colour(points, curvecolour, get_stress((ix+fx)/2, (iy+fy)/2))
    for i in range(len(points)-1):
        natural_line(points[i][0], points[i][1], points[i+1][0], points[i+1][1], linecolour, random.randint(*linet), 0)

def draw_circular_shape(x, y, rx, ry, colour=None, linet=(5,5), linecolour="black"):
    segemnts = 20
    points = []
    for i in range(segemnts):
        t = i/segemnts
        angle = t * 2 * math.pi
        ex = x + rx * math.cos(angle)
        ey = y + ry * math.sin(angle)
        points.append((ex, ey))
        pass
    fill_colour(points, colour, get_stress(x,y))
    for i in range(len(points)-1):
        natural_line(points[i][0], points[i][1], points[i+1][0], points[i+1][1], linecolour, random.randint(*linet), 0)

def draw_eye(x, y, height, width, irirs_h, iris_w, eyec, irisc, linet, linecolour=None):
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
    draw_curved_line(eix, y, efx, y, x, ecy1, eyec, linet, linecolour)
    draw_curved_line(eix, y, efx, y, x, ecy2, eyec, linet, linecolour)
    draw_circular_shape(x,y, irirs_h, iris_w, irisc, linet)

def draw_square(x,y,width, height, squarecolour, linet, linecolour=None):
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

    fill_colour(points, squarecolour, stress)
    natural_line(x1, y1, x2, y1, linecolour, random.randint(*linet), 0)
    natural_line(x2, y1, x2, y2,linecolour, random.randint(*linet), 0)
    natural_line(x2, y2, x1, y2, linecolour, random.randint(*linet), 0)
    natural_line(x1, y2, x1, y1, linecolour, random.randint(*linet), 0)

def draw_cross(x, y, width, height, linet, linecolour=None):
    half_w = width/2
    half_h = height/2

    x1 = x - half_w
    x2 = x + half_w
    y1 = y - half_h
    y2 = y + half_h

    natural_line(x1, y1, x2, y2, linecolour, random.randint(*linet), 0)
    natural_line(x2, y1, x1, y2,linecolour, random.randint(*linet), 0)

def draw_squaremouth(x, y, lw, lh, lt, lipc, teethc, linet, linecolour=None):
    innerlipw = lw-lt
    innerliph = lh-lt
    teethlinex1 = x-(innerlipw/2)
    teethlinex2 = x+(innerlipw/2)
    teethliney1 = y-(innerliph/2)
    teethliney2 = y+(innerliph/2)
    teethlinex = teethlinex2-teethlinex1
    numberofteeth = random.randint(4, 8)

    draw_square(x, y, lw, lh, lipc, linet, linecolour)
    draw_square(x, y, innerlipw, innerliph, teethc, linet, linecolour)
    natural_line(teethlinex1, y, teethlinex2, y, linecolour, random.randint(*linet), 0)

    for n in range(numberofteeth):
        tx = (n*(teethlinex/numberofteeth))+teethlinex1
        natural_line(tx, teethliney1, tx, teethliney2, linecolour, random.randint(*linet), 0)

def draw_nose(x, y, scalex, scaley, nose_colour, linet, mirror=False, linecolour=None):
    nose_points = [(0.25, -0.5), (0.375, -0.25), (0.5, 0), (0.5, 0.25), (0.25, 0.5), (-0.25, 0.5), (-0.5, 0.25), (-0.5, 0), (-0.375, -0.25), (-0.25, -0.5)]
    
    draw_thing_from_coords(x, y, nose_points, nose_colour, scalex, scaley, linet, linecolour, mirror)

def draw_circular_mouth(x,y,radiusx, radiusy, nt, lipt, lipc, teethc, linet, linecolour=None):

    teeth_radiusx = radiusx - lipt
    teeth_radiusy = radiusy - lipt
    tlinex1 = x + teeth_radiusx
    tlinex2 = x - teeth_radiusx
    draw_circular_shape(x, y, radiusx, radiusy, lipc, linet)
    draw_circular_shape(x, y, radiusx-lipt, radiusy-lipt, teethc, linet, linecolour)
    natural_line(tlinex1, y, tlinex2, y, linecolour, random.randint(*linet), 0)
    p = []

    for i in range(nt):
        t = i/nt
        angle1 = t * math.pi
        rel_x = teeth_radiusx * math.cos(angle1)
        y1 = y + math.sqrt((teeth_radiusy**2)*max(0, (1-((rel_x**2)/(teeth_radiusx**2)))))
        y2 = y - math.sqrt((teeth_radiusy**2)*max(0, (1-((rel_x**2)/(teeth_radiusx**2)))))
        x1 = x + rel_x
        p.append((x1, y1, x1, y2))
        natural_line(x1, y1, x1, y2, linecolour, random.randint(*linet), 0)
        pass
    print(p)
    pass

def draw_square_ear(x, y, scalex, scaley, earcolour, linet, mirror=False, linecolour=None):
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
    points = [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]


    fill_colour(points, earcolour)

    natural_line(x1, y1, x2, y1, linecolour, random.randint(*linet), 0)
    natural_line(x2, y1, x2, y2, linecolour, random.randint(*linet), 0)
    natural_line(x2, y2, x1, y2, linecolour, random.randint(*linet), 0)
    natural_line(x1, y2, x1, y3, linecolour, random.randint(*linet), 0)
    natural_line(x1, y3, x3, y3, linecolour, random.randint(*linet), 0)
    natural_line(x3, y3, x3, y4, linecolour, random.randint(*linet), 0)
    natural_line(x3, y4, x1, y4, linecolour, random.randint(*linet), 0)

def draw_square_eye(x, y, height, width, iris_h, iris_w, irisc, eyec, linet, linecolour=None):
    draw_square(x, y, width, height, eyec, linet, linecolour)
    draw_square(x, y, iris_w, iris_h, irisc, linet, linecolour)

def draw_circle_eye(x, y, sizex, sizey, iris_h, iris_w, irisc, eyec, linet, linecolour=None):
    draw_circular_shape(x, y, sizex/2, sizey/2, eyec, linet, linecolour)
    draw_circular_shape(x, y, iris_w, iris_h, irisc, linet, linecolour)

def draw_parabolic_hair(x,y,sizex,sizey,hairdensity,hairlength, linet, linecolour=None):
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
        natural_line(hx, hy, hx, hy-hairlength, linecolour, random.randint(*linet), 0)
        pass
    pass

def draw_circular_hair(x,y,rx, ry,hairdensity,hairlength,linet, linecolour=None):
    for i in range(hairdensity):
        t = i/hairdensity
        angle = math.pi + (t * math.pi)

        hx = x + rx * math.cos(angle)
        hy = y + ry * math.sin(angle)

        end_x = hx + math.cos(angle) * hairlength
        end_y = hy + math.sin(angle) * hairlength 
        
        natural_line(hx, hy, end_x, end_y, linecolour, random.randint(*linet), 0)
        pass
    pass

def draw_square_hair(x, y, sizex, sizey, hairlength, hairdensity, linet, linecolour=None):
    segments = sizex/hairdensity
    for i in range(hairdensity):
        hx = x - (sizex/2) + (i*segments)
        hy = y - (sizey/2)
        natural_line(hx, hy, hx, hy-hairlength, linecolour, random.randint(*linet), 0)
    pass



def draw_face(x,y, sx, sy):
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

    skintones = [
        "#FFF1E6",
        "#FFE0CC",
        "#FFD1A9",
        "#F1C27D",
        "#E0AC69",
        "#C68642",
        "#A66E3A",
        "#8D5524",
        "#6B3F1D",
        "#4B2E1E",
    ]

    liptones = [
        "#FFB3BA",
        "#4B2E1E",
        "#FF0000",
        "#FF69B4",
        "#FF1493",
        "#A66E3A",
        "#8D5524",
        "#6B3F1D",
    ]

    teethtones = [
        "#FFFFFF",
        "#FEFEFE",
        "#FFF9E6",
        "#F8F7EE",
        "#F0E8D0",
        "#EFE7CD",
    ]

    iristones = [
        # Browns
        "#3B2F2F",  # dark brown
        "#5A3E2B",  # medium brown
        "#7A4A2B",  # light brown
        "#8B5A33",  # warm brown
        # Hazel (mixes of brown/green/gold)
        "#8E6B3A",  # hazel warm
        "#9A7F50",  # hazel light
        "#806B4A",  # hazel greenish
        # Greens
        "#486b45",  # deep green
        "#6AA06A",  # green
        "#88C08F",  # light green
        # Blues
        "#244E9C",  # deep blue
        "#4A90E2",  # medium blue
        "#A7C7E7",  # light blue
        # Greys
        "#8E8F91",  # grey
        "#B4B7BA",  # light grey
        # Amber/golden
        "#C79A2B",  # amber
        "#D4A24A",  # golden
    ]

    scleratones = [
    "#FFFFFF", "#FEFDF8", "#F8F5ED", "#F2EDE1",
    "#EFE6D5", "#F4E5C1", "#F9E4B0",
    "#F7D9C6", "#F3D1CF", "#EBC7C9"
    ]
    
    hairtones = [
        "#000000",  # black
        "#2C1608",  # very dark brown
        "#4B2E1E",  # dark brown
        "#6B3F1D",  # medium brown
        "#8D5524",  # light brown
        "#A66E3A",  # chestnut
        "#B86B3A",  # auburn
        "#C56A37",  # copper
        "#DDA15E",  # honey blonde
        "#E6C28C",  # golden blonde
        "#F1D7B4",  # light/blonde
        "#F8EAD8",  # platinum/blonde
        "#C2B280",  # dirty/blonde
        "#B88E68",  # strawberry blonde
        "#9E7B6A",  # sandy
        "#A89F91",  # ash/greyish blonde
        "#808080",  # grey
        "#FFFFFF",  # white
        "#6A4E42",  # hazel-ish (warm brown)
    ]

    if stress < 0.1:
        linet = (5,5)
        linecolour = "black"
        skintone = random_colour(skintones)
        iristone = random_colour(iristones)
        head_size_x = sx*random.uniform(0.6, 1.5)
        head_size_y = sy*random.uniform(0.6, 1.5)
        ear_size_x = sx*random.uniform(0.1, 0.33)
        ear_size_y = sy*random.uniform(0.3, 0.5)
        faces = [lambda x, y, sizex, sizey: draw_square(x, y, sizex, sizey, skintone, linet, linecolour),
                 lambda x, y, sizex, sizey: draw_circular_shape(x, y, sizex/2, sizey/2, skintone, linet, linecolour)]
        
        mouths = [lambda x, y, sizex, sizey: draw_circular_mouth(x, y, sizex/2, sizey/2, random.randint(4, 10), head_size_x*0.15, random_colour(liptones), random_colour(teethtones), linet, linecolour),
                  lambda x, y, sizex, sizey: draw_squaremouth(x, y, sizex, sizey, head_size_x*0.15, random_colour(liptones), random_colour(teethtones), linet, linecolour)]
        
        noses = [lambda x, y, sizex, sizey: draw_nose(x, y, sizex, sizey, skintone, linet, False, "black")]

        eyes = [lambda x, y, sizex, sizey: draw_eye(x, y, sizex, sizey, sizey*random.uniform(0.1, 0.3), sizey*random.uniform(0.1, 0.3), random_colour(scleratones), iristone, linet, linecolour)]

        ears = [lambda x, y, mirror, sizex, sizey: draw_square_ear(x, y, sizex, sizey, skintone, linet, mirror, linecolour)]

        hairs = [lambda x,y, sizex, sizey: draw_parabolic_hair(x,y, sizex/2, sizey/2, random.randint(20, 100), random.uniform(head_size_y*0.25, head_size_y*0.75), linet, random_colour(hairtones)),
                 lambda x, y, sizex, sizey: draw_circular_hair(x, y, sizex/2, sizey/2, random.randint(20, 100), random.uniform(head_size_y*0.25, head_size_y*0.75), linet, random_colour(hairtones)),
                 lambda x, y, sizex, sizey: draw_square_hair(x, y, sizex*0.25, sizey/2, random.uniform(head_size_y*0.25, head_size_y*0.75), random.randint(20, 100), linet, random_colour(hairtones)),
                 lambda x, y, sizex, sizey: draw_square_hair(x, y, sizex, sizey/2, random.uniform(head_size_y*0.25, head_size_y*0.75), random.randint(20, 100), linet, random_colour(hairtones))]
        pass

    if 0.1 <stress < 1.0:
        linet = (5,5)
        linecolour = "black"
        skintone = random_colour(skintones)
        iristone = random_colour(iristones)
        head_size_x = sx*random.uniform(0.6, 1.5)
        head_size_y = sy*random.uniform(0.6, 1.5)
        ear_size_x = sx*random.uniform(0.1, 0.33)
        ear_size_y = sy*random.uniform(0.3, 0.5)
        faces = [lambda x, y, sizex, sizey: draw_square(x, y, sizex, sizey, skintone, linet, linecolour),
                 lambda x, y, sizex, sizey: draw_circular_shape(x, y, sizex/2, sizey/2, skintone, linet, linecolour)]
        
        mouths = [lambda x, y, sizex, sizey: draw_circular_mouth(x, y, sizex/2, sizey/2, random.randint(4, 10), head_size_x*0.15, random_colour(liptones), random_colour(teethtones), linet, linecolour),
                  lambda x, y, sizex, sizey: draw_squaremouth(x, y, sizex, sizey, head_size_x*0.15, random_colour(liptones), random_colour(teethtones), linet, linecolour),
                  lambda x, y, sizex, sizey: draw_curved_line(x-(sizex/2), y, x+(sizex/2), y, x, y+(sizey/2), random_colour(liptones), linet, linecolour),
                  lambda x, y, sizex, sizey: random_image_picker(r"Assets\Bodyparts\Mouth", x, y, sizex, sizey)]
        
        noses = [lambda x, y, sizex, sizey: draw_nose(x, y, sizex, sizey, skintone, linet, False, "black"),
                 lambda x, y, sizex, sizey: random_image_picker(r"Assets\Bodyparts\Nose", x, y, sizex, sizey)]

        eyes = [lambda x, y, sizex, sizey: draw_eye(x, y, sizex, sizey, sizex*random.uniform(0.1, 0.6), sizey*random.uniform(0.1, 0.6), random_colour(scleratones), iristone, linet, linecolour),
                lambda x, y, sizex, sizey: draw_square_eye(x, y, sizex, sizey, sizex*random.uniform(0.1, 0.6), sizey*random.uniform(0.1, 0.6), random_colour(scleratones), iristone, linet, linecolour),
                lambda x, y, sizex, sizey: draw_circle_eye(x, y, sizex/2, sizey/2, sizex*random.uniform(0.1, 0.6), sizey*random.uniform(0.1, 0.6), random_colour(scleratones), iristone, linet, linecolour),
                lambda x, y, sizex, sizey: random_image_picker(r"Assets\Bodyparts\Eyes", x, y, sizex, sizey)]

        ears = [lambda x, y, mirror, sizex, sizey: draw_square_ear(x, y, sizex, sizey, skintone, linet, mirror, linecolour)]

        hairs = [lambda x,y, sizex, sizey: draw_parabolic_hair(x,y, sizex/2, sizey/2, random.randint(20, 100), random.uniform(head_size_y*0.25, head_size_y*0.75), linet, random_colour(hairtones)),
                 lambda x, y, sizex, sizey: draw_circular_hair(x, y, sizex/2, sizey/2, random.randint(20, 100), random.uniform(head_size_y*0.25, head_size_y*0.75), linet, random_colour(hairtones)),
                 lambda x, y, sizex, sizey: draw_square_hair(x, y, sizex*0.25, sizey/2, random.uniform(head_size_y*0.25, head_size_y*0.75), random.randint(20, 100), linet, random_colour(hairtones)),
                 lambda x, y, sizex, sizey: draw_square_hair(x, y, sizex, sizey/2, random.uniform(head_size_y*0.25, head_size_y*0.75), random.randint(20, 100), linet, random_colour(hairtones))]
        pass


    hair = random.choice(hairs)
    hair(x, y, head_size_x, head_size_y)
    face = random.choice(faces)
    face(x,y, head_size_x, head_size_y)
    mouth = random.choice(mouths)
    mouth(x, (y+(head_size_y/2)), (head_size_x)*random.uniform(0.3, 0.9), head_size_y*random.uniform(0.25, 0.5))
    nose = random.choice(noses)
    nose(x, (y+(head_size_y/2)*0.25), head_size_x*random.uniform(0.1, 0.4), head_size_y*random.uniform(0.1, 0.4))
    eye = random.choice(eyes)
    eye(eyex, eyey, head_size_y*random.uniform(0.15, 0.3), head_size_x*random.uniform(0.15, 0.3))
    eye(2*x - eyex, eyey, head_size_y*random.uniform(0.15, 0.3), head_size_x*random.uniform(0.15, 0.3))
    ear = random.choice(ears)
    ear((x + (head_size_x/2)+(ear_size_x/2)), y, False, ear_size_x, ear_size_y)
    ear((x - (head_size_x/2)-(ear_size_x/2)), y, True, ear_size_x, ear_size_y)
    pass

draw_face(canvas_width/2, canvas_height/2, canvas_width*0.4, canvas_height*0.4)
piece = canvas.tobytes()