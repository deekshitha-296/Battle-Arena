import pygame
from settings import *

class Wall:
    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)
        self.color = (70, 75, 85)
        self.border_color = (100, 200, 255)
        
    def draw(self, surface):
        pygame.draw.rect(surface, self.color, self.rect)
        # Modern Neon Border
        pygame.draw.rect(surface, self.border_color, self.rect, 2)
