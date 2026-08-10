from PIL import Image, ImageDraw
from PIL import ImageColor
from perlin_noise import PerlinNoise
import random
import math
import os
import color
from main import get_stress

class Draw():
    def __init__(self, canvas_width, canvas_height, canvas_colour):
        self.canvas_width = canvas_width
        self.canvas_height = canvas_height
        self.canvas_colour = canvas_colour
        self.canvas = Image.new("RGBA", (canvas_width, canvas_height), canvas_colour)
        self.draw = ImageDraw.Draw(self.canvas)
        self.noise = PerlinNoise(octaves=random.randint(1, 10), seed=random.randint(0, 1000))
        self.z_offset = random.random()

    def get_stress(self, x, y):
        stress = self.noise([x/500, y/500, self.z_offset])*1.5
        return stress

    def natural_line(self, ix1, iy1, ix2, iy2, colour=None, linerange=5, angle=0, cx=None, cy=None):
        stress = self.get_stress((ix1+ix2)/2, (iy1+iy2)/2)
        points = []
        cx = (ix1 + ix2) / 2 if cx is None else cx
        cy = (iy1 + iy2) / 2 if cy is None else cy
        dy = iy2 - iy1
        dx = ix2 - ix1
        segments = int(math.sqrt(((dx)**2)+((dy)**2)))
        dangle = math.atan2(dy, dx)
        
        rad_angle = math.radians(angle)

        if stress < 0.3:
            distortionx = random.uniform(0, 10)
            distortiony = random.uniform(0, 10)
        elif 0.3 <= stress < 0.5:
            distortionx = random.uniform(20, 50)
            distortiony = random.uniform(20, 50)
        else: # 0.5 <= stress < 0.6
            distortionx = random.uniform(50, 100)
            distortiony = random.uniform(50, 100)

        for p in range(segments):
            t = p/segments if segments > 0 else 1
            n_val = self.noise([p/200])
            
            raw_x = ix1 + (dx * t)
            raw_y = iy1 + (dy * t)

            if stress > 0.6:
                s = get_stress(raw_x, raw_y)
                if s < 0.3:
                    distortionx, distortiony = random.uniform(0, 10), random.uniform(0, 10)
                elif 0.3 <= s < 0.5:
                    distortionx, distortiony = random.uniform(20, 50), random.uniform(20, 50)
                elif 0.5 <= s < 0.6:
                    distortionx, distortiony = random.uniform(50, 100), random.uniform(50, 100)
                else:
                    distortionx, distortiony = random.uniform(100, 200), random.uniform(100, 200)

            # 1. Use the helper function to rotate the point around the center
            rx, ry = rotate_line((raw_x, raw_y), angle, cx, cy)

            # 2. Calculate the perpendicular noise offset
            offset_angle = dangle + rad_angle + (math.pi / 2)
            ox = math.cos(offset_angle) * n_val * distortionx
            oy = math.sin(offset_angle) * n_val * distortiony

            # 3. Combine rotated point with noise
            fx = rx + ox
            fy = ry + oy
            
            points.append((fx, fy))

        if len(points) >= 2:
            self.draw.line(points, fill=colour, width=linerange)
    pass