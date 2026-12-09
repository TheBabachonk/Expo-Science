import io

import main
import pygame
import pygame 
import os
import datetime
import random
import tkinter as tk
from tkinter import filedialog

pygame.init()

screen_width = main.canvas_width
screen_height = main.canvas_height
screen = pygame.display.set_mode((screen_width, screen_height))
running = True
rejectbuttoncolour = (255, 0, 0)
acceptbuttoncolour = (0, 255, 0)
save_dir = "saved_faces"
floor_mat = [
    (-300, 400, 3.0),
    (300,  400, 3.0),
    (300,  400, 5.0),
    (-300, 400, 5.0)
]

if not os.path.exists(save_dir):
    os.makedirs(save_dir)

def save_image_with_dialog(image_to_save):
    root = tk.Tk()
    root.withdraw()
    root.attributes('-topmost', True)


    chosen_directory = filedialog.askdirectory(
        initialdir=os.getcwd(), 
        title="Select Collection Folder"
    )

    if chosen_directory != "":
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"face_{timestamp}.png"
        
        full_save_path = os.path.join(chosen_directory, filename)
        
        image_to_save.save(full_save_path)
        print(f"Saved to: {full_save_path}")
    else:
        print("Save cancelled.")
        
    root.destroy()

def pil_to_pygame(pil_img):
    # Create a virtual file in memory
    byte_io = io.BytesIO()
    # Save the PIL image to memory as a PNG
    pil_img.save(byte_io, format="PNG")
    byte_io.seek(0)
    # Pygame loads it perfectly!
    return pygame.image.load(byte_io).convert_alpha()

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if rejectbutton.collidepoint(event.pos):
                    main.clear_canvas()
                    main.draw_face(main.canvas_width/2, main.canvas_height/2, main.canvas_width*0.4, main.canvas_height*0.4, angle=0, cx=None, cy=None, skintone=None, texture=random.choice([main.random_texture_picker(r"Assets\Textures"), None]))
                    #main.draw_square(100, main.canvas_height/2, 100, 100, "blue", (5,5), "black", 0, None, None, None, True, main.canvas_width/2, main.canvas_height/2, floor_mat)
                    #main.one_perspective_room(main.canvas_width/2, main.canvas_height/2, 100, 100, linecolour="black", linet=(5,5)) 
                    #main.draw_body(550, 500, 100, 100)
                    piece = pil_to_pygame(main.canvas)
                    pass
                elif acceptbutton.collidepoint(event.pos):
                    save_image_with_dialog(main.canvas)
                    main.clear_canvas()
                    main.draw_face(main.canvas_width/2, main.canvas_height/2, main.canvas_width*0.4, main.canvas_height*0.4, angle=0, cx=None, cy=None, skintone=None, texture=random.choice([main.random_texture_picker(r"Assets\Textures"), None]))
                    #main.draw_body(main.canvas_width/2, main.canvas_height/2, main.canvas_width*0.4, main.canvas_height*0.4, main.random_texture_picker(r"Assets\Textures"))
                    #main.draw_square(100, main.canvas_height/2, 100, 100, "blue", (5,5), "black", 0, None, None, None, True, main.canvas_width/2, main.canvas_height/2, floor_mat)
                    #main.one_perspective_room(main.canvas_width/2, main.canvas_height/2, 100, 100, linecolour="black", linet=(5,5))
                    #main.draw_body(random.randint(50, 550), 500, 100, 100)
                    piece = pil_to_pygame(main.canvas)
                    pass
                if closebutton.collidepoint(event.pos):
                    save_image_with_dialog(main.canvas)
                    running = False

    mouse_pos = pygame.mouse.get_pos()
    screen.fill((main.canvas_colour))
    piece = pil_to_pygame(main.canvas)
    screen.blit(piece, (0, 0))
    rejectbutton = pygame.draw.rect(screen, rejectbuttoncolour, (50, main.canvas_height - 50, 100, 50), border_radius=10)
    acceptbutton = pygame.draw.rect(screen, acceptbuttoncolour, (main.canvas_width - 150, main.canvas_height - 50, 100, 50), border_radius=10)
    closebutton = pygame.draw.rect(screen, (0, 0, 0), (main.canvas_width - 50, 10, 40, 40), border_radius=20)
    if rejectbutton.collidepoint(mouse_pos):
        rejectbuttoncolour = (200, 0, 0)
    else:
        rejectbuttoncolour = (255, 0, 0)
    if acceptbutton.collidepoint(mouse_pos):
        acceptbuttoncolour = (0, 200, 0)
    else:
        acceptbuttoncolour = (0, 255, 0)
    if closebutton.collidepoint(mouse_pos):
        pygame.draw.rect(screen, (50, 50, 50), (main.canvas_width - 50, 10, 40, 40), border_radius=20)
    pygame.display.flip()
    

