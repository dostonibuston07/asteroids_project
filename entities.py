"""Игровые объекты и их поведение."""

import math
import random
import pygame

from settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, CYAN, ORANGE, RED,
    SHIP_TURN_SPEED, SHIP_ACCELERATION, SHIP_MAX_SPEED, SHIP_DRAG,
    SHIP_RADIUS, RESPAWN_INVULNERABILITY, BULLET_SPEED, BULLET_RADIUS,
    BULLET_LIFETIME, ASTEROID_MIN_RADIUS, ASTEROID_MAX_RADIUS,
    ASTEROID_MIN_SPEED, ASTEROID_MAX_SPEED, ASTEROID_MIN_ROTATION,
    ASTEROID_MAX_ROTATION, EXPLOSION_DURATION,
)


def wrap_position(position):
    """Возвращает координату, перенесённую на противоположную сторону поля."""
    return pygame.Vector2(position.x % SCREEN_WIDTH, position.y % SCREEN_HEIGHT)


def draw_wrapped(surface, image, rect):
    """Рисует объект также у противоположных границ, если он там пересекается."""
    x, y = rect.center
    w, h = rect.width, rect.height
    positions = [(x, y)]
    if x < w / 2:
        positions.append((x + SCREEN_WIDTH, y))
    if x > SCREEN_WIDTH - w / 2:
        positions.append((x - SCREEN_WIDTH, y))
    if y < h / 2:
        positions.extend([(px, y + SCREEN_HEIGHT) for px, _ in positions.copy()])
    if y > SCREEN_HEIGHT - h / 2:
        positions.extend([(px, y - SCREEN_HEIGHT) for px, _ in positions.copy()])
    for px, py in positions:
        surface.blit(image, image.get_rect(center=(round(px), round(py))))


class Ship:
    """Корабль игрока: поворот, ускорение, инерция и стрельба."""

    def __init__(self):
        self.position = pygame.Vector2(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2)
        self.velocity = pygame.Vector2()
        self.angle = -90.0
        self.invulnerable = RESPAWN_INVULNERABILITY
        self.shooting_timer = 0.0

    @property
    def forward(self):
        """Единичный вектор направления носа корабля."""
        radians = math.radians(self.angle)
        return pygame.Vector2(math.cos(radians), math.sin(radians))

    def respawn(self):
        """Возрождает корабль неподвижным в центре игрового поля."""
        self.position.update(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2)
        self.velocity.update(0, 0)
        self.angle = -90.0
        self.invulnerable = RESPAWN_INVULNERABILITY

    def update(self, dt, keys):
        """Обновляет поворот, скорость, координаты и таймеры корабля."""
        if keys[pygame.K_LEFT]:
            self.angle -= SHIP_TURN_SPEED * dt
        if keys[pygame.K_RIGHT]:
            self.angle += SHIP_TURN_SPEED * dt
        if keys[pygame.K_UP]:
            self.velocity += self.forward * SHIP_ACCELERATION * dt
            if self.velocity.length() > SHIP_MAX_SPEED:
                self.velocity.scale_to_length(SHIP_MAX_SPEED)
        else:
            self.velocity *= SHIP_DRAG ** (dt * 60)
            if self.velocity.length() < 3:
                self.velocity.update(0, 0)

        self.position = wrap_position(self.position + self.velocity * dt)
        self.invulnerable = max(0.0, self.invulnerable - dt)
        self.shooting_timer = max(0.0, self.shooting_timer - dt)

    def shoot(self):
        """Создаёт ракету у носа корабля, если перезарядка завершена."""
        from settings import SHOOT_COOLDOWN
        if self.shooting_timer > 0:
            return None
        self.shooting_timer = SHOOT_COOLDOWN
        return Bullet(self.position + self.forward * (SHIP_RADIUS + 5), self.forward)

    def draw(self, surface, thrust=False):
        """Рисует корабль, при ускорении добавляет пламя двигателя."""
        if self.invulnerable > 0 and int(self.invulnerable * 12) % 2 == 0:
            return
        forward = self.forward
        side = pygame.Vector2(-forward.y, forward.x)
        nose = self.position + forward * 22
        rear_left = self.position - forward * 15 + side * 13
        rear_right = self.position - forward * 15 - side * 13

        if thrust:
            flame_tip = self.position - forward * random.uniform(27, 38)
            pygame.draw.polygon(surface, ORANGE, [rear_left, flame_tip, rear_right])
            pygame.draw.polygon(surface, (255, 230, 120), [
                self.position - forward * 14 + side * 5,
                self.position - forward * 29,
                self.position - forward * 14 - side * 5,
            ])
        points = [nose, rear_left, self.position - forward * 7, rear_right]
        pygame.draw.polygon(surface, CYAN, points, width=2)
        pygame.draw.circle(surface, WHITE, self.position, 2)


class Bullet:
    """Ракета с постоянной скоростью и ограниченным временем жизни."""

    def __init__(self, position, direction):
        self.position = pygame.Vector2(position)
        self.velocity = pygame.Vector2(direction) * BULLET_SPEED
        self.life = BULLET_LIFETIME

    def update(self, dt):
        """Перемещает ракету и уменьшает оставшееся время жизни."""
        self.position = wrap_position(self.position + self.velocity * dt)
        self.life -= dt

    def draw(self, surface):
        """Рисует ракету как яркую точку."""
        pygame.draw.circle(surface, WHITE, self.position, BULLET_RADIUS)


class Asteroid:
    """Астероид со случайной формой, линейной и угловой скоростью."""

    def __init__(self, position=None, radius=None):
        self.position = pygame.Vector2(
            position if position is not None else (
                random.randrange(SCREEN_WIDTH), random.randrange(SCREEN_HEIGHT)
            )
        )
        self.radius = radius or random.randint(ASTEROID_MIN_RADIUS, ASTEROID_MAX_RADIUS)
        direction = random.uniform(0, math.tau)
        speed = random.uniform(ASTEROID_MIN_SPEED, ASTEROID_MAX_SPEED)
        self.velocity = pygame.Vector2(math.cos(direction), math.sin(direction)) * speed
        self.rotation = random.uniform(0, 360)
        self.rotation_speed = random.uniform(ASTEROID_MIN_ROTATION, ASTEROID_MAX_ROTATION)
        self.vertices = []
        count = random.randint(9, 13)
        for index in range(count):
            angle = math.tau * index / count
            distance = self.radius * random.uniform(0.78, 1.18)
            self.vertices.append(pygame.Vector2(
                math.cos(angle) * distance, math.sin(angle) * distance
            ))

    def update(self, dt):
        """Перемещает и вращает астероид с учётом тороидальных границ."""
        self.position = wrap_position(self.position + self.velocity * dt)
        self.rotation = (self.rotation + self.rotation_speed * dt) % 360

    def draw(self, surface):
        """Рисует многоугольный астероид с кратерами."""
        rotated = [point.rotate(-self.rotation) + self.position for point in self.vertices]
        pygame.draw.polygon(surface, (105, 112, 132), rotated)
        pygame.draw.polygon(surface, (190, 197, 211), rotated, width=2)
        for offset in (-0.28, 0.25):
            crater = self.position + pygame.Vector2(
                math.cos(self.rotation * 0.02 + offset) * self.radius * 0.35,
                math.sin(self.rotation * 0.02 + offset) * self.radius * 0.35,
            )
            pygame.draw.circle(surface, (65, 72, 91), crater, max(2, self.radius // 7), 2)


class Explosion:
    """Короткая анимация разлетающихся частиц."""

    def __init__(self, position):
        self.position = pygame.Vector2(position)
        self.life = EXPLOSION_DURATION
        self.duration = EXPLOSION_DURATION
        self.particles = []
        for _ in range(18):
            angle = random.uniform(0, math.tau)
            speed = random.uniform(35, 190)
            velocity = pygame.Vector2(math.cos(angle), math.sin(angle)) * speed
            self.particles.append((pygame.Vector2(), velocity, random.randint(2, 5)))

    def update(self, dt):
        """Перемещает частицы и завершает анимацию по таймеру."""
        self.life -= dt
        for position, velocity, _ in self.particles:
            position += velocity * dt

    def draw(self, surface):
        """Рисует частицы с постепенным уменьшением."""
        fraction = max(0.0, self.life / self.duration)
        for position, _, radius in self.particles:
            size = max(1, round(radius * fraction))
            color = ORANGE if fraction > 0.45 else RED
            pygame.draw.circle(surface, color, self.position + position, size)


def circles_collide(first_pos, first_radius, second_pos, second_radius):
    """Проверяет столкновение двух кругов с учётом перехода через края."""
    dx = abs(first_pos.x - second_pos.x)
    dy = abs(first_pos.y - second_pos.y)
    dx = min(dx, SCREEN_WIDTH - dx)
    dy = min(dy, SCREEN_HEIGHT - dy)
    return dx * dx + dy * dy <= (first_radius + second_radius) ** 2
