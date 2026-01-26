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
        if keys[pygame.K_LEFT] and self.angle > -170: self.angle -= self.aim_speed
        if keys[pygame.K_RIGHT] and self.angle < -10: self.angle += self.aim_speed

    def draw_aim_line(self, screen):
        rad = math.radians(self.angle)
        end_x = self.rect.centerx + 120 * math.cos(rad)
        end_y = self.rect.centery + 120 * math.sin(rad)
        pygame.draw.line(screen, WHITE, self.rect.center, (end_x, end_y), 2)


class Ball(pygame.sprite.Sprite):
    def __init__(self, x, y, vx, vy, damage_mult=1):
        super().__init__()
        self.image = pygame.Surface((BALL_RADIUS * 2, BALL_RADIUS * 2), pygame.SRCALPHA)
        self.color = RED if damage_mult > 1 else YELLOW
        pygame.draw.circle(self.image, self.color, (BALL_RADIUS, BALL_RADIUS), BALL_RADIUS)
        self.rect = self.image.get_rect(center=(x, y))
        self.pos_x, self.pos_y = float(x), float(y)
        self.vx, self.vy = vx, vy
        self.damage = 1 * damage_mult
        self.active = True
        self.hit_bonuses = set()

    def update(self):
        if not self.active: return
        self.pos_x += self.vx
        self.pos_y += self.vy
        self.rect.centerx, self.rect.centery = self.pos_x, self.pos_y

        if self.rect.left <= 0 or self.rect.right >= WIDTH:
            self.vx *= -1
            self.rect.centerx = max(BALL_RADIUS, min(WIDTH - BALL_RADIUS, self.rect.centerx))
            self.pos_x = float(self.rect.centerx)
        if self.rect.top <= 0:
            self.vy *= -1
            self.rect.top = 0
            self.pos_y = float(self.rect.centery)
        if self.rect.bottom >= HEIGHT:
            self.rect.bottom = HEIGHT
            self.active = False

    def reflect(self, tile_rect):
        self.pos_x -= self.vx
        self.pos_y -= self.vy
        self.rect.center = (self.pos_x, self.pos_y)
        dx, dy = self.rect.centerx - tile_rect.centerx, self.rect.centery - tile_rect.centery
        if abs(dx) > abs(dy):
            self.vx *= -1
        else:
            self.vy *= -1


class Projectile(pygame.sprite.Sprite):
    def __init__(self, x, y, dx, dy, color):
        super().__init__()
        self.image = pygame.Surface((12, 12))
        self.image.fill(color)
        self.rect = self.image.get_rect(center=(x, y))
        self.vx, self.vy = dx * 20, dy * 20
        self.hit_tiles = set()

    def update(self):
        self.rect.x += self.vx
        self.rect.y += self.vy
        if not (0 <= self.rect.x <= WIDTH and 0 <= self.rect.y <= HEIGHT):
            self.kill()


class Bonus(pygame.sprite.Sprite):
    def __init__(self, x_grid, y, b_type):
        super().__init__()
        self.type = b_type
        self.activated = False  # НОВОЕ: по умолчанию бонус не активирован
        self.image = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
        self.rect = self.image.get_rect(topleft=(x_grid * TILE_SIZE, y))

        color = WHITE
        if b_type == "damage":
            color = ORANGE
        elif b_type == "laser_h":
            color = PURPLE
        elif b_type == "laser_v":
            color = CYAN

        pygame.draw.circle(self.image, color, (TILE_SIZE // 2, TILE_SIZE // 2), 18, 3)
        if b_type == "plus":
            pygame.draw.line(self.image, color, (TILE_SIZE // 2 - 8, TILE_SIZE // 2),
                             (TILE_SIZE // 2 + 8, TILE_SIZE // 2), 3)
            pygame.draw.line(self.image, color, (TILE_SIZE // 2, TILE_SIZE // 2 - 8),
                             (TILE_SIZE // 2, TILE_SIZE // 2 + 8), 3)
        elif b_type == "damage":
            pygame.draw.circle(self.image, color, (TILE_SIZE // 2, TILE_SIZE // 2), 5)
        elif b_type == "laser_h":
            pygame.draw.line(self.image, color, (TILE_SIZE // 2 - 10, TILE_SIZE // 2),
                             (TILE_SIZE // 2 + 10, TILE_SIZE // 2), 4)
        elif b_type == "laser_v":
            pygame.draw.line(self.image, color, (TILE_SIZE // 2, TILE_SIZE // 2 - 10),
                             (TILE_SIZE // 2, TILE_SIZE // 2 + 10), 4)


class Tile(pygame.sprite.Sprite):
    def __init__(self, x_grid, y, hp):
        super().__init__()
        self.hp = hp
        self.image = pygame.Surface((TILE_SIZE - 4, TILE_SIZE - 4))
        self.rect = self.image.get_rect(topleft=(x_grid * TILE_SIZE + 2, y))
        self.font = pygame.font.SysFont('Arial', 22, bold=True)

    def update_visual(self):
        color_val = min(255, 50 + self.hp * 10)
        self.image.fill((color_val, 50, 50))
        text_surf = self.font.render(str(int(self.hp)), True, WHITE)
        self.image.blit(text_surf, text_surf.get_rect(center=(TILE_SIZE // 2, TILE_SIZE // 2)))