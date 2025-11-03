'''

team33 Josh Raul


'''
import pygame

pygame.init()
screen = pygame.display.set_mode((600,600))

background=pygame.Surface(screen.get_size())
tile_size=30
width=background.get_size()[0]
height=background.get_size()[1]
c1=(50,50,50)
c2=(64,64,64)
tiles=[]
for x in range((width+tile_size-1) // tile_size):
    for y in range((height+tile_size-1) // tile_size):
        rect=(x*tile_size,y*tile_size,tile_size,tile_size)
        color=c1 if (x+y)%2==0 else c2
        tiles.append((rect,color))
for rect, color in tiles:
    pygame.draw.rect(background,color,rect)
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    screen.blit(background, (0,0))
    pygame.display.flip()

pygame.quit()

if __name__ == "__main__":
    pass