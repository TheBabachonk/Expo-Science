from PIL import Image, ImageDraw
from PIL import ImageColor
from perlin_noise import PerlinNoise
import random
import math
import os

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

edward = Arstist(1000, 1000, 42, 10)
edward.draw_circle(500, 500, 50, None)
edward.show()
input("IM NOT LEAVING SHOW TILL YOU WHIP THAT SHIT OUT NIGGA")
