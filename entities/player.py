import pygame
import math
from settings import *

class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 15
        self.speed = PLAYER_SPEED
        self.velocity = [0, 0]
        self.health = 100
        self.max_health = 100
        self.aim_dir = (1, 0) # Default aiming right
        self.is_defending = False

    def get_rect(self):
        return pygame.Rect(self.x - self.radius, self.y - self.radius, self.radius * 2, self.radius * 2)

    def update(self, keys, walls):
        # Movement (WASD only)
        self.velocity = [0, 0]
        if keys[pygame.K_w]:  self.velocity[1] -= self.speed
        if keys[pygame.K_s]:  self.velocity[1] += self.speed
        if keys[pygame.K_a]:  self.velocity[0] -= self.speed
        if keys[pygame.K_d]:  self.velocity[0] += self.speed

        if self.velocity[0] != 0 and self.velocity[1] != 0:
            self.velocity[0] *= 0.7071
            self.velocity[1] *= 0.7071

        # Aiming (Arrows)
        aim_x, aim_y = 0, 0
        if keys[pygame.K_UP]:    aim_y -= 1
        if keys[pygame.K_DOWN]:  aim_y += 1
        if keys[pygame.K_LEFT]:  aim_x -= 1
        if keys[pygame.K_RIGHT]: aim_x += 1
        
        if aim_x != 0 or aim_y != 0:
            length = math.hypot(aim_x, aim_y)
            self.aim_dir = (aim_x/length, aim_y/length)
            
        # Defend
        self.is_defending = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]

        self.x += self.velocity[0]
        player_rect = self.get_rect()
        for wall in walls:
            if player_rect.colliderect(wall.rect):
                if self.velocity[0] > 0: self.x = wall.rect.left - self.radius
                elif self.velocity[0] < 0: self.x = wall.rect.right + self.radius

        self.y += self.velocity[1]
        player_rect = self.get_rect()
        for wall in walls:
            if player_rect.colliderect(wall.rect):
                if self.velocity[1] > 0: self.y = wall.rect.top - self.radius
                elif self.velocity[1] < 0: self.y = wall.rect.bottom + self.radius

        self.x = max(self.radius, min(self.x, WIDTH - self.radius))
        self.y = max(160 + self.radius, min(self.y, HEIGHT - self.radius)) # 160 is HUD boundary

    def draw(self, surface):
        # Draw Laser sight to explicitly show diagonal aiming works
        laser_end_x = self.x + self.aim_dir[0] * 300
        laser_end_y = self.y + self.aim_dir[1] * 300
        laser_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        pygame.draw.line(laser_surf, (255, 50, 50, 100), (self.x, self.y), (laser_end_x, laser_end_y), 2)
        surface.blit(laser_surf, (0,0))
    
        head_radius = 8
        body_len = 16
        
        # Shield glow
        if self.is_defending:
            pygame.draw.circle(surface, (100, 200, 255), (int(self.x), int(self.y)), 22, 2)
            
        # Head
        pygame.draw.circle(surface, (255, 200, 150), (int(self.x), int(self.y - 10)), head_radius)
        # Body
        pygame.draw.line(surface, WHITE, (self.x, self.y - 2), (self.x, self.y + body_len), 3)
        # Legs
        pygame.draw.line(surface, WHITE, (self.x, self.y + body_len), (self.x - 6, self.y + body_len + 8), 3)
        pygame.draw.line(surface, WHITE, (self.x, self.y + body_len), (self.x + 6, self.y + body_len + 8), 3)
        
        # Arms pointing in aim direction
        arm_end_x = self.x + self.aim_dir[0] * 15
        arm_end_y = self.y + self.aim_dir[1] * 15
        pygame.draw.line(surface, WHITE, (self.x, self.y + 2), (arm_end_x, arm_end_y), 3)
        
        # Draw health bar
        health_ratio = self.health / self.max_health
        pygame.draw.rect(surface, RED, (self.x - 15, self.y + 30, 30, 4))
        pygame.draw.rect(surface, GREEN, (self.x - 15, self.y + 30, 30 * health_ratio, 4))
