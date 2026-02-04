#!/usr/bin/env python3
"""
AIR FORCE - A Python recreation of the classic DOS BASIC game
Original game from the DosBasicGames repository

Controls:
- UP ARROW: Move up
- DOWN ARROW: Move down
- RIGHT ARROW: Speed up (temporary burst)
- LEFT ARROW: Slow down (temporary)
- ESC: Quit game
- P: Pause game

Cheat codes (type during gameplay):
- LIFE: +1 life (max 9)
- FULL: Set lives to 9
- FAST: Increase speed
- SLOW: Decrease speed
- NEXT: Skip to next scene
- GHOST: Invincibility on
- ALIVE: Invincibility off
- WIN: Instant victory
"""

import pygame
import random
import math
import sys

# Initialize Pygame
pygame.init()

# Screen dimensions (matching original 640x350 EGA mode, scaled up)
SCREEN_WIDTH = 640
SCREEN_HEIGHT = 350
SCALE = 2
DISPLAY_WIDTH = SCREEN_WIDTH * SCALE
DISPLAY_HEIGHT = SCREEN_HEIGHT * SCALE

# Colors (EGA palette approximation)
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

# Game constants
HUD_HEIGHT = 30
PLAY_AREA_TOP = HUD_HEIGHT
PLAY_AREA_BOTTOM = SCREEN_HEIGHT - 10
BASE_SPEED = 0.5
PLAYER_VERTICAL_SPEED = 3


class Plane:
    """Player's plane"""
    def __init__(self):
        self.reset()

    def reset(self):
        self.x = 0
        self.y = 150
        self.width = 45
        self.height = 34

    def draw(self, surface):
        # Draw plane body
        pygame.draw.polygon(surface, LIGHT_CYAN, [
            (self.x + 5, self.y + 17),  # nose
            (self.x + 45, self.y + 12),  # top back
            (self.x + 45, self.y + 22),  # bottom back
        ])
        # Cockpit
        pygame.draw.ellipse(surface, LIGHT_BLUE, (self.x + 15, self.y + 13, 12, 8))
        # Wing
        pygame.draw.polygon(surface, CYAN, [
            (self.x + 20, self.y + 17),
            (self.x + 35, self.y + 5),
            (self.x + 40, self.y + 5),
            (self.x + 35, self.y + 17),
        ])
        pygame.draw.polygon(surface, CYAN, [
            (self.x + 20, self.y + 17),
            (self.x + 35, self.y + 29),
            (self.x + 40, self.y + 29),
            (self.x + 35, self.y + 17),
        ])
        # Tail
        pygame.draw.polygon(surface, LIGHT_CYAN, [
            (self.x + 40, self.y + 8),
            (self.x + 45, self.y + 2),
            (self.x + 45, self.y + 12),
        ])

    def get_collision_points(self):
        """Return points to check for collision"""
        return [
            (self.x, self.y + 17),        # nose
            (self.x + 18, self.y),        # top
            (self.x + 18, self.y + 34),   # bottom
            (self.x + 45, self.y + 17),   # tail
        ]


class Enemy:
    """Enemy plane"""
    def __init__(self, enemy_type=1):
        self.x = 590
        self.y = random.randint(50, 280)
        self.width = 40
        self.height = 34
        self.active = False
        self.enemy_type = enemy_type
        self.vertical_direction = 0

    def draw(self, surface):
        if not self.active:
            return
        color = LIGHT_RED if self.enemy_type == 1 else LIGHT_MAGENTA
        # Draw enemy plane (facing left)
        pygame.draw.polygon(surface, color, [
            (self.x + 40, self.y + 17),  # nose (facing left)
            (self.x, self.y + 12),
            (self.x, self.y + 22),
        ])
        # Cockpit
        pygame.draw.ellipse(surface, RED, (self.x + 18, self.y + 13, 12, 8))
        # Wings
        pygame.draw.polygon(surface, RED if self.enemy_type == 1 else MAGENTA, [
            (self.x + 25, self.y + 17),
            (self.x + 10, self.y + 5),
            (self.x + 5, self.y + 5),
            (self.x + 15, self.y + 17),
        ])
        pygame.draw.polygon(surface, RED if self.enemy_type == 1 else MAGENTA, [
            (self.x + 25, self.y + 17),
            (self.x + 10, self.y + 29),
            (self.x + 5, self.y + 29),
            (self.x + 15, self.y + 17),
        ])

    def update(self, speed, obstacles):
        if not self.active:
            return
        self.x -= speed
        self.y += self.vertical_direction

        # Simple AI: avoid obstacles
        for obs in obstacles:
            if obs.x - 50 < self.x < obs.x + obs.width:
                if self.y < obs.y:
                    self.vertical_direction = -2
                elif self.y > obs.y + obs.height:
                    self.vertical_direction = 2
                else:
                    self.vertical_direction = random.choice([-3, 3])
                break
        else:
            self.vertical_direction *= 0.9

        # Boundary check
        if self.y < PLAY_AREA_TOP + 10:
            self.vertical_direction = 2
        if self.y > PLAY_AREA_BOTTOM - 40:
            self.vertical_direction = -2

        if self.x < -50:
            self.active = False


class Obstacle:
    """Generic obstacle class"""
    def __init__(self, x, y, width, height, obs_type="block"):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.obs_type = obs_type

    def draw(self, surface):
        if self.obs_type == "block":
            pygame.draw.rect(surface, BROWN, (self.x, self.y, self.width, self.height))
            pygame.draw.rect(surface, YELLOW, (self.x, self.y, self.width, self.height), 1)
        elif self.obs_type == "crystal":
            # Diamond shape
            cx, cy = self.x + self.width // 2, self.y + self.height // 2
            pygame.draw.polygon(surface, LIGHT_CYAN, [
                (cx, self.y),
                (self.x + self.width, cy),
                (cx, self.y + self.height),
                (self.x, cy)
            ])
            pygame.draw.polygon(surface, WHITE, [
                (cx, self.y),
                (self.x + self.width, cy),
                (cx, self.y + self.height),
                (self.x, cy)
            ], 1)
        elif self.obs_type == "stalactite":
            pygame.draw.polygon(surface, DARK_GRAY, [
                (self.x, self.y),
                (self.x + self.width, self.y),
                (self.x + self.width // 2, self.y + self.height)
            ])
        elif self.obs_type == "stalagmite":
            pygame.draw.polygon(surface, DARK_GRAY, [
                (self.x + self.width // 2, self.y),
                (self.x + self.width, self.y + self.height),
                (self.x, self.y + self.height)
            ])
        elif self.obs_type == "pillar":
            pygame.draw.rect(surface, LIGHT_GRAY, (self.x, self.y, self.width, self.height))
            pygame.draw.rect(surface, WHITE, (self.x, self.y, self.width, self.height), 1)
        elif self.obs_type == "laser_trap":
            # Cannon/trap at ceiling
            pygame.draw.rect(surface, DARK_GRAY, (self.x, self.y, self.width, 15))
            pygame.draw.circle(surface, RED, (self.x + self.width // 2, self.y + 15), 5)
        elif self.obs_type == "tree":
            # Tree trunk
            pygame.draw.rect(surface, BROWN, (self.x + 10, self.y + 20, 10, 30))
            # Tree top
            pygame.draw.polygon(surface, GREEN, [
                (self.x + 15, self.y),
                (self.x + 30, self.y + 25),
                (self.x, self.y + 25)
            ])
        elif self.obs_type == "rock":
            pygame.draw.ellipse(surface, DARK_GRAY, (self.x, self.y, self.width, self.height))
            pygame.draw.ellipse(surface, LIGHT_GRAY, (self.x, self.y, self.width, self.height), 1)

    def collides_with(self, points):
        """Check if any point is inside this obstacle"""
        for px, py in points:
            if self.x <= px <= self.x + self.width and self.y <= py <= self.y + self.height:
                return True
        return False


class Laser:
    """Laser beam from trap"""
    def __init__(self, x, start_y):
        self.x = x
        self.start_y = start_y
        self.end_y = start_y
        self.active = False
        self.extending = True
        self.width = 3

    def update(self):
        if self.active:
            if self.extending:
                self.end_y += 8
                if self.end_y > PLAY_AREA_BOTTOM:
                    self.extending = False
            else:
                self.end_y -= 8
                if self.end_y <= self.start_y:
                    self.active = False
                    self.extending = True

    def draw(self, surface):
        if self.active:
            pygame.draw.line(surface, RED, (self.x, self.start_y), (self.x, self.end_y), self.width)
            pygame.draw.line(surface, LIGHT_RED, (self.x + 1, self.start_y), (self.x + 1, self.end_y), 1)

    def collides_with(self, points):
        if not self.active:
            return False
        for px, py in points:
            if abs(px - self.x) < 5 and self.start_y <= py <= self.end_y:
                return True
        return False


class Explosion:
    """Explosion effect"""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 1
        self.max_radius = 25
        self.active = True
        self.growing = True

    def update(self):
        if self.growing:
            self.radius += 1
            if self.radius >= self.max_radius:
                self.growing = False
        else:
            self.radius -= 1
            if self.radius <= 0:
                self.active = False

    def draw(self, surface):
        if self.active:
            pygame.draw.circle(surface, YELLOW, (int(self.x), int(self.y)), self.radius)
            pygame.draw.circle(surface, RED, (int(self.x + 10), int(self.y - 5)), max(1, self.radius - 5))
            pygame.draw.circle(surface, LIGHT_RED, (int(self.x - 5), int(self.y + 5)), max(1, self.radius - 3))


class Game:
    """Main game class"""
    def __init__(self):
        self.screen = pygame.display.set_mode((DISPLAY_WIDTH, DISPLAY_HEIGHT))
        pygame.display.set_caption("AIR FORCE - Python Recreation")
        self.game_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 24)
        self.small_font = pygame.font.Font(None, 18)

        self.reset_game()

    def reset_game(self):
        self.player = Plane()
        self.enemy = Enemy()
        self.obstacles = []
        self.lasers = []
        self.explosions = []

        self.lives = 5
        self.scene = 1
        self.level = 1
        self.level_name = "THE OUTSIDE"
        self.speed = BASE_SPEED
        self.power = False  # Ghost mode
        self.paused = False
        self.game_over = False
        self.victory = False
        self.cheat_buffer = ""
        self.message = ""
        self.message_timer = 0

        self.laser_timer = 0

        self.setup_scene()

    def setup_scene(self):
        """Setup obstacles for current scene"""
        self.obstacles = []
        self.lasers = []
        self.player.x = 0
        self.enemy.active = False

        if self.level == 1:
            self.level_name = "THE OUTSIDE"
            if self.scene == 1:
                self.player.y = 150
                # Trees and blocks
                self.obstacles.append(Obstacle(300, 180, 30, 50, "tree"))
                self.obstacles.append(Obstacle(360, 180, 30, 50, "tree"))
                self.obstacles.append(Obstacle(330, 140, 25, 25, "block"))
                self.obstacles.append(Obstacle(330, 270, 25, 25, "block"))
                self.obstacles.append(Obstacle(520, PLAY_AREA_TOP, 60, 80, "pillar"))
            elif self.scene == 2:
                self.player.y = 50
                # Crystal maze
                for y in range(PLAY_AREA_TOP + 10, 100, 17):
                    self.obstacles.append(Obstacle(200, y, 15, 15, "crystal"))
                for y in range(170, PLAY_AREA_BOTTOM - 30, 17):
                    self.obstacles.append(Obstacle(200, y, 15, 15, "crystal"))
                self.obstacles.append(Obstacle(345, PLAY_AREA_TOP, 60, 80, "pillar"))
                # Wall of blocks at end
                for y in range(PLAY_AREA_TOP + 5, PLAY_AREA_BOTTOM - 30, 31):
                    self.obstacles.append(Obstacle(550, y, 20, 25, "block"))
            elif self.scene == 3:
                self.player.y = 125
                # Pillars
                for y in range(PLAY_AREA_TOP + 5, 180, 31):
                    self.obstacles.append(Obstacle(250, y, 15, 28, "pillar"))
                for y in range(160, PLAY_AREA_BOTTOM - 20, 31):
                    self.obstacles.append(Obstacle(100, y, 15, 28, "pillar"))
                for y in range(160, PLAY_AREA_BOTTOM - 20, 31):
                    self.obstacles.append(Obstacle(400, y, 15, 28, "pillar"))
                self.obstacles.append(Obstacle(440, PLAY_AREA_TOP, 60, 80, "pillar"))
            elif self.scene == 4:
                self.player.y = 150
                # Laser trap zone
                self.obstacles.append(Obstacle(250, PLAY_AREA_TOP + 5, 75, 175, "pillar"))
                self.obstacles.append(Obstacle(260, 280, 20, 60, "block"))
                self.obstacles.append(Obstacle(150, 170, 25, 25, "block"))
                # Laser traps
                for x in range(450, 530, 35):
                    self.obstacles.append(Obstacle(x, PLAY_AREA_TOP, 20, 15, "laser_trap"))
                    self.lasers.append(Laser(x + 10, PLAY_AREA_TOP + 15))
                self.obstacles.append(Obstacle(535, 140, 50, 70, "pillar"))
            elif self.scene == 5:
                self.player.y = 124
                # Stalactite field
                for y in range(PLAY_AREA_TOP + 5, 200, 40):
                    self.obstacles.append(Obstacle(230, y, 20, 35, "stalactite"))
                self.obstacles.append(Obstacle(230, 268, 20, 35, "stalactite"))
                self.obstacles.append(Obstacle(230, 300, 20, 35, "stalactite"))
                # Rocks at top
                for x in range(0, 200, 35):
                    self.obstacles.append(Obstacle(x, PLAY_AREA_TOP + 5, 25, 20, "rock"))
                for x in range(260, 560, 35):
                    self.obstacles.append(Obstacle(x, PLAY_AREA_TOP + 5, 25, 20, "rock"))
                # Wall at end
                self.obstacles.append(Obstacle(599, PLAY_AREA_TOP, 20, 100, "pillar"))
                for y in range(129, PLAY_AREA_BOTTOM - 20, 31):
                    self.obstacles.append(Obstacle(599, y, 20, 28, "pillar"))
                self.obstacles.append(Obstacle(350, 140, 50, 70, "pillar"))
                self.obstacles.append(Obstacle(460, 125, 25, 25, "block"))
            elif self.scene == 6:
                self.player.y = 150
                # Final scene with enemy
                self.enemy = Enemy(1)
                self.enemy.x = 590
                self.enemy.y = 160
                self.enemy.active = True
                self.obstacles.append(Obstacle(200, PLAY_AREA_TOP, 80, 60, "pillar"))
                self.obstacles.append(Obstacle(350, 140, 50, 70, "pillar"))
                # Crystal walls at end
                for y in range(50, 135, 18):
                    self.obstacles.append(Obstacle(572, y, 15, 15, "crystal"))
                for y in range(190, PLAY_AREA_BOTTOM - 40, 18):
                    self.obstacles.append(Obstacle(572, y, 15, 15, "crystal"))
            else:
                self.next_level()
                return
        elif self.level == 2:
            self.level_name = "THE CAVE"
            if self.scene == 1:
                self.player.y = 50
                self.obstacles.append(Obstacle(569, 70, 50, 60, "pillar"))
                self.obstacles.append(Obstacle(480, PLAY_AREA_TOP, 60, 80, "pillar"))
                self.obstacles.append(Obstacle(470, 140, 50, 70, "pillar"))
                self.obstacles.append(Obstacle(170, PLAY_AREA_TOP + 5, 25, 25, "block"))
                self.obstacles.append(Obstacle(228, PLAY_AREA_TOP + 5, 25, 25, "block"))
                for x in range(300, 450, 45):
                    self.obstacles.append(Obstacle(x, 200, 15, 15, "crystal"))
            elif self.scene == 2:
                self.player.y = 150
                # Cave with ground
                self.obstacles.append(Obstacle(0, PLAY_AREA_BOTTOM - 30, SCREEN_WIDTH, 30, "block"))
                # Stalactites
                for x in range(0, 620, 50):
                    self.obstacles.append(Obstacle(x, PLAY_AREA_TOP, 30, 40, "stalactite"))
                self.obstacles.append(Obstacle(155, 70, 20, 120, "pillar"))
                self.obstacles.append(Obstacle(400, 140, 50, 80, "pillar"))
                self.obstacles.append(Obstacle(290, 100, 25, 25, "block"))
            elif self.scene == 3:
                self.player.y = 150
                self.enemy = Enemy(1)
                self.enemy.x = 590
                self.enemy.y = 150
                self.enemy.active = True
                # Cave floor
                self.obstacles.append(Obstacle(0, PLAY_AREA_BOTTOM - 30, SCREEN_WIDTH, 30, "block"))
                # Stalactites
                for x in range(0, 620, 50):
                    self.obstacles.append(Obstacle(x, PLAY_AREA_TOP, 30, 40, "stalactite"))
                # Falling rocks
                self.obstacles.append(Obstacle(200, 150, 25, 20, "rock"))
                self.obstacles.append(Obstacle(350, 190, 25, 20, "rock"))
                self.obstacles.append(Obstacle(450, 80, 25, 20, "rock"))
                self.obstacles.append(Obstacle(100, 100, 25, 20, "rock"))
            elif self.scene == 4:
                self.player.y = 200
                # Rock rain scene (simplified)
                for x in range(10, 570, 56):
                    self.obstacles.append(Obstacle(x, PLAY_AREA_TOP + 5, 25, 20, "rock"))
                for x in range(50, 570, 56):
                    self.obstacles.append(Obstacle(x, PLAY_AREA_TOP + 46, 25, 20, "rock"))
            elif self.scene == 5:
                self.player.y = 150
                self.enemy = Enemy(1)
                self.enemy.x = 590
                self.enemy.y = 80
                self.enemy.active = True
                # Cave floor
                self.obstacles.append(Obstacle(0, PLAY_AREA_BOTTOM - 30, SCREEN_WIDTH, 30, "block"))
                # Rocks at ceiling
                for x in range(0, 600, 30):
                    self.obstacles.append(Obstacle(x, PLAY_AREA_TOP, 25, 25, "rock"))
                # Pillars
                self.obstacles.append(Obstacle(200, 90, 40, 60, "pillar"))
                for y in range(162, PLAY_AREA_BOTTOM - 60, 31):
                    self.obstacles.append(Obstacle(370, y, 25, 28, "pillar"))
            elif self.scene == 6:
                self.player.y = 220
                # Stalactites
                for x in range(0, 620, 50):
                    self.obstacles.append(Obstacle(x, PLAY_AREA_TOP, 30, 40, "stalactite"))
                # Blocks at bottom
                for x in range(0, 600, 58):
                    self.obstacles.append(Obstacle(x, PLAY_AREA_BOTTOM - 40, 50, 40, "block"))
                self.obstacles.append(Obstacle(195, 100, 50, 70, "pillar"))
                self.obstacles.append(Obstacle(500, 210, 25, 20, "rock"))
            elif self.scene == 7:
                self.player.y = 150
                self.enemy = Enemy(2)
                self.enemy.x = 590
                self.enemy.y = 80
                self.enemy.active = True
                # Cave floor and ceiling
                self.obstacles.append(Obstacle(0, PLAY_AREA_BOTTOM - 30, SCREEN_WIDTH, 30, "block"))
                for x in range(0, 620, 50):
                    self.obstacles.append(Obstacle(x, PLAY_AREA_TOP, 30, 25, "rock"))
                # Pillars
                for y in range(PLAY_AREA_TOP + 30, 200, 52):
                    self.obstacles.append(Obstacle(230, y, 20, 45, "pillar"))
                for y in range(192, PLAY_AREA_BOTTOM - 60, 52):
                    self.obstacles.append(Obstacle(400, y, 20, 45, "pillar"))
                self.obstacles.append(Obstacle(460, 100, 25, 20, "rock"))
            elif self.scene == 8:
                self.player.y = 150
                # Final cave scene
                self.obstacles.append(Obstacle(0, PLAY_AREA_BOTTOM - 20, SCREEN_WIDTH, 20, "block"))
                for x in range(0, 620, 50):
                    self.obstacles.append(Obstacle(x, PLAY_AREA_TOP, 30, 35, "stalactite"))
                # Exit structure
                self.obstacles.append(Obstacle(501, 97, 80, 50, "pillar"))
                self.obstacles.append(Obstacle(570, 180, 15, 15, "crystal"))
                self.obstacles.append(Obstacle(570, 198, 15, 15, "crystal"))
            else:
                self.next_level()
                return
        else:
            # Game complete
            self.victory = True

    def next_level(self):
        """Advance to next level"""
        self.level += 1
        self.scene = 1
        if self.level > 2:
            self.victory = True
        else:
            self.setup_scene()

    def next_scene(self):
        """Advance to next scene"""
        self.scene += 1
        self.setup_scene()

    def show_message(self, text, duration=120):
        """Show a message on screen"""
        self.message = text
        self.message_timer = duration

    def check_cheat(self, key):
        """Check for cheat codes"""
        self.cheat_buffer += key.upper()
        if len(self.cheat_buffer) > 10:
            self.cheat_buffer = self.cheat_buffer[-10:]

        if "LIFE" in self.cheat_buffer and self.lives < 9:
            self.lives += 1
            self.cheat_buffer = ""
            self.show_message("+1 LIFE!")
        elif "FULL" in self.cheat_buffer:
            self.lives = 9
            self.cheat_buffer = ""
            self.show_message("FULL LIVES!")
        elif "FAST" in self.cheat_buffer:
            self.speed = min(self.speed + 0.2, 2.0)
            self.cheat_buffer = ""
            self.show_message("SPEED UP!")
        elif "SLOW" in self.cheat_buffer:
            self.speed = max(self.speed - 0.2, 0.2)
            self.cheat_buffer = ""
            self.show_message("SLOW DOWN!")
        elif "NEXT" in self.cheat_buffer:
            self.cheat_buffer = ""
            self.next_scene()
            self.show_message("NEXT SCENE!")
        elif "GHOST" in self.cheat_buffer:
            self.power = True
            self.cheat_buffer = ""
            self.show_message("GHOST MODE ON!")
        elif "ALIVE" in self.cheat_buffer:
            self.power = False
            self.cheat_buffer = ""
            self.show_message("GHOST MODE OFF!")
        elif "WIN" in self.cheat_buffer:
            self.cheat_buffer = ""
            self.victory = True

    def handle_input(self):
        """Handle keyboard input"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.game_over or self.victory:
                        return False
                    self.game_over = True
                elif event.key == pygame.K_p:
                    self.paused = not self.paused
                elif event.key == pygame.K_RETURN and (self.game_over or self.victory):
                    self.reset_game()
                elif event.key == pygame.K_r and (self.game_over or self.victory):
                    self.reset_game()
                elif event.unicode and event.unicode.isalpha():
                    self.check_cheat(event.unicode)
        return True

    def update(self):
        """Update game state"""
        if self.paused or self.game_over or self.victory:
            return

        keys = pygame.key.get_pressed()

        # Player movement
        move_speed = self.speed
        vertical_move = 0

        if keys[pygame.K_UP]:
            vertical_move = -PLAYER_VERTICAL_SPEED * 3
        if keys[pygame.K_DOWN]:
            vertical_move = PLAYER_VERTICAL_SPEED * 3
        if keys[pygame.K_RIGHT]:
            move_speed = self.speed + 1.5
        if keys[pygame.K_LEFT]:
            move_speed = max(self.speed - 0.3, 0.1)

        self.player.y += vertical_move * 0.3
        self.player.x += move_speed

        # Keep player in bounds
        if self.player.y < PLAY_AREA_TOP + 5:
            self.explode_player()
        if self.player.y > PLAY_AREA_BOTTOM - 40:
            self.explode_player()

        # Check for scene completion
        if self.player.x > 573:
            self.next_scene()
            return

        # Update enemy
        if self.enemy.active:
            self.enemy.update(self.speed, self.obstacles)

        # Update lasers
        self.laser_timer += 1
        if self.laser_timer > 60:
            self.laser_timer = 0
            for laser in self.lasers:
                if not laser.active and random.random() < 0.5:
                    laser.active = True

        for laser in self.lasers:
            laser.update()

        # Update explosions
        for exp in self.explosions[:]:
            exp.update()
            if not exp.active:
                self.explosions.remove(exp)

        # Collision detection
        if not self.power:
            collision_points = self.player.get_collision_points()

            # Check obstacle collisions
            for obs in self.obstacles:
                if obs.collides_with(collision_points):
                    self.explode_player()
                    return

            # Check laser collisions
            for laser in self.lasers:
                if laser.collides_with(collision_points):
                    self.explode_player()
                    return

            # Check enemy collision
            if self.enemy.active:
                enemy_rect = pygame.Rect(self.enemy.x, self.enemy.y,
                                        self.enemy.width, self.enemy.height)
                for px, py in collision_points:
                    if enemy_rect.collidepoint(px, py):
                        self.explode_player()
                        return

        # Update message timer
        if self.message_timer > 0:
            self.message_timer -= 1
            if self.message_timer == 0:
                self.message = ""

    def explode_player(self):
        """Handle player explosion"""
        self.explosions.append(Explosion(self.player.x + 20, self.player.y + 17))
        self.lives -= 1
        if self.lives <= 0:
            self.game_over = True
        else:
            self.setup_scene()

    def draw(self):
        """Draw game"""
        self.game_surface.fill(BLACK)

        # Draw HUD
        pygame.draw.rect(self.game_surface, DARK_GRAY, (0, 0, SCREEN_WIDTH, HUD_HEIGHT))
        pygame.draw.rect(self.game_surface, WHITE, (0, 0, SCREEN_WIDTH, HUD_HEIGHT), 1)

        # Lives
        lives_text = self.font.render(f"LIVES: {self.lives}", True, YELLOW)
        self.game_surface.blit(lives_text, (10, 8))

        # Scene
        scene_text = self.font.render(f"SCENE: {self.scene}", True, YELLOW)
        self.game_surface.blit(scene_text, (SCREEN_WIDTH - 100, 8))

        # Level name
        level_text = self.font.render(self.level_name, True, WHITE)
        level_rect = level_text.get_rect(center=(SCREEN_WIDTH // 2, 15))
        self.game_surface.blit(level_text, level_rect)

        # Ghost mode indicator
        if self.power:
            ghost_text = self.small_font.render("GHOST", True, LIGHT_GREEN)
            self.game_surface.blit(ghost_text, (150, 10))

        # Draw obstacles
        for obs in self.obstacles:
            obs.draw(self.game_surface)

        # Draw lasers
        for laser in self.lasers:
            laser.draw(self.game_surface)

        # Draw enemy
        self.enemy.draw(self.game_surface)

        # Draw player (with transparency effect if ghost mode)
        if self.power and pygame.time.get_ticks() % 200 < 100:
            pass  # Skip drawing for flicker effect
        else:
            self.player.draw(self.game_surface)

        # Draw explosions
        for exp in self.explosions:
            exp.draw(self.game_surface)

        # Draw message
        if self.message:
            msg_text = self.font.render(self.message, True, LIGHT_GREEN)
            msg_rect = msg_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            pygame.draw.rect(self.game_surface, BLACK, msg_rect.inflate(20, 10))
            self.game_surface.blit(msg_text, msg_rect)

        # Draw paused overlay
        if self.paused:
            pause_text = self.font.render("PAUSED - Press P to continue", True, WHITE)
            pause_rect = pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            pygame.draw.rect(self.game_surface, BLACK, pause_rect.inflate(20, 10))
            self.game_surface.blit(pause_text, pause_rect)

        # Draw game over overlay
        if self.game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            self.game_surface.blit(overlay, (0, 0))

            go_text = self.font.render("GAME OVER", True, RED)
            go_rect = go_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 20))
            self.game_surface.blit(go_text, go_rect)

            restart_text = self.small_font.render("Press R to restart or ESC to quit", True, WHITE)
            restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
            self.game_surface.blit(restart_text, restart_rect)

        # Draw victory overlay
        if self.victory:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            self.game_surface.blit(overlay, (0, 0))

            win_text = self.font.render("VICTORY!", True, LIGHT_GREEN)
            win_rect = win_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 20))
            self.game_surface.blit(win_text, win_rect)

            restart_text = self.small_font.render("Press R to play again or ESC to quit", True, WHITE)
            restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
            self.game_surface.blit(restart_text, restart_rect)

        # Scale and display
        scaled = pygame.transform.scale(self.game_surface, (DISPLAY_WIDTH, DISPLAY_HEIGHT))
        self.screen.blit(scaled, (0, 0))
        pygame.display.flip()

    def run(self):
        """Main game loop"""
        running = True
        while running:
            running = self.handle_input()
            self.update()
            self.draw()
            self.clock.tick(60)

        pygame.quit()


def show_intro():
    """Show intro screen"""
    screen = pygame.display.set_mode((DISPLAY_WIDTH, DISPLAY_HEIGHT))
    pygame.display.set_caption("AIR FORCE - Python Recreation")
    font = pygame.font.Font(None, 48)
    small_font = pygame.font.Font(None, 28)
    tiny_font = pygame.font.Font(None, 22)

    intro_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))

    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                waiting = False

        intro_surface.fill(DARK_GRAY)
        pygame.draw.rect(intro_surface, WHITE, (10, 10, SCREEN_WIDTH - 20, SCREEN_HEIGHT - 20), 2)
        pygame.draw.rect(intro_surface, LIGHT_BLUE, (12, 12, SCREEN_WIDTH - 24, SCREEN_HEIGHT - 24), 1)

        # Title
        title = font.render('WELCOME TO "AIR FORCE"', True, YELLOW)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 40))
        intro_surface.blit(title, title_rect)

        # Description
        lines = [
            "THIS IS A FUN ARCADE FLIGHT GAME WHERE YOU ARE A TROOPER",
            "AND YOU MUST NAVIGATE THROUGH DANGEROUS ZONES.",
            "",
            "YOUR WAY WON'T BE EASY - YOU'LL FACE TRAPS,",
            "ENEMIES, LASERS, AND OBSTACLES!",
            "",
            "CONTROLS:",
            "  UP/DOWN ARROWS - Move up/down",
            "  LEFT/RIGHT ARROWS - Slow down/Speed up",
            "  P - Pause game",
            "  ESC - Quit",
            "",
            "TYPE CHEAT CODES DURING FLIGHT:",
            "  LIFE, FULL, FAST, SLOW, GHOST, WIN, NEXT",
            "",
            "PRESS ANY KEY TO START!"
        ]

        y = 75
        for line in lines:
            if line.startswith("CONTROLS:") or line.startswith("TYPE"):
                color = LIGHT_MAGENTA
                text = small_font.render(line, True, color)
            elif line.startswith("  "):
                color = LIGHT_GRAY
                text = tiny_font.render(line, True, color)
            elif line.startswith("PRESS"):
                color = LIGHT_RED
                text = small_font.render(line, True, color)
            else:
                color = GREEN
                text = tiny_font.render(line, True, color)
            intro_surface.blit(text, (30, y))
            y += 18

        # Draw a sample plane
        px, py = SCREEN_WIDTH - 100, 100
        pygame.draw.polygon(intro_surface, LIGHT_CYAN, [
            (px + 5, py + 17), (px + 45, py + 12), (px + 45, py + 22),
        ])
        pygame.draw.ellipse(intro_surface, LIGHT_BLUE, (px + 15, py + 13, 12, 8))

        scaled = pygame.transform.scale(intro_surface, (DISPLAY_WIDTH, DISPLAY_HEIGHT))
        screen.blit(scaled, (0, 0))
        pygame.display.flip()
        pygame.time.wait(50)


if __name__ == "__main__":
    show_intro()
    game = Game()
    game.run()
