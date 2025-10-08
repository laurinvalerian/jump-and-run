import pygame
import sys
import random

# Initialize Pygame
pygame.init()

# Set up the display
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Jump and Run")

# Set up the clock
clock = pygame.time.Clock()

# Define Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)

# Game Constants
PLAYER_WIDTH = 40
PLAYER_HEIGHT = 60
PLAYER_Y_START = SCREEN_HEIGHT - PLAYER_HEIGHT - 100
PLAYER_X_START = 100
PLATFORM_HEIGHT = 20
# Player Physics
GRAVITY = 0.8
JUMP_STRENGTH = 18

# Game Objects
# Player
player = pygame.Rect(PLAYER_X_START, PLAYER_Y_START, PLAYER_WIDTH, PLAYER_HEIGHT)
# Platforms
platforms = []

# Player Variables
player_velocity_y = 0
is_on_ground = False

# Game Variables
game_over = False
dying_animation_done = False
reset_score = 0

# Scrolling
camera_x = 0
scroll_speed = 4

# Platform Generation
world_boundary = 0

def generate_platforms(start_x):
    x = start_x 
    while x < start_x + SCREEN_WIDTH * 2:
        x += random.randint(20, 100)
        y = random.randint(SCREEN_HEIGHT - 150, SCREEN_HEIGHT - 20)
        width = random.randint(100, 200)
        platform = pygame.Rect(x, y, width, PLATFORM_HEIGHT)
        platforms.append(platform)
        x = platform.right
    return x

# Spawn Platform
spawn_platform = pygame.Rect(50, SCREEN_HEIGHT - 40, 400, PLATFORM_HEIGHT)
platforms.append(spawn_platform)

# Initial Platform
world_boundary = generate_platforms(spawn_platform.right)

# Main Game Loop
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and is_on_ground:
                player_velocity_y = -JUMP_STRENGTH
                is_on_ground = False
            if event.key == pygame.K_r and game_over:
                # Reset Game
                player.x = PLAYER_X_START
                player.y = PLAYER_Y_START
                player_velocity_y = 0
                camera_x = 0
                scroll_speed = 4
                platforms.clear()
                world_boundary = generate_platforms(spawn_platform.right)
                platforms.append(spawn_platform)
                game_over = False
                dying_animation_done = False
                reset_score = pygame.time.get_ticks()

    if not game_over:
        # Camera Movement
        camera_x = player.x - PLAYER_X_START

        # Apply Player Physics
        player_velocity_y += GRAVITY
        player.y += player_velocity_y

        # Player Movement
        player.x += scroll_speed
        is_on_ground = False

        # Increase Difficulty
        scroll_speed += 0.001

        # Collision Detection with Platforms
        for platform in platforms:
            if player.colliderect(platform):
                if player_velocity_y >= 0 and player.bottom >= platform.top and player.bottom <= platform.bottom:
                    player.bottom = platform.top
                    player_velocity_y = 0
                    is_on_ground = True
                    break

        # Check for Game Over
        if player.bottom > SCREEN_HEIGHT:
            game_over = True

        score = (pygame.time.get_ticks() - reset_score) // 1000
        
    # Platform Management
    # Generate new platforms if needed
    if camera_x + SCREEN_WIDTH * 1.5 > world_boundary:
        world_boundary = generate_platforms(world_boundary)

    # Remove off-screen platforms
    platforms = [p for p in platforms if p.right > camera_x]

    # Drawing
    screen.fill(BLACK)
    # Draw Player
    player_display_rect = player.copy()
    player_display_rect.x -= camera_x
    pygame.draw.rect(screen, WHITE, player_display_rect)

    # Draw Platforms
    for platform in platforms:
        platform_display_rect = platform.copy()
        platform_display_rect.x -= camera_x
        pygame.draw.rect(screen, WHITE, platform_display_rect)

    # Score Display
    score_font = pygame.font.Font(None, 120)
    score_text = score_font.render(f"{score}", True, WHITE)
    screen.blit(score_text, ((SCREEN_WIDTH - score_text.get_width()) // 2, 50))

    if game_over:
        if not dying_animation_done:
            # Dying Animation
            for i in range(3):
                pygame.draw.rect(screen, RED, player_display_rect)
                pygame.display.flip()
                pygame.time.delay(100)
                pygame.draw.rect(screen, WHITE, player_display_rect)
                pygame.display.flip()
                pygame.time.delay(100)
            dying_animation_done = True

        # Display Game Over Screen
        game_over_font = pygame.font.Font(None, 74)
        game_over_text = game_over_font.render("Game Over", True, RED)
        screen.blit(game_over_text, (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, SCREEN_HEIGHT // 2 - game_over_text.get_height() - 70 // 2))
        restart_font = pygame.font.Font(None, 56)
        restart_text = restart_font.render('Press "R" to Restart', True, RED)
        screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, SCREEN_HEIGHT // 2 - restart_text.get_height() // 2))

    # Update Display
    pygame.display.flip()

    # Cap the frame rate
    clock.tick(60)

# Clean up
pygame.quit()
sys.exit()  