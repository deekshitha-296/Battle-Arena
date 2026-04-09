import pygame
import random

class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.vx = random.uniform(-5, 5)
        self.vy = random.uniform(-5, 5)
        self.lifetime = random.randint(15, 35)
        self.max_lifetime = self.lifetime
        self.color = color

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.lifetime -= 1

    def draw(self, surface):
        if self.lifetime > 0:
            # Fade out
            alpha = int((self.lifetime / self.max_lifetime) * 255)
            size = max(1, int((self.lifetime / self.max_lifetime) * 4))
            
            # Create a small surface for alpha blending
            s = pygame.Surface((size*2, size*2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*self.color, alpha), (size, size), size)
            surface.blit(s, (int(self.x) - size, int(self.y) - size))
