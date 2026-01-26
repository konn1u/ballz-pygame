import pygame

# Размеры поля
TILE_COUNT_X = 5
TILE_COUNT_Y = 10
TILE_SIZE = 70
WIDTH = TILE_COUNT_X * TILE_SIZE
HEIGHT = (TILE_COUNT_Y + 1) * TILE_SIZE
FPS = 60

# Цвета
WHITE, BLACK, BLUE = (255, 255, 255), (0, 0, 0), (50, 50, 200)
YELLOW, RED, ORANGE = (255, 255, 0), (255, 50, 50), (255, 165, 0)
PURPLE, CYAN = (160, 32, 240), (0, 255, 255)

# Физика
BALL_SPEED, BALL_RADIUS, PLAYER_SIZE = 14, 8, 30

# Состояния игры
STATE_MENU = "menu"
STATE_AIMING = "aiming"
STATE_SHOOTING = "shooting"
STATE_GAMEOVER = "gameover"

SAVE_FILE = "highscore.txt"