"""Глобальные настройки игры «Астероиды»."""

# Размер игрового окна.
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
FPS = 60
WINDOW_TITLE = "Астероиды"

# Цвета интерфейса и фона (RGB).
BLACK = (5, 7, 18)
WHITE = (245, 245, 255)
GREEN = (70, 235, 105)
CYAN = (90, 220, 255)
ORANGE = (255, 155, 65)
RED = (255, 85, 75)
PANEL = (18, 25, 55)

# Игрок.
START_LIVES = 3
SHIP_TURN_SPEED = 240.0       # градусов в секунду
SHIP_ACCELERATION = 250.0     # пикселей в секунду^2
SHIP_MAX_SPEED = 360.0
SHIP_DRAG = 0.985             # коэффициент торможения за кадр при 60 FPS
SHIP_RADIUS = 17
RESPAWN_INVULNERABILITY = 1.5 # секунды защиты после возрождения

# Оружие.
BULLET_SPEED = 560.0
BULLET_RADIUS = 3
BULLET_LIFETIME = 0.85        # меньше времени пролёта короткой стороны экрана
SHOOT_COOLDOWN = 0.22

# Астероиды.
INITIAL_ASTEROIDS = 5
ASTEROID_SPAWN_INTERVAL = 2.2
ASTEROID_MIN_RADIUS = 22
ASTEROID_MAX_RADIUS = 48
ASTEROID_MIN_SPEED = 35.0
ASTEROID_MAX_SPEED = 115.0
ASTEROID_MIN_ROTATION = -90.0
ASTEROID_MAX_ROTATION = 90.0

# Анимация.
EXPLOSION_DURATION = 0.55
BACKGROUND_ASTEROID_SPEED = 24.0
BACKGROUND_ASTEROID_ALPHA = 42
