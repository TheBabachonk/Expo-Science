from PIL import Image, ImageDraw
from perlin_noise import PerlinNoise
import random
import math

canvas = Image.new("RGBA", size=(1000, 1000), color=(255, 255, 255, 255))
draw = ImageDraw.Draw(canvas)
noise = PerlinNoise(octaves=10, seed=42)

def natural_line(ix1, iy1, ix2, iy2):
    points = [(ix1, iy1)]
    dy = iy2-iy1
    dx = ix2-ix1
    segments = int(math.sqrt(((dx)**2)+((dy)**2)))
    angle = math.atan2(dy, dx)
    distortionx = random.uniform(0, 10)
    distortiony = random.uniform(0, 10)

    print(distortiony, distortionx)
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

def draw_hand(x, y, scale):
    hand_points = [
        (0, 50),    # Bottom of wrist (center)
        (-50, 50),  # Bottom-left wrist
        (-70, 10),  # Thumb base
        (-100, -10),# Thumb tip
        (-60, -20), # Thumb web
        (-50, -80), # Index tip left
        (-30, -80), # Index tip right
        (-20, -30), # Web between Index/Middle
        (-15, -90), # Middle tip left
        (5, -90),   # Middle tip right
        (10, -30),  # Web between Middle/Ring
        (15, -85),  # Ring tip left
        (35, -85),  # Ring tip right
        (40, -20),  # Web between Ring/Pinky
        (50, -60),  # Pinky tip left
        (65, -60),  # Pinky tip right
        (70, 20),   # Side of palm
        (50, 50),
        (0, 50),
    ]

    prev_tx = None
    prev_ty = None

    for px, py in hand_points:
        tx = x + (px * scale)
        ty = y + (py * scale)

        if prev_tx or prev_ty is not None:
            natural_line(prev_tx, prev_ty, tx, ty)
            pass

        prev_tx = tx
        prev_ty = ty
draw_hand(500, 600, 1)
natural_line(0, 0, 500, 500)
canvas.show()