import main
import pygame
import pygame 
import os
import datetime
import random

pygame.init()

screen_width = main.canvas_width
screen_height = main.canvas_height
screen = pygame.display.set_mode((screen_width, screen_height))
running = True
rejectbuttoncolour = (255, 0, 0)
acceptbuttoncolour = (0, 255, 0)
save_dir = "saved_faces"

if not os.path.exists(save_dir):
    os.makedirs(save_dir)

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if rejectbutton.collidepoint(event.pos):
                    main.clear_canvas()
                    main.draw_face(main.canvas_width/2, main.canvas_height/2, main.canvas_width*0.4, main.canvas_height*0.4, random.uniform(0, 360))
                    main.piece = main.canvas.tobytes()
                elif acceptbutton.collidepoint(event.pos):
                    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = os.path.join(save_dir, f"face_{timestamp}.png")
                    main.canvas.save(filename)
                    main.clear_canvas()
                    main.draw_face(main.canvas_width/2, main.canvas_height/2, main.canvas_width*0.4, main.canvas_height*0.4, random.uniform(0, 360))
                    main.piece = main.canvas.tobytes()
                    print(f"Saved to: {filename}")
                    pass

    mouse_pos = pygame.mouse.get_pos()
    screen.fill((main.canvas_colour))
    piece = pygame.image.fromstring(main.piece, (main.canvas_width, main.canvas_height), "RGBA").convert_alpha()
    screen.blit(piece, (0, 0))
    rejectbutton = pygame.draw.rect(screen, rejectbuttoncolour, (50, main.canvas_height - 50, 100, 50), border_radius=10)
    acceptbutton = pygame.draw.rect(screen, acceptbuttoncolour, (main.canvas_width - 150, main.canvas_height - 50, 100, 50), border_radius=10)
    if rejectbutton.collidepoint(mouse_pos):
        rejectbuttoncolour = (200, 0, 0)
    else:
        rejectbuttoncolour = (255, 0, 0)
    if acceptbutton.collidepoint(mouse_pos):
        acceptbuttoncolour = (0, 200, 0)
    else:
        acceptbuttoncolour = (0, 255, 0)
    pygame.display.flip()
    

