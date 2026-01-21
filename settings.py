import pygame

# Размеры поля
TILE_COUNT_X = 5
TILE_COUNT_Y = 10
TILE_SIZE = 70

WIDTH = TILE_COUNT_X * TILE_SIZE
HEIGHT = (TILE_COUNT_Y + 1) * TILE_SIZE
FPS = 60

# Цвета
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (50, 50, 200)
YELLOW = (255, 255, 0)

# Физика и размеры объектов
BALL_SPEED = 14
BALL_RADIUS = 8
PLAYER_SIZE = 30

# Состояния игры
STATE_AIMING = "aiming"
STATE_SHOOTING = "shooting"