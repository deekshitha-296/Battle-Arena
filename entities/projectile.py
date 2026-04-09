import pygame
from settings import *

class Projectile:
    def __init__(self, x, y, dx, dy):
        self.x = x
        self.y = y
        self.radius = 4
        self.color = (255, 255, 0)
        self.speed = 12
        self.dx = dx * self.speed
        self.dy = dy * self.speed
            
    def update(self):
        self.x += self.dx
        self.y += self.dy
        
    def draw(self, surface):
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius)
