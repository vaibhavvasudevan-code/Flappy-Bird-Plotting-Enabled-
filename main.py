import pygame
import random
import math
import matplotlib.pyplot as plt
from enum import Enum
import time

# Initialize Pygame
pygame.init()

# Game constants
SCREEN_WIDTH = 600
SCREEN_HEIGHT = 800
FPS = 60
GRAVITY = 0.5
JUMP_STRENGTH = -10
PIPE_WIDTH = 80
PIPE_GAP = 200
PIPE_VELOCITY = -4
GROUND_HEIGHT = 100

# Colors
SKY_BLUE = (135, 206, 235)
NIGHT_BLUE = (25, 25, 112)
GROUND_GREEN = (34, 139, 34)
PIPE_GREEN = (46, 125, 50)
BIRD_YELLOW = (255, 215, 0)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (220, 20, 60)
DARK_GREEN = (0, 100, 0)
GOLD = (255, 215, 0)
PURPLE = (147, 0, 211)
ORANGE = (255, 165, 0)
CYAN = (0, 255, 255)


class PowerUpType(Enum):
    SHIELD = 1
    SLOW_TIME = 2
    TINY_BIRD = 3
    DOUBLE_POINTS = 4
    MAGNET = 5


class Particle:
    def __init__(self, x, y, vx, vy, color, lifetime):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.lifetime = lifetime
        self.age = 0

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.2  # gravity effect
        self.age += 1

    def draw(self, screen):
        alpha = 1 - (self.age / self.lifetime)
        size = int(5 * alpha)
        if size > 0:
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), size)


class Bird:
    def __init__(self):
        self.x = 100
        self.y = SCREEN_HEIGHT // 2
        self.velocity = 0
        self.radius = 20
        self.angle = 0
        self.trajectory = []
        self.time = 0
        self.shield_time = 0
        self.tiny_time = 0
        self.trail = []
        self.flap_animation = 0

    def jump(self):
        self.velocity = JUMP_STRENGTH
        self.flap_animation = 10

    def update(self):
        self.velocity += GRAVITY
        self.y += self.velocity

        # Update angle based on velocity
        self.angle = -self.velocity * 3
        self.angle = max(-90, min(45, self.angle))

        # Record position for trajectory
        self.trajectory.append((self.x, self.y, self.time))
        self.time += 1

        # Update power-up timers
        if self.shield_time > 0:
            self.shield_time -= 1
        if self.tiny_time > 0:
            self.tiny_time -= 1

        # Update trail
        self.trail.append((self.x, self.y))
        if len(self.trail) > 10:
            self.trail.pop(0)

        # Update flap animation
        if self.flap_animation > 0:
            self.flap_animation -= 1

    def get_radius(self):
        return 12 if self.tiny_time > 0 else self.radius

    def draw(self, screen):
        radius = self.get_radius()

        # Draw trail
        for i, (tx, ty) in enumerate(self.trail):
            alpha = i / len(self.trail)
            color = (255, int(215 * alpha), 0)
            pygame.draw.circle(screen, color, (int(tx), int(ty)), int(radius * alpha * 0.5))

        # Draw shield
        if self.shield_time > 0:
            pygame.draw.circle(screen, CYAN, (int(self.x), int(self.y)), radius + 10, 3)
            # Shield sparkles
            for i in range(3):
                angle = (self.time * 5 + i * 120) % 360
                sparkle_x = self.x + (radius + 10) * math.cos(math.radians(angle))
                sparkle_y = self.y + (radius + 10) * math.sin(math.radians(angle))
                pygame.draw.circle(screen, WHITE, (int(sparkle_x), int(sparkle_y)), 2)

        # Draw bird body
        color = PURPLE if self.tiny_time > 0 else BIRD_YELLOW
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), radius)

        # Draw bird beak
        beak_length = 10 if self.tiny_time > 0 else 15
        beak_points = [
            (self.x + radius, self.y),
            (self.x + radius + beak_length, self.y - 5),
            (self.x + radius + beak_length, self.y + 5)
        ]
        pygame.draw.polygon(screen, (255, 140, 0), beak_points)

        # Draw eye
        eye_size = 4 if self.tiny_time > 0 else 6
        eye_x = self.x + 5
        eye_y = self.y - 5
        pygame.draw.circle(screen, WHITE, (int(eye_x), int(eye_y)), eye_size)
        pygame.draw.circle(screen, BLACK, (int(eye_x + 2), int(eye_y)), eye_size // 2)

        # Draw wing with flap animation
        wing_offset = -5 if self.flap_animation > 0 else 5
        wing_y = self.y + wing_offset
        wing_size = 10 if self.tiny_time > 0 else 15
        wing_points = [
            (self.x - 5, wing_y),
            (self.x - wing_size, wing_y - 10),
            (self.x - wing_size, wing_y + 10)
        ]
        pygame.draw.polygon(screen, (255, 200, 0), wing_points)


class Pipe:
    def __init__(self, x, pipe_type="normal"):
        self.x = x
        self.height = random.randint(150, SCREEN_HEIGHT - GROUND_HEIGHT - PIPE_GAP - 150)
        self.passed = False
        self.type = pipe_type
        self.movement_offset = 0
        self.movement_speed = 2
        self.has_coin = random.random() < 0.3
        self.coin_collected = False

    def update(self):
        self.x += PIPE_VELOCITY

        # Moving pipes
        if self.type == "moving":
            self.movement_offset = math.sin(self.x * 0.01) * 50

    def draw(self, screen):
        actual_height = self.height + self.movement_offset

        # Pipe color based on type
        color = PIPE_GREEN if self.type == "normal" else RED
        dark_color = DARK_GREEN if self.type == "normal" else (139, 0, 0)

        # Top pipe
        pygame.draw.rect(screen, color,
                         (self.x, 0, PIPE_WIDTH, actual_height))
        pygame.draw.rect(screen, dark_color,
                         (self.x, actual_height - 30, PIPE_WIDTH, 30))

        # Bottom pipe
        bottom_y = actual_height + PIPE_GAP
        pygame.draw.rect(screen, color,
                         (self.x, bottom_y, PIPE_WIDTH, SCREEN_HEIGHT - bottom_y - GROUND_HEIGHT))
        pygame.draw.rect(screen, dark_color,
                         (self.x, bottom_y, PIPE_WIDTH, 30))

        # Draw coin if exists
        if self.has_coin and not self.coin_collected:
            coin_x = self.x + PIPE_WIDTH // 2
            coin_y = actual_height + PIPE_GAP // 2
            # Animated coin
            coin_size = 15 + math.sin(pygame.time.get_ticks() * 0.005) * 3
            pygame.draw.circle(screen, GOLD, (int(coin_x), int(coin_y)), int(coin_size))
            pygame.draw.circle(screen, ORANGE, (int(coin_x), int(coin_y)), int(coin_size), 3)

    def collides_with(self, bird):
        radius = bird.get_radius()
        if (bird.x + radius > self.x and
                bird.x - radius < self.x + PIPE_WIDTH):
            actual_height = self.height + self.movement_offset
            if (bird.y - radius < actual_height or
                    bird.y + radius > actual_height + PIPE_GAP):
                return True
        return False

    def collect_coin(self, bird):
        if self.has_coin and not self.coin_collected:
            coin_x = self.x + PIPE_WIDTH // 2
            actual_height = self.height + self.movement_offset
            coin_y = actual_height + PIPE_GAP // 2

            distance = math.sqrt((bird.x - coin_x) ** 2 + (bird.y - coin_y) ** 2)
            if distance < 30:
                self.coin_collected = True
                return True
        return False


class PowerUp:
    def __init__(self, x, y, power_type):
        self.x = x
        self.y = y
        self.type = power_type
        self.collected = False
        self.float_offset = 0

    def update(self):
        self.x += PIPE_VELOCITY
        self.float_offset = math.sin(pygame.time.get_ticks() * 0.003) * 5

    def draw(self, screen):
        if not self.collected:
            y = self.y + self.float_offset

            if self.type == PowerUpType.SHIELD:
                # Shield icon
                pygame.draw.circle(screen, CYAN, (int(self.x), int(y)), 20, 3)
                pygame.draw.polygon(screen, CYAN, [
                    (self.x, y - 10),
                    (self.x - 10, y + 5),
                    (self.x + 10, y + 5)
                ])
            elif self.type == PowerUpType.SLOW_TIME:
                # Clock icon
                pygame.draw.circle(screen, WHITE, (int(self.x), int(y)), 20)
                pygame.draw.circle(screen, BLACK, (int(self.x), int(y)), 20, 3)
                pygame.draw.line(screen, BLACK, (self.x, y), (self.x, y - 10), 3)
                pygame.draw.line(screen, BLACK, (self.x, y), (self.x + 7, y + 5), 3)
            elif self.type == PowerUpType.TINY_BIRD:
                # Small bird icon
                pygame.draw.circle(screen, PURPLE, (int(self.x), int(y)), 12)
                pygame.draw.circle(screen, WHITE, (int(self.x - 5), int(y - 5)), 3)
            elif self.type == PowerUpType.DOUBLE_POINTS:
                # x2 icon
                text = pygame.font.Font(None, 24).render("x2", True, GOLD)
                screen.blit(text, (self.x - 10, y - 10))
            elif self.type == PowerUpType.MAGNET:
                # Magnet icon
                pygame.draw.arc(screen, RED, (self.x - 15, y - 15, 30, 30), 0, math.pi, 8)
                pygame.draw.rect(screen, RED, (self.x - 15, y, 8, 10))
                pygame.draw.rect(screen, SKY_BLUE, (self.x + 7, y, 8, 10))

    def collides_with(self, bird):
        distance = math.sqrt((bird.x - self.x) ** 2 + (bird.y - self.y) ** 2)
        return distance < 30


class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Super Flappy Bird Deluxe")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 48)
        self.small_font = pygame.font.Font(None, 36)
        self.tiny_font = pygame.font.Font(None, 24)
        self.reset()

    def reset(self):
        self.bird = Bird()
        self.pipes = []
        self.power_ups = []
        self.particles = []
        self.score = 0
        self.coins = 0
        self.game_over = False
        self.running = True
        self.slow_time = 0
        self.double_points = 0
        self.magnet_active = 0
        self.combo = 0
        self.last_score_time = 0
        self.day_night_cycle = 0
        self.clouds = [(random.randint(0, SCREEN_WIDTH), random.randint(50, 200))
                       for _ in range(5)]
        self.stars = [(random.randint(0, SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT - GROUND_HEIGHT))
                      for _ in range(50)]

    def create_particles(self, x, y, color, count=10):
        for _ in range(count):
            vx = random.uniform(-5, 5)
            vy = random.uniform(-5, 5)
            lifetime = random.randint(20, 40)
            self.particles.append(Particle(x, y, vx, vy, color, lifetime))

    def draw_background(self):
        # Day/night cycle
        self.day_night_cycle = (self.day_night_cycle + 0.1) % 360
        night_factor = (math.sin(math.radians(self.day_night_cycle)) + 1) / 2

        # Sky gradient with day/night
        for i in range(SCREEN_HEIGHT - GROUND_HEIGHT):
            day_color = (
                135 + (i * 20) // SCREEN_HEIGHT,
                206 - (i * 50) // SCREEN_HEIGHT,
                235 - (i * 50) // SCREEN_HEIGHT
            )
            night_color = (
                25 + (i * 10) // SCREEN_HEIGHT,
                25 + (i * 10) // SCREEN_HEIGHT,
                112 - (i * 30) // SCREEN_HEIGHT
            )
            color = tuple(int(d * (1 - night_factor) + n * night_factor)
                          for d, n in zip(day_color, night_color))
            pygame.draw.line(self.screen, color, (0, i), (SCREEN_WIDTH, i))

        # Stars at night
        if night_factor > 0.3:
            for star_x, star_y in self.stars:
                star_brightness = random.randint(150, 255)
                star_color = (star_brightness,) * 3
                pygame.draw.circle(self.screen, star_color, (star_x, star_y), 1)

        # Clouds
        cloud_color = tuple(int(255 * (1 - night_factor * 0.5)) for _ in range(3))
        for cloud_x, cloud_y in self.clouds:
            pygame.draw.ellipse(self.screen, cloud_color, (cloud_x, cloud_y, 80, 40))
            pygame.draw.ellipse(self.screen, cloud_color, (cloud_x + 20, cloud_y - 10, 60, 35))
            pygame.draw.ellipse(self.screen, cloud_color, (cloud_x + 40, cloud_y, 70, 35))

        # Ground
        pygame.draw.rect(self.screen, GROUND_GREEN,
                         (0, SCREEN_HEIGHT - GROUND_HEIGHT, SCREEN_WIDTH, GROUND_HEIGHT))

        # Ground details
        for x in range(0, SCREEN_WIDTH, 40):
            pygame.draw.line(self.screen, DARK_GREEN,
                             (x, SCREEN_HEIGHT - GROUND_HEIGHT),
                             (x + 20, SCREEN_HEIGHT - GROUND_HEIGHT + 20), 3)

    def draw_ui(self):
        # Score with combo
        score_text = f"{self.score}"
        if self.combo > 1:
            score_text += f" x{self.combo}"
        score_surface = self.font.render(score_text, True, WHITE)
        score_rect = score_surface.get_rect(center=(SCREEN_WIDTH // 2, 100))

        # Draw shadow
        shadow_surface = self.font.render(score_text, True, BLACK)
        shadow_rect = shadow_surface.get_rect(center=(SCREEN_WIDTH // 2 + 3, 103))
        self.screen.blit(shadow_surface, shadow_rect)
        self.screen.blit(score_surface, score_rect)

        # Coin counter
        coin_text = self.small_font.render(f"Coins: {self.coins}", True, GOLD)
        self.screen.blit(coin_text, (10, 10))

        # Power-up indicators
        y_offset = 50
        if self.bird.shield_time > 0:
            shield_text = self.tiny_font.render(f"Shield: {self.bird.shield_time // 60}s", True, CYAN)
            self.screen.blit(shield_text, (10, y_offset))
            y_offset += 25

        if self.slow_time > 0:
            slow_text = self.tiny_font.render(f"Slow-Mo: {self.slow_time // 60}s", True, WHITE)
            self.screen.blit(slow_text, (10, y_offset))
            y_offset += 25

        if self.double_points > 0:
            double_text = self.tiny_font.render(f"Double Points: {self.double_points // 60}s", True, GOLD)
            self.screen.blit(double_text, (10, y_offset))
            y_offset += 25

        if self.bird.tiny_time > 0:
            tiny_text = self.tiny_font.render(f"Tiny Bird: {self.bird.tiny_time // 60}s", True, PURPLE)
            self.screen.blit(tiny_text, (10, y_offset))

    def draw_game_over(self):
        # Semi-transparent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))

        # Game over text
        game_over_text = self.font.render("GAME OVER", True, RED)
        game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 100))
        self.screen.blit(game_over_text, game_over_rect)

        # Stats
        score_text = self.small_font.render(f"Score: {self.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 30))
        self.screen.blit(score_text, score_rect)

        coins_text = self.small_font.render(f"Coins: {self.coins}", True, GOLD)
        coins_rect = coins_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 10))
        self.screen.blit(coins_text, coins_rect)

        # Instructions
        restart_text = self.small_font.render("Press SPACE to restart", True, WHITE)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60))
        self.screen.blit(restart_text, restart_rect)

        plot_text = self.small_font.render("Press P to see trajectory", True, WHITE)
        plot_rect = plot_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 100))
        self.screen.blit(plot_text, plot_rect)

    def plot_trajectory(self):
        if not self.bird.trajectory:
            return

        # Extract x, y coordinates
        times = [t for _, _, t in self.bird.trajectory]
        y_positions = [SCREEN_HEIGHT - y for _, y, _ in self.bird.trajectory]  # Invert Y axis

        # Create figure with dark theme
        plt.style.use('dark_background')
        fig, ax = plt.subplots(figsize=(12, 8))

        # Plot trajectory
        ax.plot(times, y_positions, 'y-', linewidth=2, label='Bird Path')

        # Ground line
        ax.axhline(y=GROUND_HEIGHT, color='green', linestyle='--', linewidth=2, label='Ground')

        # Ceiling line
        ax.axhline(y=SCREEN_HEIGHT, color='red', linestyle='--', linewidth=1, label='Ceiling')

        # Customize plot
        ax.set_xlabel('Time (frames)', fontsize=14)
        ax.set_ylabel('Height', fontsize=14)
        ax.set_title('Flappy Bird Trajectory', fontsize=18, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.legend()

        # Set limits
        ax.set_xlim(0, max(times) + 10)
        ax.set_ylim(0, SCREEN_HEIGHT)

        # Add score annotation
        stats_text = f'Final Score: {self.score}\nCoins Collected: {self.coins}'
        ax.text(0.02, 0.98, stats_text,
                transform=ax.transAxes, fontsize=16,
                verticalalignment='top',
                bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.5))

        plt.tight_layout()
        plt.show()

    def run(self):
        pipe_timer = 0
        power_up_timer = 0

        while self.running:
            # Time factor for slow motion
            time_factor = 0.3 if self.slow_time > 0 else 1.0

            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        if not self.game_over:
                            self.bird.jump()
                            self.create_particles(self.bird.x, self.bird.y, BIRD_YELLOW, 5)
                        else:
                            self.reset()
                    elif event.key == pygame.K_p and self.game_over:
                        self.plot_trajectory()

            if not self.game_over:
                # Update bird with time factor
                if time_factor == 1.0:
                    self.bird.update()
                elif pygame.time.get_ticks() % int(1 / time_factor) == 0:
                    self.bird.update()

                # Update power-up timers
                if self.slow_time > 0:
                    self.slow_time -= 1
                if self.double_points > 0:
                    self.double_points -= 1
                if self.magnet_active > 0:
                    self.magnet_active -= 1

                # Update combo
                if pygame.time.get_ticks() - self.last_score_time > 3000:
                    self.combo = 0

                # Spawn pipes
                pipe_timer += time_factor
                if pipe_timer > 90:
                    pipe_type = "moving" if random.random() < 0.3 else "normal"
                    self.pipes.append(Pipe(SCREEN_WIDTH, pipe_type))
                    pipe_timer = 0

                # Spawn power-ups
                power_up_timer += time_factor
                if power_up_timer > 300:  # Every 5 seconds
                    power_type = random.choice(list(PowerUpType))
                    power_y = random.randint(200, SCREEN_HEIGHT - GROUND_HEIGHT - 200)
                    self.power_ups.append(PowerUp(SCREEN_WIDTH, power_y, power_type))
                    power_up_timer = 0

                # Update pipes
                for pipe in self.pipes[:]:
                    if time_factor == 1.0:
                        pipe.update()
                    elif pygame.time.get_ticks() % int(1 / time_factor) == 0:
                        pipe.update()

                    # Check collision
                    if pipe.collides_with(self.bird):
                        if self.bird.shield_time > 0:
                            self.bird.shield_time = 0
                            self.create_particles(self.bird.x, self.bird.y, CYAN, 20)
                        else:
                            self.game_over = True
                            self.create_particles(self.bird.x, self.bird.y, RED, 30)

                    # Check coin collection
                    if pipe.collect_coin(self.bird):
                        self.coins += 1
                        self.create_particles(pipe.x + PIPE_WIDTH // 2,
                                              pipe.height + PIPE_GAP // 2, GOLD, 15)

                        # Magnet effect
                        if self.magnet_active > 0:
                            self.coins += 1  # Double coins with magnet

                    # Update score
                    if not pipe.passed and pipe.x + PIPE_WIDTH < self.bird.x:
                        pipe.passed = True
                        points = 2 if self.double_points > 0 else 1
                        self.score += points * max(1, self.combo)
                        self.combo += 1
                        self.last_score_time = pygame.time.get_ticks()

                    # Remove off-screen pipes
                    if pipe.x + PIPE_WIDTH < 0:
                        self.pipes.remove(pipe)

                # Update power-ups
                for power_up in self.power_ups[:]:
                    if time_factor == 1.0:
                        power_up.update()
                    elif pygame.time.get_ticks() % int(1 / time_factor) == 0:
                        power_up.update()

                    # Check collection
                    if power_up.collides_with(self.bird):
                        power_up.collected = True
                        self.create_particles(power_up.x, power_up.y, WHITE, 20)

                        if power_up.type == PowerUpType.SHIELD:
                            self.bird.shield_time = 300  # 5 seconds
                        elif power_up.type == PowerUpType.SLOW_TIME:
                            self.slow_time = 180  # 3 seconds
                        elif power_up.type == PowerUpType.TINY_BIRD:
                            self.bird.tiny_time = 300  # 5 seconds
                        elif power_up.type == PowerUpType.DOUBLE_POINTS:
                            self.double_points = 300  # 5 seconds
                        elif power_up.type == PowerUpType.MAGNET:
                            self.magnet_active = 300  # 5 seconds

                        self.power_ups.remove(power_up)

                    # Remove off-screen power-ups
                    if power_up.x < -50:
                        self.power_ups.remove(power_up)

                # Update particles
                for particle in self.particles[:]:
                    particle.update()
                    if particle.age > particle.lifetime:
                        self.particles.remove(particle)

                # Check boundaries
                if (self.bird.y + self.bird.get_radius() > SCREEN_HEIGHT - GROUND_HEIGHT or
                        self.bird.y - self.bird.get_radius() < 0):
                    if self.bird.shield_time > 0:
                        self.bird.shield_time = 0
                        self.bird.velocity = -self.bird.velocity * 0.5
                        self.create_particles(self.bird.x, self.bird.y, CYAN, 20)
                    else:
                        self.game_over = True
                        self.create_particles(self.bird.x, self.bird.y, RED, 30)

                # Update clouds
                cloud_speed = PIPE_VELOCITY * 0.25 * time_factor
                self.clouds = [(x + cloud_speed if x > -100 else SCREEN_WIDTH + random.randint(0, 100), y)
                               for x, y in self.clouds]

            # Draw everything
            self.draw_background()

            # Draw particles
            for particle in self.particles:
                particle.draw(self.screen)

            # Draw pipes
            for pipe in self.pipes:
                pipe.draw(self.screen)

            # Draw power-ups
            for power_up in self.power_ups:
                power_up.draw(self.screen)

            self.bird.draw(self.screen)
            self.draw_ui()

            if self.game_over:
                self.draw_game_over()

            pygame.display.flip()
            self.clock.tick(FPS)

        pygame.quit()


if __name__ == "__main__":
    game = Game()
    game.run()