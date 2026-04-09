import pygame
import sys
import math
import random
from settings import *
from entities.player import Player
from entities.enemy import Enemy
from entities.projectile import Projectile
from entities.wall import Wall
from entities.particle import Particle
from ai_ml.telemetry import TelemetryManager
from ai_ml.model import AdaptiveAI

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Adaptive Battle Arena (V1.5 - Premium UI)")
        self.clock = pygame.time.Clock()
        self.running = True

        self.state = "MENU" 
        
        self.telemetry = TelemetryManager()
        self.adaptive_ai = AdaptiveAI()
        
        pygame.font.init()
        try:
            self.title_font = pygame.font.SysFont('Segoe UI', 32, bold=True) # Reduced from 40 to fit perfectly
            self.hud_font = pygame.font.SysFont('Segoe UI', 16)
            self.coach_font = pygame.font.SysFont('Segoe UI', 18, bold=True)
            self.menu_font = pygame.font.SysFont('Segoe UI', 30)
        except:
            self.title_font = pygame.font.SysFont('Arial', 32, bold=True)
            self.hud_font = pygame.font.SysFont('Arial', 16)
            self.coach_font = pygame.font.SysFont('Arial', 18, bold=True)
            self.menu_font = pygame.font.SysFont('Arial', 30)
        
        self.walls = [
            Wall(150, 250, 20, 300),
            Wall(830, 250, 20, 300),
            Wall(300, 580, 400, 20)
        ]
        
        self.player = None
        self.enemies = []
        self.projectiles = []
        self.particles = []
        
        self.spawn_timer = 0
        self.ml_timer = 0
        self.game_timer = 0 
        self.screen_shake = 0
        
        self.coach_mode_on = True
        self.difficulty_mods = (1.0, 1.0, 1.0)
        self.coach_message = "Analyzing playstyle..."
        self.skill_label = "Unranked"
        self.difficulty_label = "Baseline"
        self.last_stats = {}
        self.shoot_cooldown = 0
        
        self.display_surface = pygame.Surface((WIDTH, HEIGHT))

    def reset_game(self):
        self.player = Player(WIDTH // 2, HEIGHT // 2 + 50)
        self.enemies.clear()
        self.projectiles.clear()
        self.particles.clear()
        self.spawn_timer = 0
        self.ml_timer = 0
        self.screen_shake = 0
        self.game_timer = 60 * FPS # 60 seconds
        self.coach_message = "Analyzing playstyle..."
        self.skill_label = "Unranked"
        self.difficulty_label = "Baseline"
        self.telemetry = TelemetryManager() 
        self.spawn_enemy_logic()
        self.spawn_enemy_logic()
        self.spawn_enemy_logic()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
            if self.state == "MENU":
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    self.reset_game()
                    self.state = "PLAYING"
            elif self.state == "GAME_OVER":
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    self.reset_game()
                    self.state = "PLAYING"
            elif self.state == "PLAYING":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_c:
                        self.coach_mode_on = not self.coach_mode_on

    def spawn_enemy_logic(self):
        self.spawn_timer += 1
        spawn_threshold = 120 * self.difficulty_mods[2]
        if self.spawn_timer > spawn_threshold and len(self.enemies) < 15:
            self.spawn_timer = 0
            ex = random.randint(30, WIDTH - 30)
            ey = random.randint(180, HEIGHT - 30) 
            rect = pygame.Rect(ex - 15, ey - 15, 30, 30)
            if not any(rect.colliderect(w.rect) for w in self.walls):
                if self.player and math.hypot(self.player.x - ex, self.player.y - ey) > 150:
                    self.enemies.append(Enemy(ex, ey, self.difficulty_mods[0], self.difficulty_mods[1]))
                    self.telemetry.record_enemy_spawn()

    def update_playing(self):
        keys = pygame.key.get_pressed()
        self.player.update(keys, self.walls)
        
        for p in self.particles[:]:
            p.update()
            if p.lifetime <= 0:
                self.particles.remove(p)
        
        self.shoot_cooldown = max(0, self.shoot_cooldown - 1)
        if keys[pygame.K_SPACE] and self.shoot_cooldown == 0:
            proj = Projectile(self.player.x, self.player.y, self.player.aim_dir[0], self.player.aim_dir[1])
            self.projectiles.append(proj)
            self.telemetry.record_shot_fired()
            self.shoot_cooldown = 12 
            self.screen_shake = max(self.screen_shake, 2)
            
        if self.player.is_defending:
            self.telemetry.record_defend()

        self.game_timer -= 1
        if self.game_timer <= 0 or self.player.health <= 0:
            self.telemetry.export_data()
            self.last_stats = self.telemetry.session_data.copy()
            self.state = "GAME_OVER"
            return
            
        if len(self.enemies) > 0 and (self.player.velocity[0] != 0 or self.player.velocity[1] != 0):
            closest = min(self.enemies, key=lambda e: math.hypot(e.x - self.player.x, e.y - self.player.y))
            dist_before = math.hypot(closest.x - self.player.x, closest.y - self.player.y)
            nx = self.player.x + self.player.velocity[0]
            ny = self.player.y + self.player.velocity[1]
            dist_after = math.hypot(closest.x - nx, closest.y - ny)
            self.telemetry.record_movement(dist_after < dist_before)
            
        self.ml_timer += 1
        if self.ml_timer > 60:
            self.ml_timer = 0
            data = self.telemetry.session_data
            if data['total_shots'] >= 2 or data['defend_events'] >= 1 or self.game_timer < 57*FPS: 
                acc = data['total_hits'] / data['total_shots'] if data['total_shots'] > 0 else 0
                react = 2.0
                if len(data['reaction_times']) > 0: react = sum(data['reaction_times']) / len(data['reaction_times'])
                total_t = data['aggression_ticks'] + data['evasion_ticks']
                aggro = data['aggression_ticks'] / total_t if total_t > 0 else 0
                defends = data["defend_events"]
                
                class_id = self.adaptive_ai.classify_player(acc, react, aggro, defends)
                self.coach_message = self.adaptive_ai.get_coach_advice(acc, react, aggro, class_id, defends)
                self.difficulty_mods = self.adaptive_ai.get_difficulty_modifiers(class_id)
                
                if class_id == 0:
                    self.skill_label = "Weak"
                    self.difficulty_label = "Teaching"
                elif class_id == 1:
                    self.skill_label = "Average"
                    self.difficulty_label = "Balanced"
                else:
                    self.skill_label = "Strong"
                    self.difficulty_label = "Smarter AI"
                
                for e in self.enemies:
                    e.speed = ENEMY_SPEED * self.difficulty_mods[0]
        
        for enemy in self.enemies:
            enemy.update(self.player.x, self.player.y, self.walls)
            dist = math.hypot(enemy.x - self.player.x, enemy.y - self.player.y)
            if dist < enemy.radius + self.player.radius:
                if not self.player.is_defending:
                    self.player.health -= 0.5 
                    self.screen_shake = max(self.screen_shake, 6) 
                else:
                    self.player.health -= 0.05 
                
        for proj in self.projectiles[:]:
            proj.update()
            if proj.x < 0 or proj.x > WIDTH or proj.y < 0 or proj.y > HEIGHT:
                if proj in self.projectiles: self.projectiles.remove(proj)
                continue
                
            hit_wall = False
            for wall in self.walls:
                if wall.rect.collidepoint(proj.x, proj.y):
                    for _ in range(5):
                        self.particles.append(Particle(proj.x, proj.y, (100, 200, 255)))
                    self.projectiles.remove(proj)
                    hit_wall = True
                    break
            if hit_wall: continue
            
            for enemy in self.enemies[:]:
                dist = math.hypot(proj.x - enemy.x, proj.y - enemy.y)
                if dist < enemy.radius + proj.radius:
                    enemy.health -= 25 
                    self.telemetry.record_hit()
                    if proj in self.projectiles:
                        self.projectiles.remove(proj)
                        
                    for _ in range(10):
                        self.particles.append(Particle(enemy.x, enemy.y, GREEN))
                        
                    if enemy.health <= 0:
                        self.telemetry.record_kill()
                        for _ in range(25):
                            self.particles.append(Particle(enemy.x, enemy.y, GREEN))
                        self.enemies.remove(enemy)
                    break
                    
        self.spawn_enemy_logic()

    def draw_hud(self):
        hud_bg = pygame.Surface((WIDTH, 140), pygame.SRCALPHA)
        pygame.draw.rect(hud_bg, (20, 22, 28, 240), (0, 0, WIDTH, 140), border_bottom_left_radius=20, border_bottom_right_radius=20)
        pygame.draw.rect(hud_bg, CYAN, (0, 0, WIDTH, 140), width=2, border_bottom_left_radius=20, border_bottom_right_radius=20)
        self.display_surface.blit(hud_bg, (0, 0))
        
        t = self.telemetry.session_data
        shots, hits, defends = t["total_shots"], t["total_hits"], t["defend_events"]
        kills = t.get("enemies_killed", 0)
        acc = (hits / shots * 100) if shots > 0 else 0
        rts = t["reaction_times"]
        avg_rt = (sum(rts)/len(rts)) if len(rts) > 0 else 0.0
        time_left = self.game_timer // FPS
        
        # Col 1: Title & Controls
        title_srf = self.title_font.render("Adaptive Battle Arena", True, CYAN)
        self.display_surface.blit(title_srf, (20, 10))
        ctrl1_srf = self.hud_font.render("WASD: Move  |  Arrows: Aim", True, (150, 160, 170))
        ctrl2_srf = self.hud_font.render("SPACE: Shoot  |  SHIFT: Defend", True, (150, 160, 170))
        self.display_surface.blit(ctrl1_srf, (20, 55))
        self.display_surface.blit(ctrl2_srf, (20, 80))
        time_srf = self.hud_font.render(f"Timer: {time_left}s", True, RED if time_left <= 10 else WHITE)
        self.display_surface.blit(time_srf, (20, 105))
        
        # Moved Toggle text safely out of bounds
        sub = self.hud_font.render("Press 'C' to Toggle Coach", True, (120, 120, 120))
        self.display_surface.blit(sub, (WIDTH - sub.get_width() - 20, 15))
        
        # Col 2: Stats Box
        stats_x = 380 # Shifted slightly left to make room
        pygame.draw.rect(self.display_surface, (30, 35, 45), (stats_x, 15, 260, 110), border_radius=10)
        pygame.draw.rect(self.display_surface, (100, 120, 140), (stats_x, 15, 260, 110), width=1, border_radius=10)
        
        self.display_surface.blit(self.hud_font.render(f"Accuracy: {acc:.1f}%", True, WHITE), (stats_x + 15, 20))
        self.display_surface.blit(self.hud_font.render(f"Avg Reaction: {avg_rt:.2f}s", True, WHITE), (stats_x + 15, 50))
        self.display_surface.blit(self.hud_font.render(f"Kills: {kills}   |   Defends: {defends}", True, (200, 200, 200)), (stats_x + 15, 80))

        # Col 3: Coach Box (Widened and wrapped)
        coach_x = 660 # Shifted left to keep inside borders with new width
        box_color = (40, 35, 10) if self.coach_mode_on else (30, 30, 30)
        box_border = YELLOW if self.coach_mode_on else (100, 100, 100)
        pygame.draw.rect(self.display_surface, box_color, (coach_x, 40, 320, 85), border_radius=10)
        pygame.draw.rect(self.display_surface, box_border, (coach_x, 40, 320, 85), width=1, border_radius=10)
        
        if self.coach_mode_on:
            self.display_surface.blit(self.hud_font.render(f"Skill Predicted: ", True, WHITE), (coach_x + 15, 45))
            self.display_surface.blit(self.hud_font.render(f"{self.skill_label} ({self.difficulty_label})", True, CYAN), (coach_x + 120, 45))
            
            words = self.coach_message.split(":", 1)
            if len(words) > 1:
                self.display_surface.blit(self.coach_font.render(f"COACH:", True, YELLOW), (coach_x + 15, 65))
                coach_msg = words[1].strip()
                # Wrap cleanly (more room -> 38 char limit)
                if len(coach_msg) > 38:
                    self.display_surface.blit(self.hud_font.render(coach_msg[:38]+"-", True, YELLOW), (coach_x + 15, 85))
                    self.display_surface.blit(self.hud_font.render(coach_msg[38:], True, YELLOW), (coach_x + 15, 105))
                else:
                    self.display_surface.blit(self.hud_font.render(coach_msg, True, YELLOW), (coach_x + 15, 90))
            else:
                self.display_surface.blit(self.coach_font.render(f"COACH: {self.coach_message}", True, YELLOW), (coach_x + 15, 75))

    def draw_grid(self):
        grid_color = (30, 34, 42)
        grid_size = 40
        for x in range(0, WIDTH, grid_size):
            pygame.draw.line(self.display_surface, grid_color, (x, 140), (x, HEIGHT))
        for y in range(140, HEIGHT, grid_size):
            pygame.draw.line(self.display_surface, grid_color, (0, y), (WIDTH, y))

    def draw_menu(self):
        self.display_surface.fill(BG_COLOR)
        title = self.title_font.render("ADAPTIVE BATTLE ARENA", True, CYAN)
        subtitle = self.menu_font.render("Press SPACE to Start Game", True, GREEN)
        self.display_surface.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//3))
        self.display_surface.blit(subtitle, (WIDTH//2 - subtitle.get_width()//2, HEIGHT//2))
        
        self.screen.blit(self.display_surface, (0,0))
        pygame.display.flip()
        
    def draw_game_over(self):
        self.display_surface.fill(BG_COLOR)
        title = self.title_font.render("MISSION REPORT", True, CYAN)
        
        t = self.last_stats
        shots = t.get("total_shots", 0)
        hits = t.get("total_hits", 0)
        acc = (hits / shots * 100) if shots > 0 else 0
        defends = t.get("defend_events", 0)
        kills = t.get("enemies_killed", 0)
        rts = t.get("reaction_times", [])
        avg_rt = (sum(rts)/len(rts)) if len(rts) > 0 else 0.0
        
        lines = [
            f"Final AI Classification: {self.skill_label}",
            f"Accuracy: {acc:.1f}% ({hits}/{shots})",
            f"Average Reaction: {avg_rt:.2f}s",
            f"Enemies Killed: {kills}",
            f"Defends Successfully Utilized: {defends}",
            "",
            "Press SPACE to Restart"
        ]
        
        self.display_surface.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//5))
        for i, line in enumerate(lines):
            color = GREEN if "SPACE" in line else WHITE
            srf = self.menu_font.render(line, True, color)
            self.display_surface.blit(srf, (WIDTH//2 - srf.get_width()//2, HEIGHT//3 + i*40))
            
        self.screen.blit(self.display_surface, (0,0))
        pygame.display.flip()

    def draw_playing(self):
        self.display_surface.fill(BG_COLOR)
        self.draw_grid()
        for wall in self.walls: wall.draw(self.display_surface)
        
        for p in self.particles: p.draw(self.display_surface)
        for proj in self.projectiles: proj.draw(self.display_surface)
        for enemy in self.enemies: enemy.draw(self.display_surface)
        self.player.draw(self.display_surface)
        
        self.draw_hud()
        
        # Screen Shake
        offset_x = random.randint(-self.screen_shake, self.screen_shake)
        if self.screen_shake > 0: offset_y = random.randint(-self.screen_shake, self.screen_shake)
        else: offset_y = 0
            
        if self.screen_shake > 0: self.screen_shake -= 1
        
        self.screen.blit(self.display_surface, (offset_x, offset_y))
        pygame.display.flip()

    def run(self):
        while self.running:
            self.handle_events()
            if self.state == "PLAYING":
                self.update_playing()
                self.draw_playing()
            elif self.state == "MENU":
                self.draw_menu()
            elif self.state == "GAME_OVER":
                self.draw_game_over()
            self.clock.tick(FPS)
            
        pygame.quit()
        sys.exit()
