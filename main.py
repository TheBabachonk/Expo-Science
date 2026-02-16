from PIL import Image, ImageDraw
from PIL import ImageColor
from perlin_noise import PerlinNoise
import random
import math
import os

canvas = Image.new("RGBA", size=(1000, 1000), color=(255, 255, 255, 255))
draw = ImageDraw.Draw(canvas)
noise = PerlinNoise(octaves=10, seed=42)
colors = list(ImageColor.colormap.keys())
z_offset = random.random()


features = {"eyes" : [lambda x,y,size : draw_eye(x, y, size, size, random_colour(colors), random_colour(colors)),
                      lambda x,y,size : random_image_picker(r"Assets\Eyes", x, y, int(size), int(size)),
                      lambda x,y,size : draw_cross(x, y, size, size),
                      lambda x,y,size : draw_square(x, y, size, size, random_colour(colors)),
                      lambda x,y,size : draw_circle(x, y, (size/2), random_colour(colors)), 
                      lambda x,y,size : draw_square_eye(x, y, size, size, size*0.3, random_colour(colors), random_colour(colors)),
                      lambda x,y,size : draw_circle_eye(x,y,size, size*0.2, random_colour(colors), random_colour(colors))],

                      
            "mouths" : [lambda x,y,size : draw_circular_mouth(x, y, (size/2), size*0.1, random_colour(colors), random_colour(colors)),
                        lambda x,y,size : draw_squaremouth(x, y, size, size, size*0.15, random_colour(colors), random_colour(colors)),
                        lambda x,y,size : random_image_picker(r"Assets\Mouth", x, y, int(size), int(size))],

            "noses" : [lambda x,y,size : draw_nose(x,y,size/100,random_colour(colors)),
                       lambda x,y,size : random_image_picker(r"Assets\Nose", x, y, int(size), int(size))],

            "heads" : [lambda x,y,size : draw_circle(x,y,(size/2),random_colour(colors)),
                       lambda x,y,size : draw_square(x,y, size, size, random_colour(colors))],

            "random" : [lambda x,y,size : draw_eye(x, y, size, size, random_colour(colors), random_colour(colors)),
                      lambda x,y,size : random_image_picker(r"Assets\Eyes", x, y, int(size), int(size)),
                      lambda x,y,size : draw_cross(x, y, size, size),
                      lambda x,y,size : draw_square(x, y, size, size, random_colour(colors)),
                      lambda x,y,size : draw_circle(x, y, (size/2), random_colour(colors)), 
                      lambda x,y,size : draw_square_eye(x, y, size, size, size*0.3, random_colour(colors), random_colour(colors)),
                      lambda x,y,size : draw_circle_eye(x,y,size, size*0.2, random_colour(colors), random_colour(colors)), lambda x,y,size : draw_circular_mouth(x, y, (size/2), size*0.1, random_colour(colors), random_colour(colors)),
                      lambda x,y,size : draw_squaremouth(x, y, size, size, size*0.15, random_colour(colors), random_colour(colors)),
                      lambda x,y,size : random_image_picker(r"Assets\Mouth", x, y, int(size), int(size)), 
                      lambda x,y,size : draw_nose(x,y,size/100,random_colour(colors)),
                      lambda x,y,size : random_image_picker(r"Assets\Nose", x, y, int(size), int(size)), 
                      lambda x,y,size : draw_circle(x,y,(size/2),random_colour(colors)),
                      lambda x,y,size : draw_square(x,y, size, size, random_colour(colors)),
                      lambda x,y,size : draw_face(x,y,size)]
                       }

def random_colour(listofcolours):
    return random.choice(listofcolours)

def draw_thing_from_coords(x, y, points, colour, scale):
    coords = []
    for px, py in points:
        cx = x + (px * scale)
        cy = y + (py * scale)
        coords.append((cx, cy))
    
    fill_colour(coords, colour)

    prev_x, prev_y = None, None
    for curr_x, curr_y in coords:
        if prev_x is not None and prev_y is not None:
            natural_line(prev_x, prev_y, curr_x, curr_y)
        
        prev_x = curr_x
        prev_y = curr_y
    pass

def random_image_picker(folder, x, y, sizex, sizey):
    files = os.listdir(folder)
    random_file = random.choice(files)
    Img = Image.open(os.path.join(folder, random_file))
    img = Img.resize((sizex, sizey), Image.Resampling.LANCZOS)
    canvas.paste(img, (int(x - sizex // 2), int(y - sizey // 2)), img)

def fill_colour(ps, colour):
    draw.polygon(ps, fill=colour, outline=None)

def natural_line(ix1, iy1, ix2, iy2):
    points = [(ix1, iy1)]
    dy = iy2-iy1
    dx = ix2-ix1
    segments = int(math.sqrt(((dx)**2)+((dy)**2)))
    angle = math.atan2(dy, dx)
    distortionx = random.uniform(0, 10)
    distortiony = random.uniform(0, 10)

    for p in range(segments):
        t = p/segments if segments > 0 else 1
        n_val = noise([p/200])
        cx = ix1 + (dx * t)
        cy = iy1 + (dy * t)
        cx += math.cos(angle + math.pi/2) * n_val * distortionx
        cy += math.sin(angle + math.pi/2) * n_val * distortiony
        points.append((cx, cy))

    draw.line(points, fill="black", width=5)
    pass

def draw_hand(x, y, scale, handcolour):
    hand_points = [
        (0, 50), (-50, 50), (-70, 10), (-100, -10), (-60, -20), 
        (-50, -80), (-30, -80), (-20, -30), (-15, -90), (5, -90), 
        (10, -30), (15, -85), (35, -85), (40, -20), (50, -60), 
        (65, -60), (70, 20), (50, 50), (0, 50)
    ]

    draw_thing_from_coords(x, y, hand_points, handcolour, scale)

def draw_circle(x, y, radius, circlecolour):
    segments = 100
    points = []


    for p in range(segments):
        t = p/segments
        n_val = noise([p/20]) * (radius * 0.05)
        angle = t * 2 * math.pi
        cx = x + math.cos(angle) * radius
        cy = y + math.sin(angle) * radius
        cx += math.cos(angle) * n_val
        cy += math.sin(angle) * n_val

        points.append((cx, cy))
    fill_colour(points, circlecolour)
    draw.line(points, fill="black", width=4 )

def draw_curved_line(ix, iy, fx, fy, cx, cy, curvecolour):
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
    fill_colour(points, curvecolour)
    draw.line(points, fill="black", width=5, joint="round")

def draw_eye(x, y, height, width, eyec, irisc):
    half_h = height / 2
    half_w = width / 2
    eix = x - half_w
    efx = x + half_w
    ecy1 = y - half_h
    ecy2 = y + half_h
    eyeradius = height * 0.1
    draw_curved_line(eix, y, efx, y, x, ecy1, eyec)
    draw_curved_line(eix, y, efx, y, x, ecy2, eyec)
    draw_circle(x,y,eyeradius,irisc)

def draw_square(x,y,width, height, squarecolour):
    half_w = width / 2
    half_h = height / 2
    x1 = x - half_w
    x2 = x + half_w
    y1 = y - half_h
    y2 = y + half_h
    points = [(x1, y1), (x2, y1), (x2, y1), (x2, y2), (x2, y2), (x1, y2), (x1, y2), (x1, y1)]

    fill_colour(points, squarecolour)
    natural_line(x1, y1, x2, y1)
    natural_line(x2, y1, x2, y2)
    natural_line(x2, y2, x1, y2)
    natural_line(x1, y2, x1, y1)
    pass

def draw_cross(x, y, width, height):
    half_w = width/2
    half_h = height/2

    x1 = x - half_w
    x2 = x + half_w
    y1 = y - half_h
    y2 = y + half_h

    natural_line(x1, y1, x2, y2)
    natural_line(x2, y1, x1, y2)
    pass

def draw_squaremouth(x, y, lw, lh,lt,lipc,teethc):

    innerlipw = lw-lt
    innerliph = lh-lt
    teethlinex1 = x-(innerlipw/2)
    teethlinex2 = x+(innerlipw/2)
    teethliney1 = y-(innerliph/2)
    teethliney2 = y+(innerliph/2)
    teethlinex = teethlinex2-teethlinex1
    numberofteeth = random.randint(4, 8)

    draw_square(x, y, lw, lh, lipc)
    draw_square(x, y, innerlipw, innerliph, teethc)
    natural_line(teethlinex1, y, teethlinex2, y)

    for n in range(numberofteeth):
        x = (n*(teethlinex/numberofteeth))+teethlinex1
        natural_line(x, teethliney1, x, teethliney2)

def draw_nose(x, y, scale, nose_colour):
    nose_points = [(0,50), (-50,50),
              (-80,30), (-80,0), 
              (-60, -40),(-20, -80),
              (0, -80), (60, -40),
              (80,0), (80, 30),
              (50,50), (0,50)]
    
    draw_thing_from_coords(x, y, nose_points, nose_colour, scale)

def draw_circular_mouth(x,y,radius, lipt, lipc, teethc):
    mouth_radius = radius - lipt
    mouthline1 = x + mouth_radius
    mouthline2 = x - mouth_radius
    a = mouth_radius/((x-mouthline1) * (x-mouthline2))
    draw_circle(x, y, radius,lipc)
    draw_circle(x,y, mouth_radius,teethc)
    natural_line(mouthline1, y, mouthline2, y)
    numberofteeth = random.randint(4, 8)
    for n in range(numberofteeth):
        x = (n*((mouthline2-mouthline1)/numberofteeth))+mouthline1
        y1 = y - a*((x-mouthline1)*(x-mouthline2))
        y2 = y + a*((x-mouthline1)*(x-mouthline2))
        natural_line(x, y1, x, y2)
        pass

def draw_square_ear(x, y, scale, earcolour):
    x1 = x - (50*scale)
    x2 = x + (50*scale)
    x3 = x + (33*scale)
    y1 = y - (100*scale)
    y2 = y + (100*scale)
    y3 = y2 - (50*scale)
    y4 = y1 + (33*scale)
    points = [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]

    fill_colour(points, earcolour)

    natural_line(x1, y1, x2, y1)
    natural_line(x2, y1, x2, y2)
    natural_line(x2, y2, x1, y2)
    natural_line(x1, y2, x1, y3)
    natural_line(x1, y3, x3, y3)
    natural_line(x3, y3, x3, y4)
    natural_line(x3, y4, x1, y4)

def draw_square_eye(x, y, height, width, iris_size, irisc, eyec):
    draw_square(x, y, width, height, eyec)
    draw_square(x, y, width-iris_size, height-iris_size, irisc)

def draw_circle_eye(x, y, size, iris_size, irisc, eyec):
    draw_circle(x, y, size/2, eyec)
    draw_circle(x, y, (size/2)-iris_size, irisc)
    pass

def draw_face(x, y, size):

    stress = abs(noise([x/500, y/500, z_offset]))*1.5
    print(stress)

    neye_offset_x = size*0.25
    neye_offset_y = size*0.25
    nmouth_offset_y = size*0.25
    nmouth_offset_x = 0
    nnose_offset_x = 0
    nnose_offset_y = 0
    if stress < 0.15:
        # perfect
        chaos_range = (0,0)
        numberofeyes = 2
        eye_shit = 1
        eye_size = size * 0.2
        mouth_size = size * 0.4
        nose_size = size * 0.25
        head_size = size
        mouths = "mouths"
        noses = "noses"
        eyes = "eyes"
        heads = "heads"
    if 0.15 < stress < 0.25:
        #starting to get weird
        chaos_range = (size*0.025, size*0.05)
        numberofeyes = 2
        eye_shit = random.choice([-1,1])
        eye_size = size * 0.2
        mouth_size = size * 0.4
        nose_size = size * 0.25
        head_size = size
        mouths = "mouths"
        noses = "noses"
        eyes = "eyes"
        heads = "heads"
        pass
    if 0.25 < stress < 1.0:
        #wierdo
        chaos_range = (0,size*0.025)
        numberofeyes = 2
        eye_shit = random.choice([-1,1])
        eye_size = size * 0.2
        mouth_size = size * 0.4
        nose_size = size * 0.25
        head_size = size
        mouths = "random"
        noses = "random"
        eyes = "random"
        heads = "random"



    face = random.choice(features[heads])
    face(x, y, head_size)

    mouth_offset_x = (random.uniform(*chaos_range)) * random.choice([-1, 1])
    mouth_offset_y = (random.uniform(*chaos_range)) * random.choice([-1, 1])
    mouth = random.choice(features[mouths])
    mouth((x+nmouth_offset_x)+mouth_offset_x, (y+nmouth_offset_y)+mouth_offset_y, mouth_size)

    nose_offset_x = (random.uniform(*chaos_range)) * random.choice([-1, 1])
    nose_offset_y = (random.uniform(*chaos_range)) * random.choice([-1, 1])
    nose = random.choice(features[noses])
    nose((x+nnose_offset_x)+nose_offset_x, (y+nnose_offset_y)+nose_offset_y, nose_size)

    for i in range(numberofeyes):
        eye_offset_x = (random.uniform(*chaos_range)) * random.choice([-1, 1])
        eye_offset_y = (random.uniform(*chaos_range)) * random.choice([-1, 1])
        eye = random.choice(features[eyes])
        eye((x+(neye_offset_x*eye_shit))+eye_offset_x, (y-neye_offset_y)-eye_offset_y, eye_size)
        eye_shit *= -1

for i in range(100):
    draw_face(random.uniform(10, 990), random.uniform(10, 990), random.uniform(50, 250))

canvas.show()
input("press enter to exit...")
