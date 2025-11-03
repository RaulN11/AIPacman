'''

team33 Josh Raul


'''
import pygame
import spritesheet

pygame.init()
screen = pygame.display.set_mode((900,900))


#character spritesheet
character_spritesheet = spritesheet.spritesheet('./sprites/character-spritesheet.png')
scale_factor = (30,30)




def print_background():
    background=pygame.Surface(screen.get_size())
    tile_size=30
    width=background.get_size()[0]
    height=background.get_size()[1]
    c1=(50,50,50)
    c2=(64,64,64)
    tiles=[]
    for x in range((width + tile_size - 1) // tile_size):
        for y in range((height + tile_size - 1) // tile_size):
            rect=(x * tile_size, y * tile_size, tile_size ,tile_size)
            color = c1 if (x + y) %2 ==0 else c2
            tiles.append((rect, color))
    for rect, color in tiles:
        pygame.draw.rect(background, color, rect)
    return background
running = True

if __name__ == "__main__":
    

    background = print_background()
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        screen.blit(background, (0,0))
        pygame.display.flip()

    pygame.quit()
    