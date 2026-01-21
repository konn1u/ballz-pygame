import pygame
import random
import math
import sys
from settings import *
from sprites import Player, Ball, Tile


class Game:
    def __init__(self, screen):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.player = Player()
        self.tiles = pygame.sprite.Group()
        self.balls = pygame.sprite.Group()
        self.state = STATE_AIMING
        self.round = 1
        self.balls_amount = 5
        self.balls_to_spawn = 0
        self.spawn_delay = 0
        self.next_player_x = None
        self.spawn_row()

    def spawn_row(self):
        for tile in self.tiles:
            tile.rect.y += TILE_SIZE
            if tile.rect.bottom >= HEIGHT - PLAYER_SIZE:
                return False
        for x in range(TILE_COUNT_X):
            if random.random() > 0.4:
                self.tiles.add(Tile(x, 0, self.round))
        self.round += 1
        return True

    def update(self):
        if self.state == STATE_AIMING:
            self.player.update_aim()
        elif self.state == STATE_SHOOTING:
            if self.balls_to_spawn > 0:
                self.spawn_delay += 1
                if self.spawn_delay > 5:
                    rad = math.radians(self.player.angle)
                    vx, vy = math.cos(rad) * BALL_SPEED, math.sin(rad) * BALL_SPEED
                    self.balls.add(Ball(self.player.rect.centerx, self.player.rect.centery, vx, vy))
                    self.balls_to_spawn -= 1
                    self.spawn_delay = 0

            self.balls.update()
            hits = pygame.sprite.groupcollide(self.balls, self.tiles, False, False)
            for ball, tiles_hit in hits.items():
                if ball.active:
                    ball.reflect(tiles_hit[0].rect)
                    tiles_hit[0].hp -= 1
                    if tiles_hit[0].hp <= 0: tiles_hit[0].kill()

            active_balls = [b for b in self.balls if b.active]
            grounded_balls = [b for b in self.balls if not b.active]
            if grounded_balls and self.next_player_x is None:
                self.next_player_x = grounded_balls[0].rect.centerx

            if len(active_balls) == 0 and self.balls_to_spawn == 0:
                self.state = STATE_AIMING
                if self.next_player_x is not None: self.player.rect.centerx = self.next_player_x
                self.balls.empty()
                if not self.spawn_row():
                    print("GAME OVER")
                    pygame.quit()
                    sys.exit()

    def draw(self):
        self.screen.fill(BLACK)
        for tile in self.tiles: tile.update_visual()
        self.tiles.draw(self.screen)
        self.balls.draw(self.screen)
        self.screen.blit(self.player.image, self.player.rect)
        if self.state == STATE_AIMING: self.player.draw_aim_line(self.screen)

        font = pygame.font.SysFont('Arial', 18)
        info = font.render(f"Round: {self.round - 1} | Balls: {self.balls_amount}", True, WHITE)
        self.screen.blit(info, (10, HEIGHT - 25))