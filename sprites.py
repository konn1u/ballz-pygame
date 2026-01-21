import pygame
import math
from settings import *

class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((PLAYER_SIZE, PLAYER_SIZE))
        self.image.fill(BLUE)
        self.rect = self.image.get_rect(midbottom=(WIDTH // 2, HEIGHT - 2))
        self.angle = -90
        self.aim_speed = 3

    def update_aim(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and self.angle > -170:
            self.angle -= self.aim_speed
        if keys[pygame.K_RIGHT] and self.angle < -10:
            self.angle += self.aim_speed

    def draw_aim_line(self, screen):
        rad = math.radians(self.angle)
        end_x = self.rect.centerx + 120 * math.cos(rad)
        end_y = self.rect.centery + 120 * math.sin(rad)
        pygame.draw.line(screen, WHITE, self.rect.center, (end_x, end_y), 2)

class Ball(pygame.sprite.Sprite):
    def __init__(self, x, y, vx, vy):
        super().__init__()
        self.image = pygame.Surface((BALL_RADIUS * 2, BALL_RADIUS * 2), pygame.SRCALPHA)
        pygame.draw.circle(self.image, YELLOW, (BALL_RADIUS, BALL_RADIUS), BALL_RADIUS)
        self.rect = self.image.get_rect(center=(x, y))
        self.pos_x, self.pos_y = float(x), float(y)
        self.vx, self.vy = vx, vy
        self.active = True

    def update(self):
        if not self.active: return

        self.pos_x += self.vx
        self.pos_y += self.vy
        self.rect.centerx, self.rect.centery = self.pos_x, self.pos_y

        if self.rect.left <= 0 or self.rect.right >= WIDTH:
            self.vx *= -1
            self.rect.x = max(0, min(self.rect.x, WIDTH - self.rect.width))
            self.pos_x = float(self.rect.centerx)

        if self.rect.top <= 0:
            self.vy *= -1
            self.rect.top = 0
            self.pos_y = float(self.rect.centery)

        if self.rect.bottom >= HEIGHT:
            self.rect.bottom = HEIGHT
            self.pos_y = float(self.rect.centery)
            self.active = False

    def reflect(self, tile_rect):
        self.pos_x -= self.vx
        self.pos_y -= self.vy
        self.rect.center = (self.pos_x, self.pos_y)
        dx, dy = self.rect.centerx - tile_rect.centerx, self.rect.centery - tile_rect.centery
        if abs(dx) > abs(dy): self.vx *= -1
        else: self.vy *= -1

class Tile(pygame.sprite.Sprite):
    def __init__(self, x_grid, y, hp):
        super().__init__()
        self.hp = hp
        self.image = pygame.Surface((TILE_SIZE - 4, TILE_SIZE - 4))
        self.rect = self.image.get_rect(topleft=(x_grid * TILE_SIZE + 2, y))
        self.font = pygame.font.SysFont('Arial', 22, bold=True)

    def update_visual(self):
        color_val = min(255, 50 + self.hp * 15)
        self.image.fill((color_val, 50, 50))
        text = self.font.render(str(int(self.hp)), True, WHITE)
        self.image.blit(text, text.get_rect(center=(TILE_SIZE//2, TILE_SIZE//2)))