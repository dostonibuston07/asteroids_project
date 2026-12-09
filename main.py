import random
import sys
import pygame

from settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, WINDOW_TITLE, BLACK, WHITE, GREEN,
    PANEL, START_LIVES, INITIAL_ASTEROIDS, ASTEROID_SPAWN_INTERVAL, SHIP_RADIUS,
    BULLET_RADIUS, EXPLOSION_DURATION, BACKGROUND_ASTEROID_SPEED,
    BACKGROUND_ASTEROID_ALPHA,
)
from entities import Ship, Asteroid, Explosion, circles_collide


class AsteroidsGame:
    """Управляет состояниями игры, событиями, столкновениями и отрисовкой."""

    def __init__(self):
        pygame.init()
        pygame.display.set_caption(WINDOW_TITLE)
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 34)
        self.large_font = pygame.font.Font(None, 76)
        self.small_font = pygame.font.Font(None, 24)
        self.running = True
        self.state = "menu"
        self.lives = START_LIVES
        self.score = 0
        self.ship = None
        self.asteroids = []
        self.bullets = []
        self.explosions = []
        self.spawn_timer = 0.0
        self.background_offset = 0.0
        self.stars = [
            (random.randrange(SCREEN_WIDTH), random.randrange(SCREEN_HEIGHT),
             random.choice((1, 1, 1, 2)))
            for _ in range(150)
        ]
        self.decor_asteroids = [
            (random.randrange(SCREEN_WIDTH), random.randrange(SCREEN_HEIGHT),
             random.randint(24, 55), random.uniform(0.7, 1.3))
            for _ in range(10)
        ]
        self.splash_rect = pygame.Rect(
            SCREEN_WIDTH // 2 - 205, SCREEN_HEIGHT // 2 - 95, 410, 190
        )

    def start_game(self):
        """Начинает новую партию и сбрасывает счёт и жизни."""
        self.lives = START_LIVES
        self.score = 0
        self.ship = Ship()
        self.asteroids = []
        self.bullets = []
        self.explosions = []
        self.spawn_timer = 0.0
        for _ in range(INITIAL_ASTEROIDS):
            self.asteroids.append(self.create_asteroid_away_from_ship())
        self.state = "playing"

    def create_asteroid_away_from_ship(self):
        """Создаёт астероид не слишком близко к точке появления корабля."""
        for _ in range(30):
            asteroid = Asteroid()
            if asteroid.position.distance_to(
                (SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2)
            ) > 150:
                return asteroid
        return Asteroid()

    def handle_events(self):
        """Обрабатывает закрытие окна, старт игры и нажатия клавиш."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.state in ("menu", "game_over") and self.splash_rect.collidepoint(event.pos):
                    self.start_game()
            elif event.type == pygame.KEYDOWN and self.state == "playing":
                if event.key == pygame.K_SPACE:
                    bullet = self.ship.shoot()
                    if bullet:
                        self.bullets.append(bullet)

    def update(self, dt):
        """Обновляет фон, игровые объекты, появление астероидов и столкновения."""
        self.background_offset = (
            self.background_offset + BACKGROUND_ASTEROID_SPEED * dt
        ) % SCREEN_WIDTH

        for explosion in self.explosions:
            explosion.update(dt)
        self.explosions = [item for item in self.explosions if item.life > 0]

        if self.state != "playing":
            return

        keys = pygame.key.get_pressed()
        self.ship.update(dt, keys)
        for asteroid in self.asteroids:
            asteroid.update(dt)
        for bullet in self.bullets:
            bullet.update(dt)
        self.bullets = [bullet for bullet in self.bullets if bullet.life > 0]

        self.spawn_timer += dt
        if self.spawn_timer >= ASTEROID_SPAWN_INTERVAL:
            self.spawn_timer = 0.0
            self.asteroids.append(self.create_asteroid_away_from_ship())

        self.check_collisions()

    def check_collisions(self):
        """Обрабатывает попадания ракет и столкновения корабля с астероидами."""
        bullets_to_remove = set()
        asteroids_to_remove = set()

        for bullet in self.bullets:
            for asteroid in self.asteroids:
                if id(asteroid) in asteroids_to_remove:
                    continue
                if circles_collide(
                    bullet.position, BULLET_RADIUS,
                    asteroid.position, asteroid.radius
                ):
                    bullets_to_remove.add(id(bullet))
                    asteroids_to_remove.add(id(asteroid))
                    self.explosions.append(Explosion(asteroid.position))
                    self.score += 1
                    break

        self.bullets = [b for b in self.bullets if id(b) not in bullets_to_remove]
        self.asteroids = [a for a in self.asteroids if id(a) not in asteroids_to_remove]

        if self.ship.invulnerable <= 0:
            for asteroid in self.asteroids:
                if circles_collide(
                    self.ship.position, SHIP_RADIUS,
                    asteroid.position, asteroid.radius
                ):
                    self.explosions.append(Explosion(asteroid.position))
                    self.asteroids.remove(asteroid)
                    self.lives -= 1
                    if self.lives <= 0:
                        self.state = "game_over"
                        self.ship = None
                        self.bullets.clear()
                        self.asteroids.clear()
                    else:
                        self.ship.respawn()
                    break

    def draw_background(self):
        """Рисует неподвижный звёздный фон и движущийся полупрозрачный слой."""
        self.screen.fill(BLACK)
        for x, y, radius in self.stars:
            pygame.draw.circle(self.screen, (95, 112, 160), (x, y), radius)

        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        for x, y, radius, speed_factor in self.decor_asteroids:
            shifted_x = (x - self.background_offset * speed_factor) % SCREEN_WIDTH
            pygame.draw.circle(
                overlay, (150, 165, 190, BACKGROUND_ASTEROID_ALPHA),
                (round(shifted_x), y), radius, width=2
            )
            pygame.draw.circle(
                overlay, (150, 165, 190, BACKGROUND_ASTEROID_ALPHA),
                (round(shifted_x - radius * 0.25), round(y - radius * 0.2)),
                max(3, radius // 5), width=1
            )
        self.screen.blit(overlay, (0, 0))

    def draw_hud(self):
        """Отображает количество жизней и набранные очки."""
        lives_text = self.font.render(f"Lives: {self.lives}", True, GREEN)
        score_text = self.font.render(f"Score: {self.score}", True, GREEN)
        self.screen.blit(lives_text, (25, 18))
        self.screen.blit(score_text, (SCREEN_WIDTH - score_text.get_width() - 25, 18))

    def draw_splash(self, game_over=False):
        """Рисует заставку; запуск разрешён только щелчком внутри её прямоугольника."""
        panel = pygame.Surface(self.splash_rect.size, pygame.SRCALPHA)
        panel.fill((30, 45, 105, 205))
        self.screen.blit(panel, self.splash_rect.topleft)
        pygame.draw.rect(self.screen, (100, 145, 255), self.splash_rect, 3)
        title = self.large_font.render("ASTEROIDS", True, WHITE)
        subtitle_text = "GAME OVER" if game_over else "CLICK TO START"
        subtitle = self.font.render(subtitle_text, True, (225, 235, 255))
        self.screen.blit(title, title.get_rect(
            center=(self.splash_rect.centerx, self.splash_rect.centery - 28)
        ))
        self.screen.blit(subtitle, subtitle.get_rect(
            center=(self.splash_rect.centerx, self.splash_rect.centery + 42)
        ))

    def draw(self):
        """Отрисовывает текущий кадр."""
        self.draw_background()
        self.draw_hud()

        if self.state == "playing":
            for asteroid in self.asteroids:
                asteroid.draw(self.screen)
            for bullet in self.bullets:
                bullet.draw(self.screen)
            keys = pygame.key.get_pressed()
            self.ship.draw(self.screen, thrust=keys[pygame.K_UP])
        for explosion in self.explosions:
            explosion.draw(self.screen)

        if self.state in ("menu", "game_over"):
            self.draw_splash(game_over=self.state == "game_over")

        pygame.display.flip()

    def run(self):
        """Главный цикл приложения."""
        while self.running:
            dt = min(self.clock.tick(FPS) / 1000.0, 0.05)
            self.handle_events()
            self.update(dt)
            self.draw()
        pygame.quit()
        sys.exit()


def main():
    """Точка входа в приложение."""
    AsteroidsGame().run()


if __name__ == "__main__":
    main()
