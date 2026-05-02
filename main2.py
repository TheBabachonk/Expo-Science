from PIL import Image, ImageDraw
from PIL import ImageColor
from perlin_noise import PerlinNoise
import random
import math
import os

features = {
    "eyes": [
        lambda x,y,size,linet,stress, mirror, linecolour: draw_eye(x, y, size, size, random_colour(colors), random_colour(colors), linet, linecolour),
        lambda x,y,size,linet,stress, mirror, linecolour: random_image_picker(r"Assets\Eyes", x, y, int(size), int(size)),
        lambda x,y,size,linet,stress, mirror, linecolour: draw_cross(x, y, size, size, linet, linecolour),
        lambda x,y,size,linet,stress, mirror, linecolour: draw_square(x, y, size, size, random_colour(colors), linet, linecolour),
        lambda x,y,size,linet,stress, mirror, linecolour: draw_circle(x, y, (size/2), random_colour(colors), linet, linecolour),
        lambda x,y,size,linet,stress, mirror, linecolour: draw_square_eye(x, y, size, size, size*0.3, random_colour(colors), random_colour(colors), linet, linecolour),
        lambda x,y,size,linet,stress, mirror, linecolour: draw_circle_eye(x,y,size, size*0.2, random_colour(colors), random_colour(colors), linet, linecolour)
    ],
    "mouths": [
        lambda x,y,size,linet,stress, mirror, linecolour: draw_circular_mouth(x, y, (size/2), size*0.1, random_colour(colors), random_colour(colors), linet, linecolour),
        lambda x,y,size,linet,stress, mirror, linecolour: draw_squaremouth(x, y, size, size, size*0.15, random_colour(colors), random_colour(colors), linet, linecolour),
        lambda x,y,size,linet,stress,mirror, linecolour: random_image_picker(r"Assets\Mouth", x, y, int(size), int(size))
    ],
    "noses": [
        lambda x,y,size,linet,stress, mirror, linecolour: draw_nose(x,y,size/100,random_colour(colors), linet, linecolour),
        lambda x,y,size,linet,stress, mirror, linecolour: random_image_picker(r"Assets\Nose", x, y, int(size), int(size)),
        lambda x,y,size,linet,stress, mirror, linecolour: draw_square(x, y, size, size, random_colour(colors), linet, linecolour)
    ],
    "heads": [
        lambda x,y,size,linet,stress, mirror, linecolour: draw_circle(x,y,(size/2),random_colour(colors), linet, linecolour),
        lambda x,y,size,linet,stress, mirror, linecolour: draw_square(x,y, size, size, random_colour(colors), linet, linecolour)
    ],
    "ears": [
        lambda x,y,size, linet,stress, mirror, linecolour: draw_square_ear(x,y,size/100, random_colour(colors), linet, mirror, linecolour),
        lambda x,y,size,linet,stress, mirror, linecolour: draw_square(x, y, size, size, random_colour(colors), linet, linecolour)
    ],
    "hair": [
        lambda x,y,size,linet,stress, mirror, linecolour: draw_circular_hair(x,y,size, int((size-0.2*size)-((size-0.4*size)*stress)), random.uniform(size*0.2, size*0.8), linet, random_colour(colors)),
        lambda x,y,size,linet,stress, mirror, linecolour: draw_parabolic_hair(x, y, size, int((size-0.2*size)-((size-0.4*size)*stress)), random.uniform(size*0.2, size*0.8), linet, random_colour(colors)),
        lambda x,y,size, linet,stress, mirror, linecolour: draw_square_hair(x,y,size, size*0.5, int((size-0.2*size)-((size-0.4*size)*stress)), linet, linecolour)
    ],
    "random": [
        lambda x,y,size,linet,stress, mirror, linecolour: draw_eye(x, y, size, size, random_colour(colors), random_colour(colors), linet, linecolour),
        lambda x,y,size,linet,stress, mirror, linecolour: random_image_picker(r"Assets\Eyes", x, y, int(size), int(size)),
        lambda x,y,size,linet,stress, mirror, linecolour: draw_cross(x, y, size, size, linet, linecolour),
        lambda x,y,size,linet,stress, mirror, linecolour: draw_square(x, y, size, size, random_colour(colors), linet, linecolour),
        lambda x,y,size,linet,stress, mirror, linecolour: draw_circle(x, y, (size/2), random_colour(colors), linet, linecolour),
        lambda x,y,size,linet,stress, mirror, linecolour: draw_square_eye(x, y, size, size, size*0.3, random_colour(colors), random_colour(colors), linet, linecolour),
        lambda x,y,size,linet,stress, mirror, linecolour: draw_circle_eye(x,y,size, size*0.2, random_colour(colors), random_colour(colors), linet, linecolour),
        lambda x,y,size,linet,stress, mirror, linecolour: draw_circular_mouth(x, y, (size/2), size*0.1, random_colour(colors), random_colour(colors), linet, linecolour),
        lambda x,y,size,linet,stress, mirror, linecolour: draw_squaremouth(x, y, size, size, size*0.15, random_colour(colors), random_colour(colors), linet, linecolour),
        lambda x,y,size,linet,stress,mirror, linecolour: random_image_picker(r"Assets\Mouth", x, y, int(size), int(size)),
        lambda x,y,size,linet,stress,mirror, linecolour: draw_nose(x,y,size/100,random_colour(colors), linet, linecolour),
        lambda x,y,size,linet,stress,mirror, linecolour: random_image_picker(r"Assets\Nose", x, y, int(size), int(size)),
        lambda x,y,size,linet,stress,mirror, linecolour: draw_circle(x,y,(size/2),random_colour(colors), linet, linecolour),
        lambda x,y,size,linet,stress,mirror, linecolour: draw_square(x,y, size, size, random_colour(colors), linet, linecolour),
        lambda x,y,size,linet,stress,mirror, linecolour: draw_face(x,y,size),
        lambda x,y,size,linet,stress,mirror, linecolour: draw_circular_hair(x,y,size, int((size-0.2*size)-((size-0.4*size)*stress)), random.uniform(size*0.2, size*0.8), linet, linecolour),
        lambda x,y,size,linet,stress,mirror, linecolour: draw_parabolic_hair(x, y, size, int((size-0.2*size)-((size-0.4*size)*stress)), random.uniform(size*0.2, size*0.8), linet, linecolour),
        lambda x,y,size, linet,stress, mirror, linecolour: draw_square_ear(x,y,size/100, random_colour(colors), linet, mirror, linecolour),
        lambda x,y,size,linet,stress, mirror, linecolour: draw_curved_line(x, y, x+size, y, x+(size/2), y-(size/2), random_colour(colors), linet, linecolour),
        lambda x,y,size, linet,stress, mirror, linecolour: draw_square_hair(x,y,size, size*0.5, int((size-0.2*size)-((size-0.4*size)*stress)), linet, linecolour)
    ]
}

class Arstist:
    def __init__(self, width, height, seed, octaves):
        self.width = width
        self.height = height
        self.canvas = Image.new("RGBA", size=(self.width, self.height), color=(255, 255, 255, 255))
        self.draw = ImageDraw.Draw(self.canvas)
        self.noise = PerlinNoise(octaves=octaves, seed=seed)
        self.colors = list(ImageColor.colormap.keys())

    def fill_colour(self, ps, colour):
        self.draw.polygon(ps, fill=colour, outline=None)

    def natural_line(self, ix1, iy1, ix2, iy2):
        points = [(ix1, iy1)]
        dy = iy2-iy1
        dx = ix2-ix1
        segments = int(math.sqrt(((dx)**2)+((dy)**2)))
        angle = math.atan2(dy, dx)
        distortionx = random.uniform(0, 10)
        distortiony = random.uniform(0, 10)

        for p in range(segments):
            t = p/segments if segments > 0 else 1
            n_val = self.noise([p/200])
            cx = ix1 + (dx * t)
            cy = iy1 + (dy * t)
            cx += math.cos(angle + math.pi/2) * n_val * distortionx
            cy += math.sin(angle + math.pi/2) * n_val * distortiony
            points.append((cx, cy))

        self.draw.line(points, fill="black", width=5)

    def random_colour(listofcolours):
        return random.choice(listofcolours)
    
    def random_image_picker(self, folder, x, y, sizex, sizey):
        files = os.listdir(folder)
        random_file = random.choice(files)
        Img = Image.open(os.path.join(folder, random_file))
        img = Img.resize((sizex, sizey), Image.Resampling.LANCZOS)
        self.canvas.paste(img,(x-(sizex//2), y-(sizey//2)), img)

    def draw_circle(self, x, y, radius, circlecolour):
        segments = 100
        points = []


        for p in range(segments):
            t = p/segments
            n_val = self.noise([p/20]) * (radius * 0.05)
            angle = t * 2 * math.pi
            cx = x + math.cos(angle) * radius
            cy = y + math.sin(angle) * radius
            cx += math.cos(angle) * n_val
            cy += math.sin(angle) * n_val

            points.append((cx, cy))
        self.fill_colour(points, circlecolour)
        self.draw.line(points, fill="black", width=4 )

    

    

    def show(self):
        self.canvas.show()
    pass

def draw_face(x, y, size):
    z_offset = random.random()
    print(stress)

    neye_offset_x = size*0.25
    neye_offset_y = size*0.25
    nmouth_offset_y = size*0.25
    near_offset_x = size*0.4
    near_offset_y = 0
    nmouth_offset_x = 0
    nnose_offset_x = 0
    nnose_offset_y = 0
    nhair_offset_x = 0
    nhair_offset_y = size*0.25
    chaos_range = (0,0)
    numberofeyes = 2
    shit = 1
    mouths = "mouths"
    noses = "noses"
    eyes = "eyes"
    heads = "heads"
    hairs = "hair"
    ears = "ears"
    linet = (5, 6)
    numberofears = 2
    eye_size = size * 0.2
    mouth_size = size * 0.4
    nose_size = size * 0.25
    head_size = size*0.8
    hair_size = size
    ear_size = size * 0.2
    headlinecolour = "black"
    eyelinecolour = "black"
    noselinecolour = "black"
    hairlinecolour = "black"
    earlinecolour = "black"
    mouthlinecolour = "black"
    skintones = [
        "#FFF1E6",  # very light
        "#FFE0CC",
        "#FFD1A9",
        "#F1C27D",
        "#E0AC69",
        "#C68642",
        "#A66E3A",
        "#8D5524",
        "#6B3F1D",
        "#4B2E1E",  # dark
    ]
    liptones = [
        "#FFB3BA",
        "#4B2E1E",
        "#FF0000",
        "#FF69B4",
        "#FF1493",
        "#A66E3A",
        "#8D5524",
        "#6B3F1D",]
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

    if stress <= 0.1:
        skintone = random.choice(skintones)
        linecolour =  "black"
        liptone = random.choice(liptones)

        hair_list = [lambda : draw_circular_hair(x+nhair_offset_x, y+nhair_offset_y, hair_size, int((size-0.2*size)-((size-0.4*size)*stress)), random.uniform(size*0.2, size*0.8), (5,5), random.choice(hairtones)),
                     lambda : draw_parabolic_hair(x+nhair_offset_x, y+nhair_offset_y, hair_size, int((size-0.2*size)-((size-0.4*size)*stress)), random.uniform(size*0.2, size*0.8), (5,5), random.choice(hairtones))]
        hair = random.choice(hair_list)
        hair()
        draw_square_ear(x+near_offset_x, y+near_offset_y, ear_size/100, skintone, (5,5), False, linecolour)
        draw_square_ear(x-near_offset_x, y+near_offset_y, ear_size/100, skintone, (5,5), True, linecolour)
        face = [lambda : draw_circle(x, y, head_size/2, skintone, (5,5), linecolour),
                lambda : draw_square(x, y, head_size, head_size, skintone, (5,5), linecolour)]
        face = random.choice(face)
        face()
        mouth_list = [lambda : draw_circular_mouth(x+nmouth_offset_x, y+nmouth_offset_y, mouth_size/2, mouth_size*0.1, liptone, "white", (5,5), linecolour),
                      lambda : draw_squaremouth(x+nmouth_offset_x, y+nmouth_offset_y, mouth_size, mouth_size, mouth_size*0.15, liptone, "white", (5,5), linecolour)]
        mouth = random.choice(mouth_list)
        mouth()
        draw_nose(x+nnose_offset_x, y+nnose_offset_y, nose_size/100, skintone, (5,5), False, linecolour)
        draw_eye(x+neye_offset_x, y-neye_offset_y, eye_size, eye_size, "black", random.choice(iristones), (5,5), linecolour)
        draw_eye(x-neye_offset_x, y-neye_offset_y, eye_size, eye_size, "white", random.choice(iristones), (5,5), linecolour)
        pass

    if 0.1 < stress <= 0.15:
        skintone = random.choice(skintones)
        linecolour =  "black"
        liptone = random.choice(liptones)
        hair_list = [lambda : draw_circular_hair(x+nhair_offset_x, y+nhair_offset_y, hair_size, int((size-0.2*size)-((size-0.4*size)*stress)), random.uniform(size*0.2, size*0.8), (5,5), random.choice(hairtones)),
                     lambda : draw_parabolic_hair(x+nhair_offset_x, y+nhair_offset_y, hair_size, int((size-0.2*size)-((size-0.4*size)*stress)), random.uniform(size*0.2, size*0.8), (5,5), random.choice(hairtones))]
        hair = random.choice(hair_list)
        hair()
        draw_square_ear(x+near_offset_x, y+near_offset_y, ear_size/100, skintone, (5,5), False, linecolour)
        draw_square_ear(x-near_offset_x, y+near_offset_y, ear_size/100, skintone, (5,5), True, linecolour)
        face = [lambda : draw_circle(x, y, head_size/2, skintone, (5,5), linecolour),
                lambda : draw_square(x, y, head_size, head_size, skintone, (5,5), linecolour)]
        face = random.choice(face)
        face()
        mouth_list = [lambda : draw_circular_mouth(x+nmouth_offset_x, y+nmouth_offset_y, mouth_size/2, mouth_size*0.1, liptone, "white", (5,5), linecolour),
                      lambda : draw_squaremouth(x+nmouth_offset_x, y+nmouth_offset_y, mouth_size, mouth_size, mouth_size*0.15, liptone, "white", (5,5), linecolour),
                      lambda : random_image_picker(r"Assets\Mouth", x+nmouth_offset_x, y+nmouth_offset_y, int(mouth_size), int(mouth_size))]
        mouth = random.choice(mouth_list)
        mouth()
        draw_nose(x+nnose_offset_x, y+nnose_offset_y, nose_size/100, skintone, (5,5), False, linecolour)
        eye_list = [lambda : draw_eye(x+neye_offset_x, y-neye_offset_y, eye_size, eye_size, "black", random.choice(iristones), (5,5), linecolour),
                    lambda : draw_eye(x+neye_offset_x, y-neye_offset_y, eye_size, eye_size, "white", random.choice(iristones), (5,5), linecolour),
                    lambda : random_image_picker(r"Assets\Eyes", x+neye_offset_x, y-neye_offset_y, int(eye_size), int(eye_size))]
        eye_list2 = [lambda : draw_eye(x-neye_offset_x, y-neye_offset_y, eye_size, eye_size, "black", random.choice(iristones), (5,5), linecolour),
                    lambda : draw_eye(x-neye_offset_x, y-neye_offset_y, eye_size, eye_size, "white", random.choice(iristones), (5,5), linecolour),
                    lambda : random_image_picker(r"Assets\Eyes", x-neye_offset_x, y-neye_offset_y, int(eye_size), int(eye_size))]
        eye = random.choice(eye_list)
        eye2 = random.choice(eye_list2)
        eye()
        eye2()
        pass

    if 0.2 < stress <= 0.25:
        tones = skintones + liptones + hairtones + iristones
        skintone = random.choice(skintones)()
        linecolour =  "black"
        liptone = random.choice(liptones)

        hair_list = [lambda : draw_circular_hair(x+nhair_offset_x, y+nhair_offset_y, hair_size, int((size-0.2*size)-((size-0.4*size)*stress)), random.uniform(size*0.2, size*0.8), (5,5), random_colour(tones)),
                     lambda : draw_parabolic_hair(x+nhair_offset_x, y+nhair_offset_y, hair_size, int((size-0.2*size)-((size-0.4*size)*stress)), random.uniform(size*0.2, size*0.8), (5,5), random_colour(tones))]
        hair = random.choice(hair_list)
        hair()
        draw_square_ear(x+near_offset_x, y+near_offset_y, ear_size/100, random_colour(tones), (5,5), False, linecolour)
        draw_square_ear(x-near_offset_x, y+near_offset_y, ear_size/100, random_colour(tones), (5,5), True, linecolour)
        face = [lambda : draw_circle(x, y, head_size/2, skintone, (5,5), linecolour),
                lambda : draw_square(x, y, head_size, head_size, skintone, (5,5), linecolour)]
        face = random.choice(face)
        face()
        mouth_list = [lambda : draw_circular_mouth(x+nmouth_offset_x, y+nmouth_offset_y, mouth_size/2, mouth_size*0.1, random_colour(tones), random_colour(tones), (5,5), linecolour),
                      lambda : draw_squaremouth(x+nmouth_offset_x, y+nmouth_offset_y, mouth_size, mouth_size, mouth_size*0.15, random_colour(tones), random_colour(tones), (5,5), linecolour)]
        mouth = random.choice(mouth_list)
        mouth()
        draw_nose(x+nnose_offset_x, y+nnose_offset_y, nose_size/100, random_colour(tones), (5,5), False, linecolour)
        draw_eye(x+neye_offset_x, y-neye_offset_y, eye_size, eye_size, random_colour(tones), random_colour(tones), (5,5), linecolour)
        draw_eye(x-neye_offset_x, y-neye_offset_y, eye_size, eye_size, random_colour(tones), random_colour(tones), (5,5), linecolour)

    if 0.25 < stress <= 0.3:
        pass

    elif 0.3 < stress <= 0.35:
        chaos_range = (size*0.025, size*0.05)
        linet = (3, 6)

    if 0.35 < stress <= 1.0:
        chaos_range = (0,size*0.05)
        mouths = "random"
        noses = "random"
        eyes = "random"
        heads = "random"
        hairs = "random"
        ears = "random"
        linet = (1, 12)
        headlinecolour = random_colour(colors)
        eyelinecolour = random_colour(colors)
        noselinecolour = random_colour(colors)
        hairlinecolour = random_colour(colors)
        earlinecolour = random_colour(colors)
        mouthlinecolour = random_colour(colors)

    if stress > 0.15:
        mirror = False 
        hair = random.choice(features[hairs])
        hair_offset_x = (random.uniform(*chaos_range)) * random.choice([-1, 1])
        hair_offset_y = (random.uniform(*chaos_range)) * random.choice([-1, 1])
        hair((x+nhair_offset_x)+hair_offset_x, (y+nhair_offset_y)+hair_offset_y, hair_size, linet, stress, mirror, hairlinecolour)

        for i in range(numberofears):
            ear_offset_x = (random.uniform(*chaos_range) * random.choice([-1, 1]))
            ear_offset_y = (random.uniform(*chaos_range)) * random.choice([-1, 1])
            ear = random.choice(features[ears])
            ear((x+(near_offset_x*shit))+ear_offset_x, (y+near_offset_y)+ear_offset_y, ear_size, linet, stress, mirror, earlinecolour)
            shit *= -1
            if mirror:
                mirror = False
            else:
                mirror = True
        face = random.choice(features[heads])
        face(x, y, head_size, linet, stress, mirror, headlinecolour)

        mouth_offset_x = (random.uniform(*chaos_range)) * random.choice([-1, 1])
        mouth_offset_y = (random.uniform(*chaos_range)) * random.choice([-1, 1])
        mouth = random.choice(features[mouths])
        mouth((x+nmouth_offset_x)+mouth_offset_x, (y+nmouth_offset_y)+mouth_offset_y, mouth_size, linet,stress, mirror, mouthlinecolour)

        nose_offset_x = (random.uniform(*chaos_range)) * random.choice([-1, 1])
        nose_offset_y = (random.uniform(*chaos_range)) * random.choice([-1, 1])
        nose = random.choice(features[noses])
        nose((x+nnose_offset_x)+nose_offset_x, (y+nnose_offset_y)+nose_offset_y, nose_size, linet, stress, mirror, noselinecolour)

        for i in range(numberofeyes):
            eye_offset_x = (random.uniform(*chaos_range)) * random.choice([-1, 1])
            eye_offset_y = (random.uniform(*chaos_range)) * random.choice([-1, 1])
            eye = random.choice(features[eyes])
            eye((x+(neye_offset_x*shit))+eye_offset_x, (y-neye_offset_y)-eye_offset_y, eye_size, linet, stress, mirror, eyelinecolour)
            shit *= -1


edward = Arstist(1000, 1000, 42, 10)
edward.natural_line(0, 500, 200, 500)
edward.show()
input("IM NOT LEAVING SHOW TILL YOU WHIP THAT SHIT OUT NIGGA")

def draw_circle(x, y, radius, circlecolour, linet, linecolour=None):
    segments = 20
    points = []

    for p in range(segments):
        t = p/segments
        n_val = noise([p/20]) * (radius * 0.05)
        angle = t * 2 * math.pi
        cx = math.cos(angle) * radius
        cy = math.sin(angle) * radius
        cx += math.cos(angle) * n_val
        cy += math.sin(angle) * n_val

        points.append((cx, cy))
    draw_thing_from_coords(x, y, points, circlecolour, 1, 1, linet, linecolour)