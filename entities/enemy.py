import pygame
import math
from settings import *

class Enemy:
    def __init__(self, x, y, speed_mod=1.0, health_mod=1.0):
        self.x = x
        self.y = y
        self.radius = 15
        self.color = (100, 255, 100) # Green zombie
        
        self.speed = ENEMY_SPEED * speed_mod
        self.health = 30 * health_mod
        self.max_health = 30 * health_mod
        self.anim_timer = 0
    
    def get_rect(self):
        return pygame.Rect(self.x - self.radius, self.y - self.radius, self.radius * 2, self.radius * 2)

    def update(self, player_x, player_y, walls):
        self.anim_timer += 1
        dx = player_x - self.x
        dy = player_y - self.y
        dist = math.hypot(dx, dy)
        
        if dist > 0:
            vx = (dx / dist) * self.speed
            vy = (dy / dist) * self.speed
            
            self.x += vx
            rect = self.get_rect()
            for wall in walls:
                if rect.colliderect(wall.rect):
                    if vx > 0: self.x = wall.rect.left - self.radius
                    elif vx < 0: self.x = wall.rect.right + self.radius
                        
            self.y += vy
            rect = self.get_rect()
            for wall in walls:
                if rect.colliderect(wall.rect):
                    if vy > 0: self.y = wall.rect.top - self.radius
                    elif vy < 0: self.y = wall.rect.bottom + self.radius
                    
        self.x = max(self.radius, min(self.x, WIDTH - self.radius))
        self.y = max(160 + self.radius, min(self.y, HEIGHT - self.radius))

    def draw(self, surface):
        # Draw Zombie character
        wobble = math.sin(self.anim_timer * 0.2) * 3
        
        # Head (Green)
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y - 10 + wobble)), 9)
        # Red eyes
        pygame.draw.circle(surface, RED, (int(self.x - 3), int(self.y - 12 + wobble)), 2)
        pygame.draw.circle(surface, RED, (int(self.x + 3), int(self.y - 12 + wobble)), 2)
        
        # Body
        pygame.draw.line(surface, (50, 100, 50), (self.x, self.y - 2 + wobble), (self.x, self.y + 14), 4)
        
        # Arms reaching forward
        pygame.draw.line(surface, self.color, (self.x - 4, self.y + 2), (self.x - 12, self.y - 5), 3)
        pygame.draw.line(surface, self.color, (self.x + 4, self.y + 2), (self.x + 12, self.y - 5), 3)

        health_ratio = min(max(self.health / self.max_health, 0), 1)
        pygame.draw.rect(surface, RED, (self.x - 15, self.y + 20, 30, 4))
        pygame.draw.rect(surface, GREEN, (self.x - 15, self.y + 20, 30 * health_ratio, 4))
