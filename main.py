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

colors = list(ImageColor.colormap.keys())
canvas = Image.new("RGBA", size=(1000, 1000), color="white")
draw = ImageDraw.Draw(canvas)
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
    img = Img.resize((sizex, sizey), Image.Resampling.LANCZOS)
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
    segemnts = 100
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

def draw_eye(x, y, height, width, eyec, irisc, linet, linecolour=None):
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
    eyeradius = height * 0.1
    draw_curved_line(eix, y, efx, y, x, ecy1, eyec, linet, linecolour)
    draw_curved_line(eix, y, efx, y, x, ecy2, eyec, linet, linecolour)
    draw_circular_shape(x,y,eyeradius, eyeradius, irisc, linet)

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
    nose_points = [(0,50), (-50,50),
              (-80,30), (-80,0),
              (-60, -40),(-20, -80),
              (0, -80), (60, -40),
              (80,0), (80, 30),
              (50,50), (0,50)]
    
    draw_thing_from_coords(x, y, nose_points, nose_colour, scalex, scaley, linet, linecolour)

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
    x1 = x - a*(50*scalex)
    x2 = x + a*(50*scalex)
    x3 = x + a*(33*scalex)
    y1 = y - (100*scaley)
    y2 = y + (100*scaley)
    y3 = y2 - (50*scaley)
    y4 = y1 + (33*scaley)
    points = [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]


    fill_colour(points, earcolour)

    natural_line(x1, y1, x2, y1, linecolour, random.randint(*linet), 0)
    natural_line(x2, y1, x2, y2, linecolour, random.randint(*linet), 0)
    natural_line(x2, y2, x1, y2, linecolour, random.randint(*linet), 0)
    natural_line(x1, y2, x1, y3, linecolour, random.randint(*linet), 0)
    natural_line(x1, y3, x3, y3, linecolour, random.randint(*linet), 0)
    natural_line(x3, y3, x3, y4, linecolour, random.randint(*linet), 0)
    natural_line(x3, y4, x1, y4, linecolour, random.randint(*linet), 0)

def draw_square_eye(x, y, height, width, iris_size, irisc, eyec, linet, linecolour=None):
    draw_square(x, y, width, height, eyec, linet, linecolour)
    draw_square(x, y, width-iris_size, height-iris_size, irisc, linet, linecolour)

def draw_circle_eye(x, y, sizex, sizey, iris_size, irisc, eyec, linet, linecolour=None):
    draw_circular_shape(x, y, sizex/2, sizey/2, eyec, linet, linecolour)
    draw_circular_shape(x, y, (sizex/2)-iris_size, (sizey/2)-iris_size, irisc, linet, linecolour)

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

def draw_circular_shape(x, y, rx, ry, colour=None, linet=(5,5), linecolour="black"):
    segemnts = 100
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



def draw_face(x,y, sx, sy):
    stress = get_stress(x,y)
    print(stress)

    sizem = ((sx+sy)*0.5)/2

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

    if stress < 1.0:
        linet = (5,5)
        linecolour = "black"
        skintone = random_colour(skintones)
        iristone = random_colour(iristones)
        faces = [lambda : draw_square(x, y, sx, sy, skintone, linet, linecolour),
                 lambda : draw_circular_shape(x, y, sx/2, sy/2, skintone, linet, linecolour)]
        
        mouths = [lambda : draw_circular_mouth(x, (y+(sy/2)), (sx/2)*0.75, sy*0.25, random.randint(4, 10), sx*0.15, random_colour(liptones), random_colour(teethtones), linet, linecolour),
                  lambda : draw_squaremouth(x, (y+(sy/2)), sx*0.75, sy*0.33, sx*0.15, random_colour(liptones), random_colour(teethtones), linet, linecolour)]
        
        noses = [lambda : draw_nose(x, (y+(sy/2)*0.25), sx*0.0025, sy*0.0025, skintone, linet, False, "black")]

        eyes = [lambda x, y: draw_eye(x, y, sy*random.uniform(0.15, 0.3), sx*random.uniform(0.15, 0.3), random_colour(scleratones), iristone, linet, linecolour)]

        ears = [lambda x, mirror: draw_square_ear(x, y, sx*0.0025, sy*0.0025, skintone, linet, mirror, linecolour)]

        hairs = [lambda : draw_parabolic_hair(x,y,sx/2, sy/2, random.randint(20, 100), random.uniform(sy*0.25, sy*0.75), linet, random_colour(hairtones)),
                 lambda : draw_circular_hair(x, y, sx/2, sy/2, random.randint(20, 100), random.uniform(sy*0.25, sy*0.75), linet, random_colour(hairtones)),
                 lambda : draw_square_hair(x, y, sx*0.25, sy/2, random.uniform(sy*0.25, sy*0.75), random.randint(20, 100), linet, random_colour(hairtones)),
                 lambda : draw_square_hair(x, y, sx, sy/2, random.uniform(sy*0.25, sy*0.75), random.randint(20, 100), linet, random_colour(hairtones))]
        pass


    hair = random.choice(hairs)
    hair()
    face = random.choice(faces)
    face()
    mouth = random.choice(mouths)
    mouth()
    nose = random.choice(noses)
    nose()
    eye = random.choice(eyes)
    eye(eyex, eyey)
    eye(2*x - eyex, eyey)
    ear = random.choice(ears)
    ear(earx, False)
    ear(2*x - earx, True)
    pass

draw_face(500, 500, 400, 400)
canvas.show()
input("press enter to exit...")