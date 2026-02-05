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
    canvas.paste(img,(x-(sizex//2), y-(sizey//2)), img)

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


def draw_face(x, y, scale):

    stress = abs(noise([x/500, y/500, random.random()]))*2.5
    print(stress)

    if stress < 0.25:
        face_list = [lambda : draw_circle(x, y, 100*scale, random_colour(colors)),
                     lambda : draw_square(x, y, 100*scale, 100* scale, random_colour(colors))
                     ]
        face = random.choice(face_list)
        face()

        eyes = 2
        prev_i_x = x
        prev_i_y = y
        for i in range(eyes):
            eye_pos_y = prev_i_y - (random.randint(20, 35) * scale)
            eye_x_pos = [ prev_i_x + (random.randint(-30, -20) * scale),
                         prev_i_x + (random.randint(20, 30) * scale)
            ]
            eye_pos_x = random.choice(eye_x_pos)
            eye_list = [lambda : draw_eye(eye_pos_x, eye_pos_y, 20*scale, 20*scale, random_colour(colors), random_colour(colors)),
                        lambda : random_image_picker(r"Assets\Eyes", eye_pos_x, eye_pos_y, 20*scale, 20*scale),

            ]      
            eye = random.choice(eye_list)
            eye()
            prev_i_x = eye_pos_y
            prev_i_x = eye_pos_x
        
        mouth_pos_y = (y+30) + (random.randint(-5, 5))
        mouth_pos_x = x + (random.randint(0, 30))
        mouth_list = [lambda : draw_squaremouth(mouth_pos_x, mouth_pos_y, 60, 60, 15, random_colour(colors), random_colour(colors)),
                      lambda : random_image_picker(r"Assets\Mouth", mouth_pos_x, mouth_pos_y, 40*scale, 40*scale),
                      lambda : draw_circular_mouth(mouth_pos_x, mouth_pos_y, 30, 10, random_colour(colors), random_colour(colors))
                      ]
        mouth = random.choice(mouth_list)
        mouth()

        nose_list = [lambda : draw_nose(x+(random.uniform(-5,5)*scale),y+(random.uniform(-5,5)*scale), scale*0.25, random_colour(colors)),
                     lambda : random_image_picker(r"Assets\Nose",x+(random.randint(-5,5)*scale), y+(random.randint(-5,5)*scale), 40*scale, 40*scale),                
        ]
        nose = random.choice(nose_list)
        nose()
        


    if 0.25 < stress < 0.5:
        face_list = [
            lambda : draw_square(x, y, 100*scale, 100*scale, random_colour(colors)), 
            lambda : random_image_picker(r"Assets\Nose", x, y, 100*scale, 100*scale),
            lambda : random_image_picker(r"Assets\Eyes", x, y, 100*scale, 100*scale),
            lambda : random_image_picker(r"Assets\Mouth", x, y, 100*scale, 100*scale),
            lambda : draw_squaremouth(x, y, 100*scale, 100*scale, 50*scale, random_colour(colors), random_colour(colors)),
            lambda : draw_eye(x, y, 100*scale, 100*scale, "blue", "red"),
        ]
        face = random.choice(face_list)
        print(face)
        face()
        pass

    if 0.5 < stress < 1.0:
        face_list = [lambda : draw_hand(x, y, scale, random_colour(colors)),
                     lambda : draw_cross(x, y, 500 * scale, 500 * scale),
                     ]
        face = random.choice(face_list)
        face()
        pass

draw_face(500, 500, 1)
canvas.show()
input("press enter to exit...")
