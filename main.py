import pygame
import random
import math
import matplotlib.pyplot as plt
from collections import deque

pygame.init()

# Game constants
SCREEN_WIDTH = 600
SCREEN_HEIGHT = 800
FPS = 70
GRAVITY = 0.5
JUMP_STRENGTH = -10
PIPE_WIDTH = 80
PIPE_GAP = 200
PIPE_VELOCITY = -4
GROUND_HEIGHT = 100

# Colors
SKY_BLUE = (135, 206, 235)
GROUND_GREEN = (34, 139, 34)
PIPE_GREEN = (46, 125, 50)
BIRD_YELLOW = (255, 215, 0)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (220, 20, 60)
DARK_GREEN = (0, 100, 0)


class Bird:
    def __init__(self):
        self.x = 100
        self.y = SCREEN_HEIGHT // 2
        self.velocity = 0
        self.radius = 20
        self.angle = 0
        self.trajectory = []  # Store (x, y, time) tuples
        self.time = 0

    def jump(self):
        self.velocity = JUMP_STRENGTH

    def update(self):
        self.velocity += GRAVITY
        self.y += self.velocity

        # Update angle based on velocity
        self.angle = -self.velocity * 3
        self.angle = max(-90, min(45, self.angle))

        # Record position for trajectory
        self.trajectory.append((self.x, self.y, self.time))
        self.time += 1

    def draw(self, screen):
        # Draw bird body
        pygame.draw.circle(screen, BIRD_YELLOW, (int(self.x), int(self.y)), self.radius)

        # Draw bird beak
        beak_points = [
            (self.x + self.radius, self.y),
            (self.x + self.radius + 15, self.y - 5),
            (self.x + self.radius + 15, self.y + 5)
        ]
        pygame.draw.polygon(screen, (255, 140, 0), beak_points)

        # Draw eye
        eye_x = self.x + 5
        eye_y = self.y - 5
        pygame.draw.circle(screen, WHITE, (int(eye_x), int(eye_y)), 6)
        pygame.draw.circle(screen, BLACK, (int(eye_x + 2), int(eye_y)), 3)

        # Draw wing
        wing_y = self.y + 5
        wing_points = [
            (self.x - 5, wing_y),
            (self.x - 15, wing_y - 10),
            (self.x - 15, wing_y + 10)
        ]
        pygame.draw.polygon(screen, (255, 200, 0), wing_points)


class Pipe:
    def __init__(self, x):
        self.x = x
        self.height = random.randint(150, SCREEN_HEIGHT - GROUND_HEIGHT - PIPE_GAP - 150)
        self.passed = False

    def update(self):
        self.x += PIPE_VELOCITY

    def draw(self, screen):
        # Top pipe
        pygame.draw.rect(screen, PIPE_GREEN,
                         (self.x, 0, PIPE_WIDTH, self.height))
        pygame.draw.rect(screen, DARK_GREEN,
                         (self.x, self.height - 30, PIPE_WIDTH, 30))

        # Bottom pipe
        bottom_y = self.height + PIPE_GAP
        pygame.draw.rect(screen, PIPE_GREEN,
                         (self.x, bottom_y, PIPE_WIDTH, SCREEN_HEIGHT - bottom_y - GROUND_HEIGHT))
        pygame.draw.rect(screen, DARK_GREEN,
                         (self.x, bottom_y, PIPE_WIDTH, 30))

    def collides_with(self, bird):
        if (bird.x + bird.radius > self.x and
                bird.x - bird.radius < self.x + PIPE_WIDTH):
            if (bird.y - bird.radius < self.height or
                    bird.y + bird.radius > self.height + PIPE_GAP):
                return True
        return False


class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Flappy Bird with Trajectory")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 48)
        self.small_font = pygame.font.Font(None, 36)
        self.reset()

    def reset(self):
        self.bird = Bird()
        self.pipes = []
        self.score = 0
        self.game_over = False
        self.running = True
        self.clouds = [(random.randint(0, SCREEN_WIDTH), random.randint(50, 200))
                       for _ in range(5)]

    def draw_background(self):
        # Sky gradient
        for i in range(SCREEN_HEIGHT - GROUND_HEIGHT):
            color = (
                135 + (i * 20) // SCREEN_HEIGHT,
                206 - (i * 50) // SCREEN_HEIGHT,
                235 - (i * 50) // SCREEN_HEIGHT
            )
            pygame.draw.line(self.screen, color, (0, i), (SCREEN_WIDTH, i))

        # Clouds
        for cloud_x, cloud_y in self.clouds:
            pygame.draw.ellipse(self.screen, WHITE, (cloud_x, cloud_y, 80, 40))
            pygame.draw.ellipse(self.screen, WHITE, (cloud_x + 20, cloud_y - 10, 60, 35))
            pygame.draw.ellipse(self.screen, WHITE, (cloud_x + 40, cloud_y, 70, 35))

        # Ground
        pygame.draw.rect(self.screen, GROUND_GREEN,
                         (0, SCREEN_HEIGHT - GROUND_HEIGHT, SCREEN_WIDTH, GROUND_HEIGHT))

        # Ground details
        for x in range(0, SCREEN_WIDTH, 40):
            pygame.draw.line(self.screen, DARK_GREEN,
                             (x, SCREEN_HEIGHT - GROUND_HEIGHT),
                             (x + 20, SCREEN_HEIGHT - GROUND_HEIGHT + 20), 3)

    def draw_score(self):
        score_text = self.font.render(str(self.score), True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, 100))

        # Draw shadow
        shadow_text = self.font.render(str(self.score), True, BLACK)
        shadow_rect = shadow_text.get_rect(center=(SCREEN_WIDTH // 2 + 3, 103))
        self.screen.blit(shadow_text, shadow_rect)

        # Draw score
        self.screen.blit(score_text, score_rect)

    def draw_game_over(self):
        # Semi-transparent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))

        # Game over text
        game_over_text = self.font.render("GAME OVER", True, RED)
        game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(game_over_text, game_over_rect)

        # Final score
        score_text = self.small_font.render(f"Score: {self.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(score_text, score_rect)

        # Instructions
        restart_text = self.small_font.render("Press SPACE to restart", True, WHITE)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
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
        ax.text(0.02, 0.98, f'Final Score: {self.score}',
                transform=ax.transAxes, fontsize=16,
                verticalalignment='top',
                bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.5))

        plt.tight_layout()
        plt.show()

    def run(self):
        pipe_timer = 0

        while self.running:
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        if not self.game_over:
                            self.bird.jump()
                        else:
                            self.reset()
                    elif event.key == pygame.K_p and self.game_over:
                        self.plot_trajectory()

            if not self.game_over:
                # Update bird
                self.bird.update()

                # Spawn pipes
                pipe_timer += 1
                if pipe_timer > 90:
                    self.pipes.append(Pipe(SCREEN_WIDTH))
                    pipe_timer = 0

                # Update pipes
                for pipe in self.pipes[:]:
                    pipe.update()

                    # Check collision
                    if pipe.collides_with(self.bird):
                        self.game_over = True

                    # Update score
                    if not pipe.passed and pipe.x + PIPE_WIDTH < self.bird.x:
                        pipe.passed = True
                        self.score += 1

                    # Remove off-screen pipes
                    if pipe.x + PIPE_WIDTH < 0:
                        self.pipes.remove(pipe)

                # Check boundaries
                if (self.bird.y + self.bird.radius > SCREEN_HEIGHT - GROUND_HEIGHT or
                        self.bird.y - self.bird.radius < 0):
                    self.game_over = True

                # Update clouds
                self.clouds = [(x - 1 if x > -100 else SCREEN_WIDTH + random.randint(0, 100), y)
                               for x, y in self.clouds]

            # Draw everything
            self.draw_background()

            for pipe in self.pipes:
                pipe.draw(self.screen)

            self.bird.draw(self.screen)
            self.draw_score()

            if self.game_over:
                self.draw_game_over()

            pygame.display.flip()
            self.clock.tick(FPS)

        pygame.quit()


if __name__ == "__main__":
    game = Game()
    game.run()