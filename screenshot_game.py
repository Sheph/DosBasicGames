#!/usr/bin/env python3
"""
Screenshot capture script for AirForce game
"""

import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'

import pygame
import sys

# Initialize Pygame with dummy video
pygame.init()

# Screen dimensions
SCREEN_WIDTH = 640
SCREEN_HEIGHT = 350
SCALE = 2
DISPLAY_WIDTH = SCREEN_WIDTH * SCALE
DISPLAY_HEIGHT = SCREEN_HEIGHT * SCALE

# Colors
BLACK = (0, 0, 0)
BLUE = (0, 0, 170)
GREEN = (0, 170, 0)
CYAN = (0, 170, 170)
RED = (170, 0, 0)
MAGENTA = (170, 0, 170)
BROWN = (170, 85, 0)
LIGHT_GRAY = (170, 170, 170)
DARK_GRAY = (85, 85, 85)
LIGHT_BLUE = (85, 85, 255)
LIGHT_GREEN = (85, 255, 85)
LIGHT_CYAN = (85, 255, 255)
LIGHT_RED = (255, 85, 85)
LIGHT_MAGENTA = (255, 85, 255)
YELLOW = (255, 255, 85)
WHITE = (255, 255, 255)

HUD_HEIGHT = 30
PLAY_AREA_TOP = HUD_HEIGHT
PLAY_AREA_BOTTOM = SCREEN_HEIGHT - 10

# Create display
screen = pygame.display.set_mode((DISPLAY_WIDTH, DISPLAY_HEIGHT))
pygame.display.set_caption("AIR FORCE - Python Recreation")
game_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
font = pygame.font.Font(None, 24)
small_font = pygame.font.Font(None, 18)

def draw_plane(surface, x, y):
    """Draw player plane"""
    pygame.draw.polygon(surface, LIGHT_CYAN, [
        (x + 5, y + 17),
        (x + 45, y + 12),
        (x + 45, y + 22),
    ])
    pygame.draw.ellipse(surface, LIGHT_BLUE, (x + 15, y + 13, 12, 8))
    pygame.draw.polygon(surface, CYAN, [
        (x + 20, y + 17),
        (x + 35, y + 5),
        (x + 40, y + 5),
        (x + 35, y + 17),
    ])
    pygame.draw.polygon(surface, CYAN, [
        (x + 20, y + 17),
        (x + 35, y + 29),
        (x + 40, y + 29),
        (x + 35, y + 17),
    ])
    pygame.draw.polygon(surface, LIGHT_CYAN, [
        (x + 40, y + 8),
        (x + 45, y + 2),
        (x + 45, y + 12),
    ])

def draw_enemy(surface, x, y, enemy_type=1):
    """Draw enemy plane"""
    color = LIGHT_RED if enemy_type == 1 else LIGHT_MAGENTA
    pygame.draw.polygon(surface, color, [
        (x + 40, y + 17),
        (x, y + 12),
        (x, y + 22),
    ])
    pygame.draw.ellipse(surface, RED, (x + 18, y + 13, 12, 8))
    pygame.draw.polygon(surface, RED if enemy_type == 1 else MAGENTA, [
        (x + 25, y + 17),
        (x + 10, y + 5),
        (x + 5, y + 5),
        (x + 15, y + 17),
    ])
    pygame.draw.polygon(surface, RED if enemy_type == 1 else MAGENTA, [
        (x + 25, y + 17),
        (x + 10, y + 29),
        (x + 5, y + 29),
        (x + 15, y + 17),
    ])

def draw_obstacle(surface, x, y, width, height, obs_type):
    """Draw obstacle"""
    if obs_type == "block":
        pygame.draw.rect(surface, BROWN, (x, y, width, height))
        pygame.draw.rect(surface, YELLOW, (x, y, width, height), 1)
    elif obs_type == "crystal":
        cx, cy = x + width // 2, y + height // 2
        pygame.draw.polygon(surface, LIGHT_CYAN, [
            (cx, y), (x + width, cy), (cx, y + height), (x, cy)
        ])
        pygame.draw.polygon(surface, WHITE, [
            (cx, y), (x + width, cy), (cx, y + height), (x, cy)
        ], 1)
    elif obs_type == "stalactite":
        pygame.draw.polygon(surface, DARK_GRAY, [
            (x, y), (x + width, y), (x + width // 2, y + height)
        ])
    elif obs_type == "pillar":
        pygame.draw.rect(surface, LIGHT_GRAY, (x, y, width, height))
        pygame.draw.rect(surface, WHITE, (x, y, width, height), 1)
    elif obs_type == "tree":
        pygame.draw.rect(surface, BROWN, (x + 10, y + 20, 10, 30))
        pygame.draw.polygon(surface, GREEN, [
            (x + 15, y), (x + 30, y + 25), (x, y + 25)
        ])
    elif obs_type == "rock":
        pygame.draw.ellipse(surface, DARK_GRAY, (x, y, width, height))
        pygame.draw.ellipse(surface, LIGHT_GRAY, (x, y, width, height), 1)
    elif obs_type == "laser_trap":
        pygame.draw.rect(surface, DARK_GRAY, (x, y, width, 15))
        pygame.draw.circle(surface, RED, (x + width // 2, y + 15), 5)

def draw_laser(surface, x, start_y, end_y):
    """Draw laser beam"""
    pygame.draw.line(surface, RED, (x, start_y), (x, end_y), 3)
    pygame.draw.line(surface, LIGHT_RED, (x + 1, start_y), (x + 1, end_y), 1)

def create_screenshot():
    """Create a game screenshot"""
    game_surface.fill(BLACK)

    # Draw HUD
    pygame.draw.rect(game_surface, DARK_GRAY, (0, 0, SCREEN_WIDTH, HUD_HEIGHT))
    pygame.draw.rect(game_surface, WHITE, (0, 0, SCREEN_WIDTH, HUD_HEIGHT), 1)

    lives_text = font.render("LIVES: 5", True, YELLOW)
    game_surface.blit(lives_text, (10, 8))

    scene_text = font.render("SCENE: 4", True, YELLOW)
    game_surface.blit(scene_text, (SCREEN_WIDTH - 100, 8))

    level_text = font.render("THE OUTSIDE", True, WHITE)
    level_rect = level_text.get_rect(center=(SCREEN_WIDTH // 2, 15))
    game_surface.blit(level_text, level_rect)

    # Draw obstacles for scene 4 (laser trap zone)
    draw_obstacle(game_surface, 250, PLAY_AREA_TOP + 5, 75, 175, "pillar")
    draw_obstacle(game_surface, 260, 250, 20, 60, "block")
    draw_obstacle(game_surface, 150, 170, 25, 25, "block")

    # Laser traps
    for x in range(450, 530, 35):
        draw_obstacle(game_surface, x, PLAY_AREA_TOP, 20, 15, "laser_trap")

    # Active laser beam
    draw_laser(game_surface, 460, PLAY_AREA_TOP + 15, 200)

    draw_obstacle(game_surface, 535, 140, 50, 70, "pillar")

    # Draw some crystals
    for y in range(50, 130, 20):
        draw_obstacle(game_surface, 100, y, 15, 15, "crystal")

    # Draw trees
    draw_obstacle(game_surface, 380, 260, 30, 50, "tree")
    draw_obstacle(game_surface, 420, 280, 30, 50, "tree")

    # Draw rocks
    for x in range(50, 150, 40):
        draw_obstacle(game_surface, x, PLAY_AREA_BOTTOM - 25, 30, 20, "rock")

    # Draw player in action
    draw_plane(game_surface, 180, 140)

    # Draw enemy
    draw_enemy(game_surface, 500, 180, 1)

    # Draw title bar
    title_surface = pygame.Surface((SCREEN_WIDTH, 25))
    title_surface.fill((50, 50, 120))
    title_text = small_font.render("AIR FORCE - Python Recreation", True, WHITE)
    title_surface.blit(title_text, (SCREEN_WIDTH // 2 - title_text.get_width() // 2, 5))

    # Combine surfaces
    final_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT + 25))
    final_surface.blit(title_surface, (0, 0))
    final_surface.blit(game_surface, (0, 25))

    # Scale up
    scaled = pygame.transform.scale(final_surface, (DISPLAY_WIDTH, DISPLAY_HEIGHT + 50))

    # Save as JPG
    pygame.image.save(scaled, "/home/user/DosBasicGames/airforce_screenshot.jpg")
    print("Screenshot saved to /home/user/DosBasicGames/airforce_screenshot.jpg")

if __name__ == "__main__":
    create_screenshot()
    pygame.quit()
