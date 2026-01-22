import pygame
import random
import math
import sys
from settings import *
from sprites import Player, Ball, Tile, Bonus, Projectile


class Game:
    def __init__(self, screen):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.player = Player()
        self.tiles = pygame.sprite.Group()
        self.balls = pygame.sprite.Group()
        self.bonuses = pygame.sprite.Group()
        self.projectiles = pygame.sprite.Group()

        self.state = STATE_AIMING
        self.round = 1
        self.balls_amount = 5
        self.balls_to_spawn = 0
        self.spawn_delay = 0
        self.next_player_x = None
        self.damage_timer = 0
        self.spawn_row()

    def spawn_row(self):
        for group in [self.tiles, self.bonuses]:
            for item in group:
                item.rect.y += TILE_SIZE
                if item.rect.bottom >= HEIGHT - PLAYER_SIZE: return False

        for x in range(TILE_COUNT_X):
            chance = random.random()
            if chance > 0.5:
                self.tiles.add(Tile(x, 0, self.round))
            elif chance < 0.2:
                b_type = random.choice(["plus", "damage", "laser_h", "laser_v"])
                self.bonuses.add(Bonus(x, 0, b_type))
        self.round += 1
        return True

    def update(self):
        if self.damage_timer > 0: self.damage_timer -= 1

        if self.state == STATE_AIMING:
            self.player.update_aim()
        else:
            if self.balls_to_spawn > 0:
                self.spawn_delay += 1
                if self.spawn_delay > 5:
                    rad = math.radians(self.player.angle)
                    d_mult = 2 if self.damage_timer > 0 else 1
                    vx, vy = math.cos(rad) * BALL_SPEED, math.sin(rad) * BALL_SPEED
                    self.balls.add(Ball(self.player.rect.centerx, self.player.rect.centery, vx, vy, d_mult))
                    self.balls_to_spawn -= 1;
                    self.spawn_delay = 0

            self.balls.update()
            self.projectiles.update()

            # Коллизии бонусов
            hit_bonuses = pygame.sprite.groupcollide(self.balls, self.bonuses, False, True)
            for ball, b_list in hit_bonuses.items():
                for bonus in b_list:
                    if bonus.type == "plus":
                        self.balls_amount += 1
                    elif bonus.type == "damage":
                        self.damage_timer += 600
                    elif bonus.type == "laser_h":
                        for d in [(1, 0), (-1, 0)]: self.projectiles.add(
                            Projectile(bonus.rect.centerx, bonus.rect.centery, d[0], d[1], PURPLE))
                    elif bonus.type == "laser_v":
                        for d in [(0, 1), (0, -1)]: self.projectiles.add(
                            Projectile(bonus.rect.centerx, bonus.rect.centery, d[0], d[1], CYAN))

            # Урон от лучей
            proj_hits = pygame.sprite.groupcollide(self.projectiles, self.tiles, False, False)
            for p, t_list in proj_hits.items():
                for t in t_list:
                    t.hp -= 1
                    if t.hp <= 0: t.kill()

            # Урон от шаров
            hits = pygame.sprite.groupcollide(self.balls, self.tiles, False, False)
            for ball, t_list in hits.items():
                if ball.active:
                    ball.reflect(t_list[0].rect);
                    t_list[0].hp -= ball.damage
                    if t_list[0].hp <= 0: t_list[0].kill()

            active_balls = [b for b in self.balls if b.active]
            grounded = [b for b in self.balls if not b.active]
            if grounded and self.next_player_x is None: self.next_player_x = grounded[0].rect.centerx

            if len(active_balls) == 0 and self.balls_to_spawn == 0:
                self.state = STATE_AIMING
                if self.next_player_x is not None: self.player.rect.centerx = self.next_player_x
                self.balls.empty();
                self.projectiles.empty()
                if not self.spawn_row():
                    print("GAME OVER");
                    pygame.quit();
                    sys.exit()

    def draw(self):
        self.screen.fill(BLACK)
        for t in self.tiles: t.update_visual()
        self.tiles.draw(self.screen)
        self.bonuses.draw(self.screen)
        self.projectiles.draw(self.screen)
        self.balls.draw(self.screen)
        self.screen.blit(self.player.image, self.player.rect)
        if self.state == STATE_AIMING: self.player.draw_aim_line(self.screen)

        font = pygame.font.SysFont('Arial', 18)
        time_left = max(0, self.damage_timer // 60)
        status = f"Balls: {self.balls_amount} | Round: {self.round - 1}"
        text_color = WHITE
        if time_left > 0:
            status += f" | X2 DAMAGE: {time_left}s"
            text_color = ORANGE
        self.screen.blit(font.render(status, True, text_color), (10, HEIGHT - 25))