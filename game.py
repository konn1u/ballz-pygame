import pygame
import random
import math
import sys
import os
from settings import *
from sprites import Player, Ball, Tile, Bonus, Projectile


class Game:
    def __init__(self, screen):
        self.screen = screen
        self.clock = pygame.time.Clock()

        # Настройка шрифтов
        self.font_main = pygame.font.SysFont('Arial', 45, bold=True)
        self.font_ui = pygame.font.SysFont('Arial', 22, bold=True)
        self.font_small = pygame.font.SysFont('Arial', 18)

        # Загрузка рекорда и инициализация
        self.highscore = self.load_highscore()
        self.state = STATE_MENU
        self.reset_game()

    def load_highscore(self):
        """Чтение рекорда из файла highscore.txt"""
        if os.path.exists(SAVE_FILE):
            try:
                with open(SAVE_FILE, "r") as f:
                    return int(f.read())
            except:
                return 0
        return 0

    def save_highscore(self):
        """Сохранение рекорда, если текущий результат выше"""
        current_score = self.round - 1
        if current_score > self.highscore:
            self.highscore = current_score
            with open(SAVE_FILE, "w") as f:
                f.write(str(self.highscore))

    def reset_game(self):
        """Сброс всех игровых параметров для нового старта"""
        self.player = Player()
        self.tiles = pygame.sprite.Group()
        self.balls = pygame.sprite.Group()
        self.bonuses = pygame.sprite.Group()
        self.projectiles = pygame.sprite.Group()

        self.round = 1
        self.balls_amount = 5
        self.balls_to_spawn = 0
        self.spawn_delay = 0
        self.damage_timer = 0  # Таймер для бонуса x2 урона

        self.spawn_row()

    def spawn_row(self):
        """Сдвиг поля вниз и создание новой волны блоков и бонусов"""
        # Сдвигаем существующие объекты
        for group in [self.tiles, self.bonuses]:
            for item in group:
                item.rect.y += TILE_SIZE
                # Если блок или бонус коснулся нижней границы - Гейм овер
                if item.rect.bottom >= HEIGHT - PLAYER_SIZE:
                    self.save_highscore()
                    self.state = STATE_GAMEOVER
                    return False

        # Генерируем новую строку (5 ячеек)
        for x in range(TILE_COUNT_X):
            chance = random.random()
            if chance > 0.6:  # 40% шанс появления блока
                self.tiles.add(Tile(x, 0, self.round))
            elif chance < 0.15:  # 15% шанс появления бонуса
                b_type = random.choice(["plus", "damage", "laser_h", "laser_v"])
                self.bonuses.add(Bonus(x, 0, b_type))

        self.round += 1
        return True

    def update(self):
        """Главный распределитель логики в зависимости от состояния"""
        if self.state == STATE_MENU:
            if pygame.key.get_pressed()[pygame.K_SPACE]:
                self.state = STATE_AIMING

        elif self.state == STATE_GAMEOVER:
            keys = pygame.key.get_pressed()
            if keys[pygame.K_m]:  # Назад в меню
                self.reset_game()
                self.state = STATE_MENU
            if keys[pygame.K_q]:  # Выход из игры
                pygame.quit()
                sys.exit()

        elif self.state in [STATE_AIMING, STATE_SHOOTING]:
            self.update_game_logic()

    def update_game_logic(self):
        """Ядро геймплея: управление, стрельба и коллизии"""
        # Тиканье таймера двойного урона
        if self.damage_timer > 0:
            self.damage_timer -= 1

        if self.state == STATE_AIMING:
            self.player.update_aim()
            # Запуск шаров на Пробел или стрелку Вверх
            keys = pygame.key.get_pressed()
            if keys[pygame.K_SPACE] or keys[pygame.K_UP]:
                self.balls_to_spawn = self.balls_amount
                self.state = STATE_SHOOTING

        elif self.state == STATE_SHOOTING:
            # Очередность вылета шаров
            if self.balls_to_spawn > 0:
                self.spawn_delay += 1
                if self.spawn_delay > 5:
                    rad = math.radians(self.player.angle)
                    # Определяем урон шара (1 или 2)
                    d_mult = 2 if self.damage_timer > 0 else 1
                    vx = math.cos(rad) * BALL_SPEED
                    vy = math.sin(rad) * BALL_SPEED

                    self.balls.add(Ball(self.player.rect.centerx, self.player.rect.centery, vx, vy, d_mult))
                    self.balls_to_spawn -= 1
                    self.spawn_delay = 0

            # Обновление позиций
            self.balls.update()
            self.projectiles.update()

            # --- ОБРАБОТКА КОЛЛИЗИЙ ---

            # 1. Шары + Бонусы (Лазеры не удаляются сразу!)
            # dokill=False, так как мы удалим их только в конце хода
            hit_bonuses = pygame.sprite.groupcollide(self.balls, self.bonuses, False, False)
            for ball, b_list in hit_bonuses.items():
                for bonus in b_list:
                    # Если этот конкретный шар еще не активировал этот бонус:
                    if bonus not in ball.hit_bonuses:
                        ball.hit_bonuses.add(bonus)
                        bonus.activated = True  # Помечаем для удаления в конце хода

                        if bonus.type == "plus":
                            self.balls_amount += 1
                            bonus.kill()  # Плюс исчезает сразу
                        elif bonus.type == "damage":
                            self.damage_timer += 600  # +10 секунд (60 FPS * 10)
                            bonus.kill()  # Усиление исчезает сразу
                        elif bonus.type == "laser_h":
                            # Создаем лучи в обе стороны по горизонтали
                            self.projectiles.add(Projectile(bonus.rect.centerx, bonus.rect.centery, 1, 0, PURPLE))
                            self.projectiles.add(Projectile(bonus.rect.centerx, bonus.rect.centery, -1, 0, PURPLE))
                        elif bonus.type == "laser_v":
                            # Создаем лучи вверх и вниз по вертикали
                            self.projectiles.add(Projectile(bonus.rect.centerx, bonus.rect.centery, 0, 1, CYAN))
                            self.projectiles.add(Projectile(bonus.rect.centerx, bonus.rect.centery, 0, -1, CYAN))

            # 2. Лазерные лучи + Блоки (Пробитие насквозь)
            proj_hits = pygame.sprite.groupcollide(self.projectiles, self.tiles, False, False)
            for proj, t_list in proj_hits.items():
                for tile in t_list:
                    # Чтобы один луч не бил один блок 60 раз в секунду:
                    if tile not in proj.hit_tiles:
                        proj.hit_tiles.add(tile)
                        tile.hp -= 1
                        if tile.hp <= 0:
                            tile.kill()

            # 3. Шары + Блоки (Физика отскока)
            hits = pygame.sprite.groupcollide(self.balls, self.tiles, False, False)
            for ball, t_list in hits.items():
                if ball.active:
                    # Отскакиваем от первого коснувшегося блока
                    ball.reflect(t_list[0].rect)
                    t_list[0].hp -= ball.damage
                    if t_list[0].hp <= 0:
                        t_list[0].kill()

            # --- ПРОВЕРКА ЗАВЕРШЕНИЯ ХОДА ---
            active_balls = [b for b in self.balls if b.active]
            if len(active_balls) == 0 and self.balls_to_spawn == 0:
                self.state = STATE_AIMING

                # НОВОЕ: Удаляем все лазеры, которые были активированы за этот ход
                for b in list(self.bonuses):
                    if b.activated:
                        b.kill()

                # Перемещаем игрока к первому упавшему шарику
                grounded = [b for b in self.balls if not b.active]
                if grounded:
                    self.player.rect.centerx = grounded[0].rect.centerx

                # Очистка временных групп перед новым ходом
                self.balls.empty()
                self.projectiles.empty()

                # Спавним новую строку
                self.spawn_row()

    def draw(self):
        """Отрисовка всех слоев игры"""
        self.screen.fill(BLACK)

        if self.state == STATE_MENU:
            self.draw_center_text("BALLZ", self.font_main, WHITE, HEIGHT // 3)
            self.draw_center_text(f"BEST SCORE: {self.highscore}", self.font_ui, YELLOW, HEIGHT // 2)
            self.draw_center_text("PRESS SPACE TO PLAY", self.font_small, CYAN, HEIGHT // 1.5)

        elif self.state == STATE_GAMEOVER:
            # Затемнение фона
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            self.screen.blit(overlay, (0, 0))

            self.draw_center_text("GAME OVER", self.font_main, RED, HEIGHT // 3)
            self.draw_center_text(f"SCORE: {self.round - 1}", self.font_ui, WHITE, HEIGHT // 2)
            self.draw_center_text("M: MENU | Q: QUIT", self.font_small, ORANGE, HEIGHT // 1.5)

        else:
            # Рисуем игровые объекты
            for t in self.tiles: t.update_visual()
            self.tiles.draw(self.screen)
            self.bonuses.draw(self.screen)
            self.projectiles.draw(self.screen)
            self.balls.draw(self.screen)
            self.screen.blit(self.player.image, self.player.rect)

            if self.state == STATE_AIMING:
                self.player.draw_aim_line(self.screen)

            # Статистика внизу экрана
            time_left = max(0, self.damage_timer // 60)
            status_text = f"Balls: {self.balls_amount} | Round: {self.round - 1}"
            color = WHITE
            if time_left > 0:
                status_text += f" | X2 POWER: {time_left}s"
                color = ORANGE

            info_surf = self.font_small.render(status_text, True, color)
            self.screen.blit(info_surf, (15, HEIGHT - 25))

    def draw_center_text(self, text, font, color, y):
        """Вспомогательная функция для центрирования текста"""
        surf = font.render(text, True, color)
        rect = surf.get_rect(center=(WIDTH // 2, y))
        self.screen.blit(surf, rect)