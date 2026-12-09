from PIL import Image, ImageDraw
from PIL import ImageColor
from perlin_noise import PerlinNoise
from PIL import ImageOps
from PIL import ImageChops
from itertools import pairwise
import numpy as np
import random
import math
import os
import color

z_offset = random.random()

def get_stress(x, y):
    stress = noise([x/100, y/100, z_offset])
    stress = stress + 0.5
    final_stress = max(0, min(1, stress))
    return final_stress

def random_colour(listofcolours):
    return random.choice(listofcolours)

canvas_width = 800
canvas_height = 600
colors = color.colors
canvas_colour = "white"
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

def draw_thing_from_coords(x, y, points, colour, scalex, scaley, linet, linecolour, mirror=False, angle=0, cx=None, cy=None, texture=None):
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


    fill_colour(coords, colour, stress, texture) 

    prev_x, prev_y = None, None
    for curr_x, curr_y in coords:
        if prev_x is not None and prev_y is not None:
            stresss = get_stress(curr_x, curr_y)
            if stresss > 0.7:
                break
            if 0.4 < stresss < 0.7 and texture == None:
                natural_line(prev_x, prev_y, curr_x, curr_y, linecolour, random.randint(*linet), 0)
                pass
            elif texture is not None:
                textured_line(prev_x, prev_y, curr_x, curr_y, texture, linecolour, random.randint(*linet), 0)

            if stresss < 0.4 and texture == None:
                draw.line([(prev_x, prev_y), (curr_x, curr_y)], fill=linecolour, width=random.randint(*linet))
                pass
            elif texture is not None:
                textured_line(prev_x, prev_y, curr_x, curr_y, texture, linecolour, random.randint(*linet), 0, stressed=False)
        prev_x = curr_x
        prev_y = curr_y

def random_image_picker(folder, x, y, sizex, sizey, angle=0, cx=None, cy=None, flip=False):
    stress = get_stress(x, y)
    files = os.listdir(folder)
    random_file = random.choice(files)
    Img = Image.open(os.path.join(folder, random_file))
    
    img = Img.resize((max(1, int(sizex)), max(1, int(sizey))), Image.Resampling.LANCZOS)
    if flip == False:
        img = img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    if angle != 0 and cx is not None:
        new_x, new_y = rotate_line((x, y), angle, cx, cy)
        
        img = img.rotate(-angle, expand=True, resample=Image.Resampling.BICUBIC)
    else:
        new_x, new_y = x, y
        img = img.rotate(-angle, expand=True, resample=Image.Resampling.BICUBIC)

    paste_x = int(new_x - img.width // 2)
    paste_y = int(new_y - img.height // 2)
    canvas.paste(img.convert("RGB"), (paste_x, paste_y), img.convert("RGBA"))

def random_texture_picker(folder):
    files = os.listdir(folder)
    random_file = random.choice(files)
    Img = Image.open(os.path.join(folder, random_file)).convert("RGBA")
    return Img

def fill_colour(points, colour, stress=0, texture=None):
    if texture is not None:
        # --- TEXTURED SCRIBBLE FILL ---
        
        # --- FIX: Extract RGB from the colour ---
        if isinstance(colour, str):
            r, g, b = ImageColor.getrgb(colour)[:3]
        else:
            r, g, b = colour[:3]
        
        # 1. Find the bounding box of the polygon so we know where to scribble
        min_x = min(p[0] for p in points)
        max_x = max(p[0] for p in points)
        min_y = min(p[1] for p in points)
        max_y = max(p[1] for p in points)
        
        # 2. Create a temporary scratchpad and a clipping mask
        # --- FIX: Use transparent target colour instead of transparent black (0,0,0,0) ---
        scratchpad = Image.new("RGBA", (canvas_width, canvas_height), (r, g, b, 0))
        mask = Image.new("L", (canvas_width, canvas_height), 0)
        
        # Draw the solid white polygon on the black mask
        ImageDraw.Draw(mask).polygon(points, fill=255)
        
        # 3. Scribble back-and-forth across the bounding box!
        # Make the brush stroke relatively thick so it fills in well
        stroke_thickness = random.randint(40, 60)
        
        # Overlap the strokes slightly so there aren't massive gaps (unless highly stressed)
        step_y = stroke_thickness * random.uniform(0.4, 0.8) 
        if stress > 0.6:
            step_y *= 1.5 # Higher stress = messier, gap-filled coloring
            
        y_curr = min_y - stroke_thickness
        direction = 1 # 1 for Left-to-Right, -1 for Right-to-Left
        pad_x = stroke_thickness * 1.5 # Pad edges so strokes don't end too early
        
        while y_curr < max_y + stroke_thickness:
            # Jitter the Y axis slightly so the zig-zags look organic
            jitter_y = random.uniform(-step_y/2, step_y/2)
            
            if direction == 1:
                ix1, iy1 = min_x - pad_x, y_curr
                ix2, iy2 = max_x + pad_x, y_curr + step_y + jitter_y
            else:
                ix1, iy1 = max_x + pad_x, y_curr
                ix2, iy2 = min_x - pad_x, y_curr + step_y + jitter_y
            
            # Draw the stroke onto the SCRATCHPAD, not the main canvas
            textured_line(ix1, iy1, ix2, iy2, texture, colour, linerange=stroke_thickness, target_canvas=scratchpad)
            
            # CROSS-HATCHING: If stress is high, occasionally scratch vertically too!
            if stress > 0.5 and random.random() > 0.7:
                rx1 = random.uniform(min_x, max_x)
                textured_line(rx1, min_y - pad_x, rx1 + random.uniform(-30, 30), max_y + pad_x, texture, colour, linerange=stroke_thickness/2, target_canvas=scratchpad)

            y_curr += step_y
            direction *= -1 # Flip direction for the next stroke
            
        # 4. Paste the scribbles onto the main canvas perfectly inside the lines
        # GET the alpha channel from the scribbles
        scratchpad_alpha = scratchpad.getchannel("A")
        
        # MULTIPLY it by the foot-shaped mask (combines them)
        final_mask = ImageChops.multiply(scratchpad_alpha, mask)
        
        # PASTE using the combined mask!
# Apply the exact combined mask back to the scratchpad
        scratchpad.putalpha(final_mask)
        
        # PROPERLY composite it onto the canvas (Standard layer blending, no holes!)
        canvas.alpha_composite(scratchpad)
        return

    # --- ORIGINAL SOLID FILL LOGIC ---
    fillcoords = []
    p = []
    segments = 10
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

    if 0.7 < stress:
        return
    
    if 0.4 < stress < 0.7:
        if len(p) > 10:
            weight = [1, 5]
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
        
def natural_line(ix1, iy1, ix2, iy2, colour=None, linerange=5, angle=0, cx=None, cy=None):
    points = []
    cx = (ix1 + ix2) / 2 if cx is None else cx
    cy = (iy1 + iy2) / 2 if cy is None else cy
    dy = iy2 - iy1
    dx = ix2 - ix1
    segments = int(math.sqrt(((dx)**2)+((dy)**2)))
    dangle = math.atan2(dy, dx)
    
    rad_angle = math.radians(angle)


    for p in range(segments+1):
        t = p/segments if segments > 0 else 1
        
        
        raw_x = ix1 + (dx * t)
        raw_y = iy1 + (dy * t)

        stress = get_stress(raw_x, raw_y)
        if stress <= 0.3:
            distortionx = 0
            distortiony = 0
        else:
            normalized_stress = (stress - 0.2) / 0.8
            
            # Change 40 to adjust your overall "Max Chaos"
            max_possible_dist = 80
            
            # stress**2 creates an exponential curve (smoother ramp up)
            distortion_strength = (normalized_stress ** 2) * max_possible_dist

        # Apply a tiny bit of random jitter so it's not a perfect math curve
            distortionx = random.uniform(distortion_strength * 0.8, distortion_strength * 1.2)
            distortiony = random.uniform(distortion_strength * 0.8, distortion_strength * 1.2)

        n_val = noise([raw_x/20, raw_y/20, z_offset])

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
        draw.line(points, fill=colour, width=linerange)


def textured_line(ix1, iy1, ix2, iy2, texture, colour=None, linerange=5, angle=0, cx=None, cy=None, stressed=True, target_canvas=None):
    cx = (ix1 + ix2) / 2 if cx is None else cx
    cy = (iy1 + iy2) / 2 if cy is None else cy
    
    # 1. Force the stamp to be a SQUARE
    stamp = texture.resize((int(linerange), int(linerange)), Image.Resampling.LANCZOS)
    
    # Fail-safe just in case None is passed
    if colour is None:
        colour = "black"
        
    if isinstance(colour, str):
        r, g, b = ImageColor.getrgb(colour)[:3]
    else:
        r, g, b = colour[:3]
        
    tex_bg = Image.new("RGBA", stamp.size, "white")
    tex_bg.paste(stamp, (0, 0), stamp if stamp.mode == "RGBA" else None)
    gray = tex_bg.convert("L")
    inv_gray = ImageOps.invert(gray) 
    inv_gray = ImageOps.autocontrast(inv_gray)

    dx = ix2 - ix1
    dy = iy2 - iy1
    line_length = math.sqrt(dx**2 + dy**2)
    
    step_size = max(1, linerange * 0.25) 
    num_stamps = int(line_length / step_size) 
    
    if num_stamps == 0 and line_length > 0:
        num_stamps = 1
        
    line_angle_degrees = math.degrees(math.atan2(dy, dx))
    offset_angle = math.atan2(dy, dx) + (math.pi / 2)
    


    colored_stamp_base = Image.new("RGBA", stamp.size, (r, g, b, 255))
    
    # --- PRE-CALCULATE BACKGROUND FILL COLOR ---
    # We use transparent (0 alpha) of the exact color we are painting with
    bg_fill = (r, g, b, 0)
    
    for i in range(int(num_stamps) + 1):
        t = i / num_stamps if num_stamps > 0 else 1
        x = ix1 + dx * t
        y = iy1 + dy * t

        stress = get_stress(x, y)
        if stressed == True:
            if stress <= 0.3:
                distortion_amp = 0
            else:
                normalized_stress = (stress - 0.2) / 0.8
                
                # Change 40 to adjust your overall "Max Chaos"
                max_possible_dist = 80
                
                # stress**2 creates an exponential curve (smoother ramp up)
                distortion_strength = (normalized_stress ** 2) * max_possible_dist

            # Apply a tiny bit of random jitter so it's not a perfect math curve
                distortion_amp = random.uniform(distortion_strength * 0.8, distortion_strength * 1.2)
        else:
            distortion_amp = 0
        
        n_val = noise([x/20, y/20, z_offset])
        
        alpha_multiplier = min(1.0, max(0.1, (n_val + 0.6))) 
        current_alpha = int(255 * alpha_multiplier)
        
        final_mask = inv_gray.point(lambda p: int(p * (current_alpha / 255.0)))
        colored_stamp = colored_stamp_base.copy()
        colored_stamp.putalpha(final_mask)
        
        # --- FIX: Pass 'fillcolor' to prevent black pixel interpolation edges! ---
        # Also using BILINEAR prevents color math "ringing" on the edges
        rotated_stamp = colored_stamp.rotate(-line_angle_degrees, resample=Image.Resampling.BILINEAR, expand=True, fillcolor=bg_fill)

        rx, ry = rotate_line((x, y), angle, cx, cy)
        ox = math.cos(offset_angle) * n_val * distortion_amp
        oy = math.sin(offset_angle) * n_val * distortion_amp

        fx = rx + ox
        fy = ry + oy
        
        target = target_canvas if target_canvas else canvas
        target.paste(rotated_stamp.convert("RGB"), (int(fx - rotated_stamp.width / 2), int(fy - rotated_stamp.height / 2)), rotated_stamp)
#redo coordinates so its more sclalbele sum coords needs to be 1
def draw_hand(x, y, scalex, scaley, handcolour, linet, mirror=False, linecolour=None, angle=0, cx=None, cy=None, texture=None):
    if cx is None or cy is None:
        cx, cy = x, y
    hand_points = [
        (0.0, 0.5), (-0.5, 0.5), (-0.7, 0.1), (-1.0, -0.1), (-0.6, -0.2), 
        (-0.5, -0.8), (-0.3, -0.8), (-0.2, -0.3), (-0.15, -0.9), (0.05, -0.9), 
        (0.1, -0.3), (0.15, -0.85), (0.35, -0.85), (0.4, -0.2), (0.5, -0.6), 
        (0.65, -0.6), (0.7, 0.2), (0.5, 0.5), (0.0, 0.5)
    ]
    
    draw_thing_from_coords(x, y, hand_points, handcolour, scalex, scaley, linet, linecolour, mirror, angle, cx, cy, texture=texture)

def draw_curved_line(ix, iy, fx, fy, control_points, curvecolour, linet, linecolour=None, angle=0, centerx=None, centery=None, texture=None):
    if centerx is None or centery is None:
        centerx = (ix + fx) / 2
        centery = (iy + fy) / 2
    points = []

    segments = 20
    current_start_x = ix
    current_start_y = iy
    
    for i in range(len(control_points)):
        current_cx, current_cy = control_points[i][0], control_points[i][1]
        
        if i < len(control_points)-1:
            next_cx, next_cy = control_points[i+1][0], control_points[i+1][1]
            current_end_x, current_end_y = (current_cx + next_cx) / 2, (current_cy + next_cy) / 2
        else:
            current_end_x, current_end_y = fx, fy

        for p in range(segments+1):
            if p == 0 and i > 0:
                continue
                
            t = p/segments
            inv_t = 1 - t

            bx = (inv_t**2 * current_start_x) + (2 * inv_t * t * current_cx) + (t**2 * current_end_x)
            by = (inv_t**2 * current_start_y) + (2 * inv_t * t * current_cy) + (t**2 * current_end_y)

            tx = 2 * (inv_t) * (current_cx - current_start_x) + 2 * t * (current_end_x - current_cx)
            ty = 2 * (inv_t) * (current_cy - current_start_y) + 2 * t * (current_end_y - current_cy)
            tangle = math.atan2(ty, tx)

            total_p = (i * segments) + p
            n_val = noise([total_p/200])

            final_x = bx + math.cos(tangle + math.pi/2) * n_val
            final_y = by + math.sin(tangle + math.pi/2) * n_val
            
            points.append((final_x, final_y))
            
        current_start_x = current_end_x
        current_start_y = current_end_y

    final_points = rotate_polygon(points, angle, centerx, centery)
    avg_x = sum(p[0] for p in final_points) / len(final_points)
    avg_y = sum(p[1] for p in final_points) / len(final_points)
    fill_colour(final_points, curvecolour, get_stress(avg_x, avg_y), texture=texture)
    for i in range(len(final_points)-1):
        if texture == None:
            natural_line(final_points[i][0], final_points[i][1], final_points[i+1][0], final_points[i+1][1], linecolour, random.randint(*linet), 0)
        else:
            textured_line(final_points[i][0], final_points[i][1], final_points[i+1][0], final_points[i+1][1], texture, linecolour, random.randint(*linet), 0)
def draw_circular_shape(x, y, rx, ry, colour=None, linet=(5,5), linecolour="black", angle=0, cx=None, cy=None, texture=None):
    if cx is None or cy is None:
        cx, cy = x, y
    segments = 20
    points = []
    for i in range(segments):
        t = i/segments
        tangle = t * 2 * math.pi
        ex = x + rx * math.cos(tangle)
        ey = y + ry * math.sin(tangle)
        points.append((ex, ey))
        pass
    final_points = rotate_polygon(points, angle, cx, cy)
    fill_colour(final_points, colour, get_stress(x,y), texture=texture)
    for i in range(len(final_points)-1):
        if texture == None:
            natural_line(final_points[i][0], final_points[i][1], final_points[i+1][0], final_points[i+1][1], linecolour, random.randint(*linet), 0)
        else:
            textured_line(final_points[i][0], final_points[i][1], final_points[i+1][0], final_points[i+1][1], texture, linecolour, random.randint(*linet), 0)

def draw_eye(x, y, height, width, irirs_h, iris_w, eyec, irisc, linet, linecolour=None, angle=0, cx=None, cy=None, texture=None):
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
    draw_curved_line(eix, y, efx, y, [(x, ecy1)], eyec, linet, linecolour, angle, cx, cy, texture)
    draw_curved_line(eix, y, efx, y, [(x, ecy2)], eyec, linet, linecolour, angle, cx, cy, texture)
    draw_circular_shape(x,y, irirs_h, iris_w, irisc, linet, linecolour, angle, cx, cy, texture)

def draw_square(x,y,width, height, squarecolour, linet, linecolour=None, angle=0, cx=None, cy=None, texture=None, perspective=False, vx=None, vy=None, quad_points=None):
    if cx is None and cy is None:
        cx, cy = x, y
    if perspective and quad_points is not None:
        canvas_points = []
        for X, Y, Z in quad_points:
            if Z == 0:
                continue

            screen_x = vx + (X / Z)
            screen_y = vy + (Y / Z)
            canvas_points.append((screen_x, screen_y))
        avg_x = sum(p[0] for p in canvas_points) / 4
        avg_y = sum(p[1] for p in canvas_points) / 4
        fill_colour(canvas_points, squarecolour, get_stress(avg_x, avg_y), texture=texture)

        for i in range(4):
            p1 = canvas_points[i]
            p2 = canvas_points[(i + 1) % 4]
            
            if texture is None:
                natural_line(p1[0], p1[1], p2[0], p2[1], linecolour, random.randint(*linet), 0)
            else:
                textured_line(p1[0], p1[1], p2[0], p2[1], texture, linecolour, random.randint(*linet), 0)
        pass
    else:
        stress = get_stress(x, y)
        if stress < 0.5:
            half_w = width / 2
            half_h = height / 2
        else:
            half_w = (width / 2) * 1#random.uniform(0.5, 1.5)
            half_h = (height / 2) * 1#random.uniform(0.5, 1.5)
        x1 = x - half_w
        x2 = x + half_w
        y1_l = y - half_h
        y2_l = y + half_h
        y1_r = y - (half_h)
        y2_r = y + (half_h)
        points = [(x1, y1_l), (x2, y1_r), (x2, y2_r), (x1, y2_l)]
        final_points = rotate_polygon(points, angle, cx, cy)

        fill_colour(final_points, squarecolour, stress, texture=texture)
        if texture is None:
            natural_line(final_points[0][0], final_points[0][1], final_points[1][0], (final_points[1][1]), linecolour, random.randint(*linet), 0)
            natural_line(final_points[1][0], (final_points[1][1]), final_points[2][0], (final_points[2][1]), linecolour, random.randint(*linet), 0)
            natural_line(final_points[2][0], (final_points[2][1]), final_points[3][0], final_points[3][1], linecolour, random.randint(*linet), 0)
            natural_line(final_points[3][0], final_points[3][1], final_points[0][0], final_points[0][1], linecolour, random.randint(*linet), 0)
        else:
            textured_line(final_points[0][0], final_points[0][1], final_points[1][0], (final_points[1][1]), texture, linecolour, random.randint(*linet), 0)
            textured_line(final_points[1][0], (final_points[1][1]), final_points[2][0], (final_points[2][1]), texture, linecolour, random.randint(*linet), 0)
            textured_line(final_points[2][0], (final_points[2][1]), final_points[3][0], (final_points[3][1]), texture, linecolour, random.randint(*linet), 0)
            textured_line(final_points[3][0], (final_points[3][1]), final_points[0][0], final_points[0][1], texture, linecolour, random.randint(*linet), 0)

def draw_cross(x, y, width, height, linet, linecolour=None, angle=0, cx=None, cy=None, texture=None):
    half_w = width / 2
    half_h = height / 2

    x1, y1 = x - half_w, y - half_h
    x2, y2 = x + half_w, y + half_h
    
    x3, y3 = x + half_w, y - half_h
    x4, y4 = x - half_w, y + half_h

    if texture is None:
        natural_line(x1, y1, x2, y2, linecolour, random.randint(*linet), angle)
        natural_line(x3, y3, x4, y4, linecolour, random.randint(*linet), angle)
    else:
        textured_line(x1, y1, x2, y2, texture, linecolour, random.randint(*linet), angle)
        textured_line(x3, y3, x4, y4, texture, linecolour, random.randint(*linet), angle)

def draw_squaremouth(x, y, lw, lh, lt, lipc, teethc, linet, linecolour=None, angle=0, cx=None, cy=None, texture=None):
    innerlipw = lw-lt
    innerliph = lh-lt
    teethlinex1 = x-(innerlipw/2)
    teethlinex2 = x+(innerlipw/2)
    teethliney1 = y-(innerliph/2)
    teethliney2 = y+(innerliph/2)
    teethlinex = teethlinex2-teethlinex1
    numberofteeth = random.randint(4, 8)
    if texture == None:
        draw_square(x, y, lw, lh, lipc, linet, linecolour, angle, cx, cy)
        draw_square(x, y, innerlipw, innerliph, teethc, linet, linecolour, angle, cx, cy)
    else:
        draw_square(x, y, lw, lh, lipc, linet, linecolour, angle, cx, cy, texture)
        draw_square(x, y, innerlipw, innerliph, teethc, linet, linecolour, angle, cx, cy, texture)
    teeth_line_coords1 = rotate_line((teethlinex1, y), angle, cx, cy)
    teeth_line_coords2 = rotate_line((teethlinex2, y), angle, cx, cy)
    if texture == None:
        natural_line(teeth_line_coords1[0], teeth_line_coords1[1], teeth_line_coords2[0], teeth_line_coords2[1], linecolour, random.randint(*linet), 0)
    else:
        textured_line(teeth_line_coords1[0], teeth_line_coords1[1], teeth_line_coords2[0], teeth_line_coords2[1], texture, linecolour, random.randint(*linet), 0)

    for n in range(numberofteeth):
        tx = (n*(teethlinex/numberofteeth))+teethlinex1
        v_top = rotate_line((tx, teethliney1), angle, cx, cy)
        v_bottom = rotate_line((tx, teethliney2), angle, cx, cy)
        if texture == None:
            natural_line(v_top[0],v_top[1], v_bottom[0], v_bottom[1], linecolour, random.randint(*linet), 0)
        else:
            textured_line(v_top[0],v_top[1], v_bottom[0], v_bottom[1], texture, linecolour, random.randint(*linet), 0)

def draw_nose(x, y, scalex, scaley, nose_colour, linet, mirror=False, linecolour=None, angle=0, cx=None, cy=None, texture=None):
    nose_points = [(0.25, -0.5), (0.375, -0.25), (0.5, 0), (0.5, 0.25), (0.25, 0.5), (-0.25, 0.5), (-0.5, 0.25), (-0.5, 0), (-0.375, -0.25), (-0.25, -0.5)]
    
    draw_thing_from_coords(x, y, nose_points, nose_colour, scalex, scaley, linet, linecolour, mirror, angle, cx, cy, texture)

def draw_circular_mouth(x,y,radiusx, radiusy, nt, lipt, lipc, teethc, linet, linecolour=None, angle=0, cx=None, cy=None, texture=None):
    if cx is None or cy is None:
        cx, cy = x, y
    teeth_radiusx = radiusx - lipt
    teeth_radiusy = radiusy - lipt
    tlinex1 = x + teeth_radiusx
    tlinex2 = x - teeth_radiusx
    if texture == None:
        draw_circular_shape(x, y, radiusx, radiusy, lipc, linet, linecolour, angle, cx, cy)
        draw_circular_shape(x, y, teeth_radiusx, teeth_radiusy, teethc, linet, linecolour, angle, cx, cy)
    else:
        draw_circular_shape(x, y, radiusx, radiusy, lipc, linet, linecolour, angle, cx, cy, texture)
        draw_circular_shape(x, y, teeth_radiusx, teeth_radiusy, teethc, linet, linecolour, angle, cx, cy, texture)
    teeth_line_coords1 = rotate_line((tlinex1, y), angle, cx, cy)
    teeth_line_coords2 = rotate_line((tlinex2, y), angle, cx, cy)
    if texture == None:
        natural_line(teeth_line_coords1[0], teeth_line_coords1[1], teeth_line_coords2[0], teeth_line_coords2[1], linecolour, random.randint(*linet), 0)
    else:
        textured_line(teeth_line_coords1[0], teeth_line_coords1[1], teeth_line_coords2[0], teeth_line_coords2[1], texture, linecolour, random.randint(*linet), 0)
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
        if texture == None:
            natural_line(final_x1, final_y1, final_x2, final_y2, linecolour, random.randint(*linet), 0)
        else:
            textured_line(final_x1, final_y1, final_x2, final_y2, texture, linecolour, random.randint(*linet), 0)
        pass
    pass

def draw_square_ear(x, y, scalex, scaley, earcolour, linet, mirror=False, linecolour=None, angle=0, cx=None, cy=None, texture=None):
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


    fill_colour(c_points, earcolour, texture=texture)

    if texture == None:
        natural_line(points[0][0], points[0][1], points[1][0], points[1][1], linecolour, random.randint(*linet), 0)
        natural_line(points[1][0], points[1][1], points[2][0], points[2][1], linecolour, random.randint(*linet), 0)
        natural_line(points[2][0], points[2][1], points[3][0], points[3][1], linecolour, random.randint(*linet), 0)
        natural_line(points[3][0], points[3][1], points[4][0], points[4][1], linecolour, random.randint(*linet), 0)
        natural_line(points[4][0], points[4][1], points[5][0], points[5][1], linecolour, random.randint(*linet), 0)
        natural_line(points[5][0], points[5][1], points[6][0], points[6][1], linecolour, random.randint(*linet), 0)
        natural_line(points[6][0], points[6][1], points[7][0], points[7][1], linecolour, random.randint(*linet), 0)
    else:
        textured_line(points[0][0], points[0][1], points[1][0], points[1][1], texture, linecolour, random.randint(*linet), 0)
        textured_line(points[1][0], points[1][1], points[2][0], points[2][1], texture, linecolour, random.randint(*linet), 0)
        textured_line(points[2][0], points[2][1], points[3][0],	points[3][1], texture, linecolour, random.randint(*linet), 0)
        textured_line(points[3][0],	points[3][1], points[4][0],	points[4][1], texture, linecolour, random.randint(*linet), 0)
        textured_line(points[4][0],	points[4][1], points[5][0],	points[5][1], texture, linecolour, random.randint(*linet), 0)
        textured_line(points[5][0],	points[5][1], points[6][0],	points[6][1], texture, linecolour, random.randint(*linet), 0)
        textured_line(points[6][0],	points[6][1], points[7][0],	points[7][1], texture, linecolour, random.randint(*linet), 0)

def draw_square_eye(x, y, height, width, iris_h, iris_w, irisc, eyec, linet, linecolour=None, angle=0, cx=None, cy=None, texture=None):
    if cx is None or cy is None:
        cx, cy = x, y
    if texture == None:
        draw_square(x, y, width, height, eyec, linet, linecolour, angle, cx, cy)
        draw_square(x, y, iris_w, iris_h, irisc, linet, linecolour, angle, cx, cy)
    else:
        draw_square(x, y, width, height, eyec, linet, linecolour, angle, cx, cy)
        draw_square(x, y, iris_w, iris_h, irisc, linet, linecolour, angle, cx, cy)

def draw_circle_eye(x, y, sizex, sizey, iris_h, iris_w, irisc, eyec, linet, linecolour=None, angle=0, cx=None, cy=None, texture=None):
    if cx is None or cy is None:
        cx, cy = x, y
    if texture == None:
        draw_circular_shape(x, y, sizex/2, sizey/2, eyec, linet, linecolour, angle, cx, cy)
        draw_circular_shape(x, y, iris_w, iris_h, irisc, linet, linecolour, angle, cx, cy)
    else:
        draw_circular_shape(x, y, sizex/2, sizey/2, eyec, linet, linecolour, angle, cx, cy)
        draw_circular_shape(x, y, iris_w, iris_h, irisc, linet, linecolour, angle, cx, cy)

def draw_parabolic_hair(x,y,sizex,sizey,hairdensity,hairlength, linet, linecolour=None, angle=0, cx=None, cy=None, texture=None):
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
        if texture == None:
            natural_line(h_top[0], h_top[1], h_bottom[0], h_bottom[1], linecolour, random.randint(*linet), 0)
        else:
            textured_line(h_top[0], h_top[1], h_bottom[0], h_bottom[1], texture, linecolour, random.randint(*linet), 0)
        pass
    pass

def draw_circular_hair(x,y,rx, ry,hairdensity,hairlength,linet, linecolour=None, angle=0, cx=None, cy=None, texture=None):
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
        if texture == None:
            natural_line(h_top[0], h_top[1], h_bottom[0], h_bottom[1], linecolour, random.randint(*linet), 0)
        else:
            textured_line(h_top[0], h_top[1], h_bottom[0], h_bottom[1], texture, linecolour, random.randint(*linet), 0)
        pass
    pass

def draw_square_hair(x, y, sizex, sizey, hairlength, hairdensity, linet, linecolour=None, angle=0, cx=None, cy=None, texture=None):
    segments = sizex/hairdensity
    for i in range(hairdensity):
        hx = x - (sizex/2) + (i*segments)
        hy = y - (sizey/2)
        h_top = rotate_line((hx, hy), angle, cx, cy)
        h_bottom = rotate_line((hx, hy-hairlength), angle, cx, cy)
        if texture == None:
            natural_line(h_top[0], h_top[1], h_bottom[0], h_bottom[1], linecolour, random.randint(*linet), 0)
        else:
            textured_line(h_top[0], h_top[1], h_bottom[0], h_bottom[1], texture, linecolour, random.randint(*linet), 0)
    pass

def offset(size, range):
    direction = random.choice([-1, 1])
    return random.uniform(*range) * size * direction

def smile(x, y, sizex, sizey, lipt, nt, lipc, teethc, linet, linecolour="black", angle=0, cx=None, cy=None, texture=None):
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

    if texture == None:
        draw_curved_line(l_corner[0], l_corner[1], r_corner[0], r_corner[1], [top_lip_ctrl], lipc, linet, linecolour, 0, cx, cy)
        draw_curved_line(l_corner[0], l_corner[1], r_corner[0], r_corner[1], [bot_lip_ctrl], lipc, linet, linecolour, 0, cx, cy)
    else:
        draw_curved_line(l_corner[0], l_corner[1], r_corner[0], r_corner[1], [top_lip_ctrl], lipc, linet, linecolour, 0, cx, cy, texture)
        draw_curved_line(l_corner[0], l_corner[1], r_corner[0], r_corner[1], [bot_lip_ctrl], lipc, linet, linecolour, 0, cx, cy, texture)

    l_inner = rotate_line((x - mx, y), angle, cx, cy)
    r_inner = rotate_line((x + mx, y), angle, cx, cy)
    
    top_teeth_ctrl = rotate_line((x, y - (my * 0.2)), angle, cx, cy)
    bot_teeth_ctrl = rotate_line((x, y + (my * 1.5)), angle, cx, cy)

    if texture == None:
        draw_curved_line(l_inner[0], l_inner[1], r_inner[0], r_inner[1], [top_teeth_ctrl], teethc, linet, linecolour, 0, cx, cy)
        draw_curved_line(l_inner[0], l_inner[1], r_inner[0], r_inner[1], [bot_teeth_ctrl], teethc, linet, linecolour, 0, cx, cy)
    else:
        draw_curved_line(l_inner[0], l_inner[1], r_inner[0], r_inner[1], [top_teeth_ctrl], teethc, linet, linecolour, 0, cx, cy, texture)
        draw_curved_line(l_inner[0], l_inner[1], r_inner[0], r_inner[1], [bot_teeth_ctrl], teethc, linet, linecolour, 0, cx, cy, texture)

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

        if texture == None:
            natural_line(s_top[0], s_top[1], s_bottom[0], s_bottom[1], linecolour, random.randint(*linet), 0)
        else:
            textured_line(s_top[0], s_top[1], s_bottom[0], s_bottom[1], texture, linecolour, random.randint(*linet), 0)

def open_mouth(x, y, sizex, sizey, lipt, lipc, teethc, linet, nteeth, linecolour=None, angle=0, cx=None, cy=None, texture=None):
    if cx is None or cy is None:
        cx, cy = x, y
        
    innerlipw = sizex - lipt
    innerliph = sizey - lipt
    teethlinex1 = x - (innerlipw / 2)
    
    teethlinex = innerlipw
    
    # Draw the main mouth and inner darkness/teeth background
    if texture is None:
        draw_square(x, y, sizex, sizey, lipc, linet, linecolour, angle, cx, cy)
        draw_square(x, y, innerlipw, innerliph, "black", linet, linecolour, angle, cx, cy)
    else:
        draw_square(x, y, sizex, sizey, lipc, linet, linecolour, angle, cx, cy, texture=texture)
        draw_square(x, y, innerlipw, innerliph, "black", linet, linecolour, angle, cx, cy, texture=texture)


    for i in range(nteeth):
        tx1 = (i * (teethlinex / nteeth)) + teethlinex1
        tx2 = ((i + 1) * (teethlinex / nteeth)) + teethlinex1
        
        ty_top = y - (innerliph / 2)
        ty_bottom = y + (innerliph / 2)
        
        ctx = (tx1 + tx2) / 2
        cty_top = y + (innerliph * random.uniform(0.01, 0.4))
        cty_bottom = y - (innerliph * random.uniform(0.01, 0.4))
        
        lcorner_top = rotate_line((tx1, ty_top), angle, cx, cy)
        rcorner_top = rotate_line((tx2, ty_top), angle, cx, cy)
        center_top = rotate_line((ctx, cty_top), angle, cx, cy)
        if texture == None:
            draw_curved_line(lcorner_top[0], lcorner_top[1], rcorner_top[0], rcorner_top[1], 
                             [center_top], teethc, linet, linecolour, 0, cx, cy)
        else:
            draw_curved_line(lcorner_top[0], lcorner_top[1], rcorner_top[0], rcorner_top[1], 
                             [center_top], teethc, linet, linecolour, 0, cx, cy, texture)

        lcorner_bottom = rotate_line((tx1, ty_bottom), angle, cx, cy)
        rcorner_bottom = rotate_line((tx2, ty_bottom), angle, cx, cy)
        center_bottom = rotate_line((ctx, cty_bottom), angle, cx, cy)
        if texture == None:
            draw_curved_line(lcorner_bottom[0], lcorner_bottom[1], rcorner_bottom[0], rcorner_bottom[1], 
                             [center_bottom], teethc, linet, linecolour, 0, cx, cy)
        else:
            draw_curved_line(lcorner_bottom[0], lcorner_bottom[1], rcorner_bottom[0], rcorner_bottom[1], 
                             [center_bottom], teethc, linet, linecolour, 0, cx, cy, texture)

def open_circular_mouth(x, y, radiusx, radiusy, lipt, lipc, teethc, linet, nteeth, linecolour=None, angle=0, cx=None, cy=None, texture=None):
    if cx is None or cy is None:
        cx, cy = x, y

    teeth_radiusx = radiusx - lipt
    teeth_radiusy = radiusy - lipt
    draw_circular_shape(x, y, radiusx, radiusy, lipc, linet, linecolour, angle, cx, cy, texture)
    draw_circular_shape(x, y, teeth_radiusx, teeth_radiusy, "black", linet, linecolour, angle, cx, cy, texture)
    points = []
    for i in range(1000):
        t = i/1000
        tangle = t * 2 * math.pi
        ex = x + teeth_radiusx * math.cos(tangle)
        ey = y + teeth_radiusy * math.sin(tangle)
        points.append((ex, ey))

    gap = round(1000/(nteeth+1))
    teethcoords = []
    teethcoords.append(points[0])
    n=0
    for i in points:
        if n == gap:
            teethcoords.append(i)
            n = 0
        else:
            n += 1

    for point, nextpoint in pairwise(teethcoords):

        midpoint_x, midpoint_y = ((point[0] + nextpoint[0])/2), ((point[1] + nextpoint[1])/2)

        ctx = midpoint_x + (x - midpoint_x) * random.uniform(0.1, 0.8)
        cty = midpoint_y + (y - midpoint_y) * random.uniform(0.1, 0.8)

        draw_curved_line(point[0], point[1], nextpoint[0], nextpoint[1], [(ctx, cty)], teethc, linet, linecolour, angle, cx, cy, texture)

def draw_face(x,y, sx, sy, angle, cx=None, cy=None, skintone=None, texture=None):
    if cx is None or cy is None:
        cx, cy = x, y
    stress = get_stress(x,y)
    print(stress)

    eyex = x + (sx*0.25)
    eyey = y - (sy*0.25)

    linet_m = ((sx+sy)/2)/240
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
    if texture == None:
        linet = (max(1, int(5 * linet_m)), max(1, int(5 * linet_m)))
    else:
        linet = (max(1, int(5* linet_m)), max(1, int(10* linet_m)))
    linecolour = "black"
    skintone_options = [random_colour(skintones)] if skintone is None else [skintone]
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

    faces = [lambda x, y, sizex, sizey, angle: draw_square(x+offset(sizex, offset_range), y+offset(sizey, offset_range), sizex, sizey, random.choice(skintone_options), linet, linecolour, angle, cx, cy, texture),
                lambda x, y, sizex, sizey, angle: draw_circular_shape(x+offset(sizex, offset_range), y+offset(sizey, offset_range), sizex/2, sizey/2, random.choice(skintone_options), linet, linecolour, angle, cx, cy, texture),]

    mouths = [lambda x, y, sizex, sizey, angle: draw_circular_mouth(x+offset(sizex, offset_range), y+offset(sizey, offset_range), sizex/2, sizey/2, random.randint(4, 10), ((sizex+sizey)/2)*random.uniform(0.01, 0.8), random.choice(liptone_options), random.choice(teethtones_options), linet, linecolour, angle, cx, cy, texture),
                lambda x, y, sizex, sizey, angle: draw_squaremouth(x+offset(sizex, offset_range), y+offset(sizey, offset_range), sizex, sizey, ((sizex+sizey)/2)*random.uniform(0.1, 0.8), random.choice(liptone_options), random.choice(teethtones_options), linet, linecolour, angle, cx, cy, texture),
                lambda x,y,sizex,sizey,angle: smile(x+offset(sizex, offset_range), y+offset(sizey, offset_range), sizex, sizey, ((sizex+sizey)/2)*random.uniform(0.01, 0.1), random.randint(4, 10), random.choice(liptone_options), random.choice(teethtones_options), linet, linecolour, angle, cx, cy, texture),
                lambda x,y,sizex,sizey,angle: open_mouth(x+offset(sizex, offset_range), y+offset(sizey, offset_range), sizex, sizey, ((sizex+sizey)/2)*random.uniform(0.1, 0.8), random.choice(liptone_options), random.choice(teethtones_options), linet, random.randint(4, 10), linecolour, angle, cx, cy, texture),
                lambda x,y,sizex,sizey,angle: open_circular_mouth(x+offset(sizex, offset_range), y+offset(sizey, offset_range), sizex/2, sizey/2, ((sizex+sizey)/2)*random.uniform(0.01, 0.8),  random.choice(liptone_options), random.choice(teethtones_options), linet, random.randint(20, 80), linecolour, angle, cx, cy, texture)]
    noses = [lambda x, y, sizex, sizey, angle: draw_nose(x+offset(sizex, offset_range), y+offset(sizey, offset_range), sizex, sizey, random.choice(skintone_options), linet, False, "black", angle, cx, cy, texture),]
    eyes = [lambda x, y, sizex, sizey, angle: draw_eye(x+offset(sizex, offset_range), y+offset(sizey, offset_range), sizex, sizey, sizey*random.uniform(0.1, 0.3), sizey*random.uniform(0.1, 0.3), random.choice(scleratone_options), random.choice(iristone_options), linet, linecolour, angle, cx, cy, texture),]

    ears = [lambda x, y, mirror, sizex, sizey, angle: draw_square_ear(x+offset(sizex, offset_range), y+offset(sizey, offset_range), sizex, sizey, random.choice(skintone_options), linet, mirror, linecolour, angle, cx, cy, texture),]

    hairs = [("Drawn", lambda x,y, sizex, sizey, angle: draw_parabolic_hair(x+offset(sizex, offset_range), y+offset(sizey, offset_range), sizex/2, sizey/2, random.randint(20, 100), random.uniform(head_size_y*0.25, head_size_y*0.75), linet, random.choice(hairtone_options), angle, cx, cy, texture)),
                ("Drawn", lambda x, y, sizex, sizey, angle: draw_circular_hair(x+offset(sizex, offset_range), y+offset(sizey, offset_range), sizex/2, sizey/2, random.randint(20, 100), random.uniform(head_size_y*0.25, head_size_y*0.75), linet, random.choice(hairtone_options), angle, cx, cy, texture)),
                ("Drawn", lambda x, y, sizex, sizey, angle: draw_square_hair(x+offset(sizex, offset_range), y+offset(sizey, offset_range), sizex*0.25, sizey/2, random.uniform(head_size_y*0.25, head_size_y*0.75), random.randint(20, 100), linet, random.choice(hairtone_options), angle, cx, cy, texture)),
                ("Drawn", lambda x, y, sizex, sizey, angle: draw_square_hair(x+offset(sizex, offset_range), y+offset(sizey, offset_range), sizex, sizey*0.25, random.uniform(head_size_y*0.25, head_size_y*0.75), random.randint(20, 100), linet, random.choice(hairtone_options), angle, cx, cy, texture))]



    if stress < 0.3:
        pass

    if 0.3 < stress:
        if texture == None:
            linet = (max(1, int(5 * linet_m)), max(1, int(5 * linet_m)))
        else:
            linet = (max(1, int(10 * linet_m)), max(1, int(10 * linet_m)))
        mouths.append(lambda x,y,sizex,sizey, angle: random_image_picker(r"Assets\Bodyparts\Mouth", x+offset(sizex, offset_range), y+offset(sizey, offset_range), sizex, sizey, angle, cx, cy))
        noses.append(lambda x, y, sizex, sizey, angle: random_image_picker(r"Assets\Bodyparts\Nose", x+offset(sizex, offset_range), y+offset(sizey, offset_range), sizex, sizey, angle, cx, cy))
        eyes.append(lambda x, y, sizex, sizey, angle: random_image_picker(r"Assets\Bodyparts\Eyes", x+offset(sizex, offset_range), y+offset(sizey, offset_range), sizex, sizey, angle, cx, cy))
        ears.append(lambda x, y, mirror, sizex, sizey, angle: random_image_picker(r"Assets\Bodyparts\Ears", x+offset(sizex, offset_range), y+offset(sizey, offset_range), sizex, sizey, angle, cx, cy, flip=mirror))
        hairs.append(("Image",lambda x, y, sizex, sizey, angle: random_image_picker(r"Assets\Bodyparts\Hairs", x+offset(sizex, offset_range), y+offset(sizey, offset_range), sizex, sizey, angle, cx, cy)))

    if 0.4 < stress:
        skintone_options.append(random_colour(fucked_skin))
        liptone_options.append(random_colour(fucked_liptones))
        teethtones_options.append(random_colour(fucked_teethtones))
        hairtone_options.append(random_colour(fucked_hairtones))
        scleratone_options.append(random_colour(fucked_scleratones))
        iristone_options.append(random_colour(fucked_iristones))

    if 0.6 < stress:
        if texture == None:
            linet = (max(1, int(5 * linet_m)), max(1, int(5 * linet_m)))
        else:
            linet = (max(1, int(10 * linet_m)), max(1, int(10 * linet_m)))
        skintone_options.remove(skintone_options[0])
        liptone_options.remove(liptone_options[0])
        teethtones_options.remove(teethtones_options[0])
        hairtone_options.remove(hairtone_options[0])
        scleratone_options.remove(scleratone_options[0])
        iristone_options.remove(iristone_options[0])
        offset_range = (0.05, 0.2)

    if 0.8 < stress:
        if texture == None:
            linet = (max(1, int(5 * linet_m)), max(1, int(5 * linet_m)))
        else:
            linet = (max(1, int(10 * linet_m)), max(1, int(10 * linet_m)))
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

    hair_type, hair = random.choice(hairs)
    if hair_type == "Drawn":
        hair(x, y, head_size_x, head_size_y, angle)
    face = random.choice(faces)
    face(x,y, head_size_x, head_size_y, angle)
    mouth = random.choice(mouths)
    mouth(x, (y+(head_size_y/2)), (head_size_x)*random.uniform(0.3, 0.9), head_size_y*random.uniform(0.25, 0.5), angle)
    nose = random.choice(noses)
    nose(x, (y+(head_size_y/2)*0.25), head_size_x*random.uniform(0.1, 0.4), head_size_y*random.uniform(0.1, 0.4), angle)
    if hair_type == "Image":
        hair(x, y - (head_size_y/4), head_size_x*1.3, head_size_y, angle)
    eye = random.choice(eyes)
    eye(eyex, eyey, head_size_y*random.uniform(0.15, 0.3), head_size_x*random.uniform(0.15, 0.3), angle)
    eye(2*x - eyex, eyey, head_size_y*random.uniform(0.15, 0.3), head_size_x*random.uniform(0.15, 0.3), angle)
    ear = random.choice(ears)
    ear((x + (head_size_x/2)+(ear_size_x/2)), y, False, ear_size_x, ear_size_y, angle)
    ear((x - (head_size_x/2)-(ear_size_x/2)), y, True, ear_size_x, ear_size_y, angle)
    pass

def draw_foot(x, y, scalex, scaley, footcolour, linet, mirror=False, linecolour=None, angle=0, cx=None, cy=None, texture=None):
    foot_points = [(0.0, 0.9),(-0.2, 0.7), (-0.15, 0.3), (-0.4, -0.1),     # Inner ball of the foot
        (-0.45, -0.3),    
        (-0.55, -0.65),   # Big toe tip (inner edge)
        (-0.45, -0.75),   # Big toe tip (top)
        (-0.3, -0.4),     # Base groove between big toe & 2nd toe
        (-0.2, -0.65),    # 2nd toe tip
        (-0.1, -0.4),     # Base groove between 2nd & 3rd toe
        (0.0, -0.6),      # 3rd toe tip
        (0.05, -0.4),     # Base groove between 3rd & 4th toe
        (0.15, -0.55),    # 4th toe tip
        (0.2, -0.4),      # Base groove between 4th & pinky toe
        (0.3, -0.5),      # Pinky toe tip
        (0.35, -0.4),     # Base of pinky toe (outer side)
        (0.35, -0.3),     # Outer ball of the foot
        (0.3, 0.2),       # Outer mid-foot (flatter side)
        (0.25, 0.7),      # Outer heel
        (0.0, 0.9) ]
    draw_thing_from_coords(x, y, foot_points, footcolour, scalex, scaley, linet, linecolour, mirror, angle, cx, cy, texture)
    pass

def draw_body(x, y, sizex, sizey, texture=None):
    poses ={ "T_POSE": {
        "Body": 0,
        "Neck": 0,
        "Head" : 0,
        "Left_forearm": 0,
        "Left_arm": 0,
        "Right_forearm": 0,
        "Right_arm": 0,
        "Right_thigh": 0,
        "Left_thigh": 0,
        "Right_calf": 0,
        "Left_calf": 0,
        "Left_Hand": -90,
        "Right_Hand": 90,
        "Left_Foot": 180,
        "Right_Foot": 180,
    },
    "Kneeling_Prayer" : {
        "Body": 0,
        "Neck": 0,
        "Head" : 20,          
        "Left_forearm": 315, 
        "Left_arm": 45,      
        "Right_forearm": 45, 
        "Right_arm": 315,    
        "Left_Hand": 0, 
        "Right_Hand": 0,   
        "Right_thigh": 0,     
        "Left_thigh": 0,      
        "Right_calf": 270,  
        "Left_calf": 270 ,     
        "Left_Foot": -90,    
        "Right_Foot": 90,    
    }
    }
    
    pose = random.choice(list(poses.keys()))
    pose_data = poses[pose]
    print(f"Pose: {pose}")
    
    skintones = color.skintones
    skintone = random_colour(skintones)

    bodies = [lambda x, y, sizex, sizey, angle: draw_square(x, y, sizex*0.5, sizey*0.75, skintone, (5,5), "black", angle, x, y, texture),
              lambda x, y, sizex, sizey, angle: draw_circular_shape(x, y, sizex*0.25, sizey*0.375, skintone, (5,5), "black", angle, x, y, texture)]
    
    forearms = [("Line", lambda x, y, sizex, sizey, angle, px, py: natural_line(x, y, x+(sizey), y, skintone, 5, angle, px, py)),
                ("Square", lambda x, y, sizex, sizey, angle, px, py: draw_square(x+(sizex/2), y, sizex, sizey, skintone, (5,5), "black", angle, px, py, texture))]

    arms = [("Line", lambda x, y, sizex, sizey, angle, px, py: natural_line(x, y, x+(sizey), y, skintone, 5, angle, px, py)),
            ("Square", lambda x, y, sizex, sizey, angle, px, py: draw_square(x+(sizex/2), y, sizex, sizey, skintone, (5,5), "black", angle, px, py, texture))]

    necks = [lambda x, y, sizex, sizey, angle: natural_line(x, y, x, y-(sizey), skintone, 5, angle, x, y)]

    heads = [lambda x, y, sizex, sizey, angle: draw_face(x, y-(sizey/2), sizex, sizey, angle, x, y-(sizey), skintone, texture)]

    hands = [lambda x,y,sizex,sizey,angle, mirror : draw_hand(x, y, sizex, sizey, skintone, (5,5), mirror, "black", angle, x, y, texture)]

    thighs = [("Line", lambda x, y, sizex, sizey, angle, px, py: natural_line(x, y, x, y+(sizey), skintone, 5, angle, px, py)),
              ("Square", lambda x, y, sizex, sizey, angle, px, py: draw_square(x, y+(sizey/2), sizex, sizey, skintone, (5,5), "black", angle, px, py, texture))]
    
    calfs = [("Line", lambda x, y, sizex, sizey, angle, px, py: natural_line(x, y, x, y+(sizey), skintone, 5, angle, px, py)),
             ("Square", lambda x, y, sizex, sizey, angle, px, py: draw_square(x, y+(sizey/2), sizex, sizey, skintone, (5,5), "black", angle, px, py, texture))]
    
    feet = [lambda x, y, sizex, sizey, angle, mirror: draw_foot(x, y+(sizey/2), sizex, sizey, skintone, (5,5), mirror, "black", angle, x, y, texture),]

    def get_forearm_rotated_coords(endpointx, endpointy, cx, cy, angle):
        return rotate_line((endpointx, endpointy), angle, cx, cy)
    
    Rforearmx, Rforearmy = x+(sizex*0.25), y-(sizey*0.25)
    Lforearmx, Lforearmy = x-(sizex*0.25), y-(sizey*0.25)
    forearm_sizey = sizey*0.25
    Rarmx, Rarmy = get_forearm_rotated_coords(Rforearmx+(forearm_sizey), Rforearmy, Rforearmx, Rforearmy, pose_data["Right_forearm"])
    Larmx, Larmy = get_forearm_rotated_coords(Lforearmx-(forearm_sizey), Lforearmy, Lforearmx, Lforearmy, pose_data["Left_forearm"])
    neckx, necky = x, y-(sizey*0.375)
    headx, heady = get_forearm_rotated_coords(x, necky-(sizey*0.1), x, necky, pose_data["Neck"])
    Rhandx, Rhandy = get_forearm_rotated_coords(Rarmx+(forearm_sizey), Rarmy, Rarmx, Rarmy, pose_data["Right_arm"])
    Lhandx, Lhandy = get_forearm_rotated_coords(Larmx-(forearm_sizey), Larmy, Larmx, Larmy, pose_data["Left_arm"])
    Rtighx, Rtighy = x+(sizex*0.15), y+(sizey*0.375)
    Ltighx, Ltighy = x-(sizex*0.15), y+(sizey*0.375)
    thigh_sizey = sizey*0.375
    Rcalfx, Rcalfy = get_forearm_rotated_coords(Rtighx, Rtighy+(thigh_sizey), Rtighx, Rtighy, pose_data["Right_thigh"])
    Lcalfx, Lcalfy = get_forearm_rotated_coords(Ltighx, Ltighy+(thigh_sizey), Ltighx, Ltighy, pose_data["Left_thigh"])
    Rfootx, Rfooty = get_forearm_rotated_coords(Rcalfx, Rcalfy+(thigh_sizey), Rcalfx, Rcalfy, pose_data["Right_calf"])
    Lfootx, Lfooty = get_forearm_rotated_coords(Lcalfx, Lcalfy+(thigh_sizey), Lcalfx, Lcalfy, pose_data["Left_calf"])
    body = random.choice(bodies)
    body(x, y, sizex, sizey, pose_data["Body"])
    forearm_type, forearm = random.choice(forearms)
    if forearm_type == "Line":
        forearm(Rforearmx, Rforearmy, 0, forearm_sizey, pose_data["Right_forearm"], Rforearmx, Rforearmy)
        forearm(Lforearmx, Lforearmy, 0, -forearm_sizey, pose_data["Left_forearm"], Lforearmx, Lforearmy)
    elif forearm_type == "Square":
        forearm(Rforearmx, Rforearmy, forearm_sizey, sizex*0.1, pose_data["Right_forearm"], Rforearmx, Rforearmy)
        forearm(Lforearmx, Lforearmy, -forearm_sizey, sizex*0.1, pose_data["Left_forearm"], Lforearmx, Lforearmy)
    arm_type, arm = random.choice(arms)
    if arm_type == "Line":
        arm(Rarmx, Rarmy, 0, forearm_sizey, pose_data["Right_arm"], Rarmx, Rarmy)
        arm(Larmx, Larmy, 0, -forearm_sizey, pose_data["Left_arm"], Larmx, Larmy)
    elif arm_type == "Square":
        arm(Rarmx, Rarmy, forearm_sizey, sizex*0.1, pose_data["Right_arm"], Rarmx, Rarmy)
        arm(Larmx, Larmy, -forearm_sizey, sizex*0.1, pose_data["Left_arm"], Larmx, Larmy)
    thigh_type, thigh = random.choice(thighs)
    if thigh_type == "Line":
        thigh(Rtighx, Rtighy, 0, thigh_sizey, pose_data["Right_thigh"], Rtighx, Rtighy)
        thigh(Ltighx, Ltighy, 0, thigh_sizey, pose_data["Left_thigh"], Ltighx, Ltighy)
    elif thigh_type == "Square":
        thigh(Rtighx, Rtighy, sizex*0.1, thigh_sizey, pose_data["Right_thigh"], Rtighx, Rtighy)
        thigh(Ltighx, Ltighy, -sizex*0.1, thigh_sizey, pose_data["Left_thigh"], Ltighx, Ltighy)
    calf_type, calf = random.choice(calfs)
    if calf_type == "Line":
        calf(Rcalfx, Rcalfy, 0, thigh_sizey, pose_data["Right_calf"], Rcalfx, Rcalfy)
        calf(Lcalfx, Lcalfy, 0, thigh_sizey, pose_data["Left_calf"], Lcalfx, Lcalfy)
    elif calf_type == "Square":
        calf(Rcalfx, Rcalfy, sizex*0.1, thigh_sizey, pose_data["Right_calf"], Rcalfx, Rcalfy)
        calf(Lcalfx, Lcalfy, -sizex*0.1, thigh_sizey, pose_data["Left_calf"], Lcalfx, Lcalfy)
    neck = random.choice(necks)
    neck(neckx, necky, 0, sizey*0.1, pose_data["Neck"])
    head = random.choice(heads)
    head(headx, heady, sizex*0.2, sizey*0.2, pose_data["Head"])
    hand = random.choice(hands)
    hand(Rhandx, Rhandy, sizex*0.1, sizey*0.1, pose_data["Right_Hand"], False)
    hand(Lhandx, Lhandy, sizex*0.1, sizey*0.1, pose_data["Left_Hand"], True)
    foot = random.choice(feet)
    foot(Rfootx, Rfooty, sizex*0.1, sizey*0.1, pose_data["Right_Foot"], True)
    foot(Lfootx, Lfooty, sizex*0.1, sizey*0.1, pose_data["Left_Foot"], False)
    pass

def one_perspective_room(x, y, height_x, height_y, linecolour=None, linet=(5,5)):
    x1, y1 = x - height_x/2, y - height_y/2
    x2, y2 = x + height_x/2, y + height_y/2

    draw_square(x, y, height_x, height_y, None, linet, linecolour, 0, x, y)
    z = 0.1

    fplx1 = x1/-z
    fply1= y1/-z
    fplx2 = x2/z
    fply2 = y1/z
    natural_line(x1, y1, fplx1, fply1, linecolour, 5, 0, x, y)
    natural_line(x2, y1, fplx2, fply1, linecolour, 5, 0, x, y)
    natural_line(x1, y2, fplx1, fply2, linecolour, 5, 0, x, y)
    natural_line(x2, y2, fplx2, fply2, linecolour, 5, 0, x, y)
    pass


#angle = random.uniform(0, 360)
#print(angle)
poster_points = [
    (-300, -100, 1.0), # Top-Front (X=-300 left, Y=-100 up, Z=1.0 close)
    (-300,  100, 1.0), # Bottom-Front
    (-300,  100, 3.0), # Bottom-Back (Z=3.0 pushed deep into the room)
    (-300, -100, 3.0)  # Top-Back
]

floor_mat = [
    (-300, 400, 3.0),
    (300,  400, 3.0),
    (300,  400, 5.0),
    (-300, 400, 5.0)
]

#draw_face(canvas_height/2, canvas_width/2, canvas_width*0.4, canvas_height*0.4, angle=0, texture=random_texture_picker(r"Assets\Textures"))
draw_square(100, canvas_height/2, 100, 100, "blue", (5,5), "black", 0, None, None, None, True, canvas_width/2, canvas_height/2, floor_mat)
one_perspective_room(canvas_width/2, canvas_height/2, 100, 100, linecolour="black", linet=(5,5))  
#smile(canvas_width/2, canvas_height/2, canvas_width*0.4, canvas_height*0.4, canvas_width*0.01, random.randint(4, 10), "red", "white", (5,5), "black", 0, None, None, random_texture_picker(r"Assets\Textures"))
#random_image_picker(r"Assets\Bodyparts\Eyes", canvas_width/2, canvas_height/2, canvas_width*0.4, canvas_height*0.4, angle)
#draw_hand(canvas_width/2, canvas_height/2, canvas_width*0.4, canvas_height*0.4, "pink", (20,20), False, "black", 45, None, None)
#draw_foot(canvas_width/2, canvas_height/2, canvas_width*0.4, canvas_height*0.4, "pink", (20,20), False, "black", 0, None, None, random_texture_picker(r"Assets\Textures"))
#natural_line(canvas_width/2, canvas_height/2, canvas_width, canvas_height/2, "black", 5, 90, canvas_width/2, canvas_height/2)
#open_mouth(300, 300, 200, 200, 30, 'red', "white", (5,5), 6, "black", 0, None, None, random_texture_picker(r"Assets\Textures"))
#open_circular_mouth(300, 300, 200, 200, 30, 'red', "white", (5,5), 6, "black", 0, None, None)
#random_image_picker(r"Assets\Bodyparts\Ears", canvas_width/2, canvas_height/2, canvas_width*0.4, canvas_height*0.4, angle=0)
draw_body(550, 500, 100, 100)
#textured_line(50, 50, 550, 50, random_texture_picker(r"Assets\Textures"), colour="red", linerange=5, angle=0, cx=None, cy=None)
#draw_nose(canvas_width/2, canvas_height/2, canvas_width*0.4, canvas_height*0.4, random_colour(color.skintones), (5,5), False, "black", 0, None, None, random_texture_picker(r"Assets\Textures"))
#draw_circular_shape(400, 300, 50, 50, "blue")
#open_circular_mouth(400, 300, 50, 50, 10, "red", "yellow", (5,5), 80, "black")
#draw_curved_line(50, 50, 550, 50, [(150, 200), (300, 50), (450, 200)], "red", (5,5), "black", 0, None, None, None)
#canvas.show()
#input("Press Enter to continue...")
piece = canvas.tobytes()
