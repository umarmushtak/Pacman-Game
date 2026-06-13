import pygame
import sys
import math

# Initialize pygame
pygame.init()

# Constants
SCREEN_WIDTH = 900
SCREEN_HEIGHT = 950
BLACK = (0, 0, 0)
YELLOW = (255, 255, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
PINK = (255, 184, 255)
CYAN = (0, 255, 255)
ORANGE = (255, 184, 82)

# Classic Pac-Man colors
PAC_YELLOW = (255, 255, 0)
GHOST_RED = (255, 0, 0)
GHOST_PINK = (255, 184, 255)
GHOST_CYAN = (0, 255, 255)
GHOST_ORANGE = (255, 184, 82)
MAZE_BLUE = (33, 33, 255)
DOT_COLOR = (255, 184, 174)
BG_COLOR = (0, 0, 0)
TEXT_BLUE = (33, 33, 255)
TEXT_YELLOW = (255, 255, 0)

# Load resources
def load_resources():
    try:
        # Load images for the game elements
        images = {
            'logo': pygame.Surface((600, 200), pygame.SRCALPHA),
            'maze_bg': pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        }
        
        # Create a Pac-Man logo on the surface
        pygame.draw.circle(images['logo'], PAC_YELLOW, (100, 100), 80)
        # Mouth for the logo
        pygame.draw.polygon(images['logo'], BLACK, [
            (100, 100),
            (100 + 80, 100 - 60),  # Upper point
            (100 + 80, 100 + 60)   # Lower point
        ])
        
        # Add "PAC-MAN" text
        title_font = pygame.font.Font(None, 120)
        title_text = title_font.render("PAC-MAN", True, TEXT_YELLOW)
        images['logo'].blit(title_text, (160, 50))
        
        # Create a simple maze background
        draw_maze_background(images['maze_bg'])
        
        # Fonts
        fonts = {
            'title_font': pygame.font.Font(None, 100),
            'menu_font': pygame.font.Font(None, 60),
            'small_font': pygame.font.Font(None, 40)
        }
        
        return {'images': images, 'fonts': fonts}
    except Exception as e:
        print(f"Error loading resources: {e}")
        return {
            'images': {},
            'fonts': {
                'title_font': pygame.font.SysFont('Arial', 100),
                'menu_font': pygame.font.SysFont('Arial', 60),
                'small_font': pygame.font.SysFont('Arial', 40)
            }
        }

def draw_maze_background(surface):
    """Draw a simplified Pac-Man maze as the background"""
    # Draw some maze elements in the background
    for x in range(0, SCREEN_WIDTH, 50):
        for y in range(0, SCREEN_HEIGHT, 50):
            if (x + y) % 100 == 0 and x > 0 and y > 0 and x < SCREEN_WIDTH - 50 and y < SCREEN_HEIGHT - 50:
                # Draw maze corners
                pygame.draw.line(surface, MAZE_BLUE, (x, y), (x + 30, y), 5)
                pygame.draw.line(surface, MAZE_BLUE, (x, y), (x, y + 30), 5)
    
    # Draw border
    pygame.draw.rect(surface, MAZE_BLUE, (20, 20, SCREEN_WIDTH - 40, SCREEN_HEIGHT - 40), 5)

# General button class for menus with improved visual styling
class Button:
    def __init__(self, text, position, font, color=WHITE, hover_color=YELLOW, 
                bg_color=None, hover_bg_color=MAZE_BLUE, padding=20):
        self.text = text
        self.position = position
        self.font = font
        self.color = color
        self.hover_color = hover_color
        self.bg_color = bg_color
        self.hover_bg_color = hover_bg_color
        self.padding = padding
        self.rendered_text = font.render(text, True, color)
        self.rect = self.rendered_text.get_rect(center=position)
        self.bg_rect = pygame.Rect(
            self.rect.left - padding, 
            self.rect.top - padding,
            self.rect.width + padding * 2, 
            self.rect.height + padding * 2
        )
        self.is_hovered = False
        
    def update(self, mouse_pos):
        self.is_hovered = self.bg_rect.collidepoint(mouse_pos)
        self.rendered_text = self.font.render(
            self.text, True, self.hover_color if self.is_hovered else self.color
        )
        
    def draw(self, screen):
        if self.bg_color:
            pygame.draw.rect(
                screen, 
                self.hover_bg_color if self.is_hovered else self.bg_color, 
                self.bg_rect, 
                border_radius=10
            )
            # Add a border when hovered
            if self.is_hovered:
                pygame.draw.rect(
                    screen, 
                    self.hover_color, 
                    self.bg_rect, 
                    width=3,
                    border_radius=10
                )
        screen.blit(self.rendered_text, self.rect)
        
    def is_clicked(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self.is_hovered
        return False

# Animated Pac-Man for menus with improved animation
class PacManAnimation:
    def __init__(self, position, size=40):
        self.position = position
        self.angle = 0
        self.opening = True
        self.max_angle = 45
        self.size = size
        self.direction = 0  # 0: right, 1: down, 2: left, 3: up
        self.direction_change_timer = 0
        self.direction_change_interval = 60  # Change direction every 60 frames
        
    def update(self):
        # Update mouth animation
        if self.opening:
            self.angle += 5
            if self.angle >= self.max_angle:
                self.opening = False
        else:
            self.angle -= 5
            if self.angle <= 0:
                self.opening = True
        
        # Update direction
        self.direction_change_timer += 1
        if self.direction_change_timer >= self.direction_change_interval:
            self.direction = (self.direction + 1) % 4
            self.direction_change_timer = 0
                
    def draw(self, screen):
        x, y = self.position
        
        # Rotate based on direction
        base_angle = self.direction * 90
        
        # Draw Pac-Man
        pygame.draw.circle(screen, PAC_YELLOW, (x, y), self.size)
        
        # Draw mouth based on direction
        mouth_angle1 = math.radians(base_angle - self.angle)
        mouth_angle2 = math.radians(base_angle + self.angle)
        
        mouth_point1 = (
            x + self.size * math.cos(mouth_angle1),
            y + self.size * math.sin(mouth_angle1)
        )
        mouth_point2 = (
            x + self.size * math.cos(mouth_angle2),
            y + self.size * math.sin(mouth_angle2)
        )
        
        pygame.draw.polygon(screen, BLACK, [
            (x, y),
            mouth_point1,
            mouth_point2
        ])

# Ghost Animation for menus
class GhostAnimation:
    def __init__(self, position, color, size=40):
        self.position = position
        self.original_y = position[1]
        self.color = color
        self.size = size
        self.float_counter = 0
        self.eyes_direction = 0  # 0: right, 1: down, 2: left, 3: up
        self.eyes_timer = 0
        self.eyes_change_interval = 90  # Change eyes direction every 90 frames
        
    def update(self):
        # Floating effect
        self.float_counter += 0.1
        y_offset = math.sin(self.float_counter) * 5
        self.position = (self.position[0], self.original_y + y_offset)
        
        # Update eyes direction
        self.eyes_timer += 1
        if self.eyes_timer >= self.eyes_change_interval:
            self.eyes_direction = (self.eyes_direction + 1) % 4
            self.eyes_timer = 0
                
    def draw(self, screen):
        x, y = self.position
        
        # Draw ghost body (classic ghost shape)
        # Main body (circle on top)
        pygame.draw.circle(screen, self.color, (x, y - self.size//4), self.size)
        
        # Lower part of ghost (rectangle with wavy bottom)
        ghost_rect = pygame.Rect(
            x - self.size, 
            y - self.size//4, 
            self.size * 2, 
            self.size + self.size//4
        )
        pygame.draw.rect(screen, self.color, ghost_rect)
        
        # Wavy bottom
        wave_height = self.size//4
        num_waves = 3
        wave_width = self.size * 2 / num_waves
        
        for i in range(num_waves):
            pygame.draw.circle(
                screen,
                self.color,
                (int(x - self.size + wave_width * (i + 0.5)), int(y + self.size)),
                wave_height
            )
        
        # Draw eyes (white part)
        eye_size = self.size // 3
        eye_y = y - self.size//4
        left_eye_x = x - self.size//2
        right_eye_x = x + self.size//2
        
        pygame.draw.circle(screen, WHITE, (left_eye_x, eye_y), eye_size)
        pygame.draw.circle(screen, WHITE, (right_eye_x, eye_y), eye_size)
        
        # Draw pupils based on direction
        pupil_size = eye_size // 2
        pupil_offset = pupil_size // 2
        
        # Calculate pupil positions based on direction
        if self.eyes_direction == 0:  # Look right
            left_pupil_pos = (left_eye_x + pupil_offset, eye_y)
            right_pupil_pos = (right_eye_x + pupil_offset, eye_y)
        elif self.eyes_direction == 1:  # Look down
            left_pupil_pos = (left_eye_x, eye_y + pupil_offset)
            right_pupil_pos = (right_eye_x, eye_y + pupil_offset)
        elif self.eyes_direction == 2:  # Look left
            left_pupil_pos = (left_eye_x - pupil_offset, eye_y)
            right_pupil_pos = (right_eye_x - pupil_offset, eye_y)
        else:  # Look up
            left_pupil_pos = (left_eye_x, eye_y - pupil_offset)
            right_pupil_pos = (right_eye_x, eye_y - pupil_offset)
        
        pygame.draw.circle(screen, BLUE, left_pupil_pos, pupil_size)
        pygame.draw.circle(screen, BLUE, right_pupil_pos, pupil_size)

# Dots animation for the menu background
class DotsAnimation:
    def __init__(self):
        self.dots = []
        self.power_pellets = []
        
        # Generate regular dots
        for x in range(100, SCREEN_WIDTH - 100, 80):
            for y in range(200, SCREEN_HEIGHT - 200, 80):
                if (x + y) % 160 != 0:  # Skip some dots for variety
                    self.dots.append((x, y))
        
        # Generate power pellets (less of them)
        self.power_pellets = [
            (150, 150),
            (SCREEN_WIDTH - 150, 150),
            (150, SCREEN_HEIGHT - 150),
            (SCREEN_WIDTH - 150, SCREEN_HEIGHT - 150)
        ]
        
        self.pellet_animation = 0
        
    def update(self):
        self.pellet_animation = (self.pellet_animation + 1) % 60
        
    def draw(self, screen):
        # Draw regular dots
        for dot_pos in self.dots:
            pygame.draw.circle(screen, DOT_COLOR, dot_pos, 4)
        
        # Draw power pellets with animation
        pellet_size = 10 if self.pellet_animation < 30 else 12
        for pellet_pos in self.power_pellets:
            pygame.draw.circle(screen, DOT_COLOR, pellet_pos, pellet_size)

def start_menu():
    """Enhanced start menu with classic Pac-Man style and animations"""
    pygame.display.set_caption("PAC-MAN")
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    clock = pygame.time.Clock()
    resources = load_resources()
    
    # Create animated elements
    pacman = PacManAnimation((SCREEN_WIDTH // 2 - 200, SCREEN_HEIGHT // 2), 50)
    
    # Create ghost animations
    ghosts = [
        GhostAnimation((SCREEN_WIDTH // 2 - 80, SCREEN_HEIGHT // 2), GHOST_RED, 50),
        GhostAnimation((SCREEN_WIDTH // 2 + 60, SCREEN_HEIGHT // 2), GHOST_PINK, 50),
        GhostAnimation((SCREEN_WIDTH // 2 + 180, SCREEN_HEIGHT // 2), GHOST_CYAN, 50)
    ]
    
    # Create dots animation
    dots = DotsAnimation()
    
    # Create menu buttons with Pac-Man style
    start_button = Button(
        "START GAME", 
        (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 150),
        resources['fonts']['menu_font'],
        color=TEXT_YELLOW,
        hover_color=WHITE,
        bg_color=(0, 0, 100, 100),
        hover_bg_color=(0, 0, 180, 200)
    )
    
    quit_button = Button(
        "QUIT", 
        (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 250),
        resources['fonts']['menu_font'],
        color=TEXT_YELLOW,
        hover_color=WHITE,
        bg_color=(0, 0, 100, 100),
        hover_bg_color=(0, 0, 180, 200)
    )
    
    # Flashing "PRESS START" text effect
    flash_counter = 0
    
    running = True
    while running:
        mouse_pos = pygame.mouse.get_pos()
        
        # Handle events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if start_button.is_clicked(event):
                return  # Return to start the game
            
            if quit_button.is_clicked(event):
                pygame.quit()
                sys.exit()
        
        # Update animations
        pacman.update()
        for ghost in ghosts:
            ghost.update()
        dots.update()
        
        # Update buttons
        start_button.update(mouse_pos)
        quit_button.update(mouse_pos)
        
        # Update flashing text
        flash_counter = (flash_counter + 1) % 60
        
        # Draw
        screen.fill(BG_COLOR)
        
        # Draw maze background
        if 'maze_bg' in resources['images']:
            screen.blit(resources['images']['maze_bg'], (0, 0))
        
        # Draw dots
        dots.draw(screen)
        
        # Draw logo or title
        if 'logo' in resources['images']:
            logo_rect = resources['images']['logo'].get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4))
            screen.blit(resources['images']['logo'], logo_rect)
        else:
            # Fallback to text title
            title_text = resources['fonts']['title_font'].render("PAC-MAN", True, TEXT_YELLOW)
            title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4))
            screen.blit(title_text, title_rect)
        
        # Draw animated elements
        pacman.draw(screen)
        for ghost in ghosts:
            ghost.draw(screen)
        
        # Draw flashing text
        if flash_counter < 30:
            press_text = resources['fonts']['small_font'].render("PRESS START", True, TEXT_YELLOW)
            press_rect = press_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60))
            screen.blit(press_text, press_rect)
        
        # Draw buttons
        start_button.draw(screen)
        quit_button.draw(screen)
        
        # Draw footer text
        footer_text = resources['fonts']['small_font'].render("© 2025 PAC-MAN Game", True, TEXT_YELLOW)
        footer_rect = footer_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50))
        screen.blit(footer_text, footer_rect)
        
        # Draw high score section
        high_score_text = resources['fonts']['small_font'].render("HIGH SCORE: 10000", True, WHITE)
        high_score_rect = high_score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 150))
        screen.blit(high_score_text, high_score_rect)
        
        pygame.display.flip()
        clock.tick(60)

def pause_menu():
    """Enhanced pause menu with classic Pac-Man style"""
    screen = pygame.display.get_surface()
    resources = load_resources()
    clock = pygame.time.Clock()
    
    # Create semi-transparent overlay with maze pattern
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 200))  # More opaque background
    
    # Draw some maze patterns on the overlay
    for x in range(0, SCREEN_WIDTH, 100):
        for y in range(0, SCREEN_HEIGHT, 100):
            if (x + y) % 200 == 0:
                pygame.draw.rect(overlay, (MAZE_BLUE[0], MAZE_BLUE[1], MAZE_BLUE[2], 100), 
                               (x, y, 50, 50), 2)
    
    # Create buttons with classic Pac-Man style
    resume_button = Button(
        "RESUME", 
        (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2),
        resources['fonts']['menu_font'],
        color=TEXT_YELLOW,
        hover_color=WHITE,
        bg_color=(0, 0, 100, 150),
        hover_bg_color=(0, 0, 180, 200)
    )
    
    quit_button = Button(
        "QUIT GAME", 
        (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 100),
        resources['fonts']['menu_font'],
        color=TEXT_YELLOW,
        hover_color=WHITE,
        bg_color=(0, 0, 100, 150),
        hover_bg_color=(0, 0, 180, 200)
    )
    
    # Create animated elements
    pacman = PacManAnimation((SCREEN_WIDTH // 2 - 150, SCREEN_HEIGHT // 3 + 50), 40)
    ghost = GhostAnimation((SCREEN_WIDTH // 2 + 150, SCREEN_HEIGHT // 3 + 50), GHOST_RED, 40)
    
    paused = True
    while paused:
        mouse_pos = pygame.mouse.get_pos()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                paused = False
                
            if resume_button.is_clicked(event):
                paused = False
                
            if quit_button.is_clicked(event):
                pygame.quit()
                sys.exit()
        
        # Update animations
        pacman.update()
        ghost.update()
        
        # Update buttons
        resume_button.update(mouse_pos)
        quit_button.update(mouse_pos)
        
        # Draw pause menu
        screen.blit(overlay, (0, 0))
        
        # Draw characters
        pacman.draw(screen)
        ghost.draw(screen)
        
        # Draw pause frame
        frame_rect = pygame.Rect(
            SCREEN_WIDTH // 4, 
            SCREEN_HEIGHT // 4, 
            SCREEN_WIDTH // 2, 
            SCREEN_HEIGHT // 2
        )
        pygame.draw.rect(screen, MAZE_BLUE, frame_rect, 4, border_radius=20)
        
        # Draw title
        pause_text = resources['fonts']['title_font'].render("PAUSED", True, TEXT_YELLOW)
        pause_rect = pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        screen.blit(pause_text, pause_rect)
        
        # Draw buttons
        resume_button.draw(screen)
        quit_button.draw(screen)
        
        # Draw hint text
        hint_text = resources['fonts']['small_font'].render("Press SPACE to resume", True, WHITE)
        hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 200))
        screen.blit(hint_text, hint_rect)
        
        pygame.display.flip()
        clock.tick(60)

# def game_over_screen(score=0):
#     """Enhanced game over screen with classic Pac-Man style"""
#     screen = pygame.display.get_surface()
#     resources = load_resources()
#     clock = pygame.time.Clock()
    
#     # Create themed buttons
#     restart_button = Button(
#         "PLAY AGAIN", 
#         (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 100),
#         resources['fonts']['menu_font'],
#         color=TEXT_YELLOW,
#         hover_color=WHITE,
#         bg_color=(0, 0, 100, 150),
#         hover_bg_color=(0, 0, 180, 200)
#     )
    
#     quit_button = Button(
#         "QUIT", 
#         (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 200),
#         resources['fonts']['menu_font'],
#         color=TEXT_YELLOW,
#         hover_color=WHITE,
#         bg_color=(0, 0, 100, 150),
#         hover_bg_color=(0, 0, 180, 200)
#     )
    
#     # Create animated elements
#     ghosts = [
#         GhostAnimation((SCREEN_WIDTH // 4, SCREEN_HEIGHT // 3 + 60), GHOST_RED, 40),
#         GhostAnimation((SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3 + 60), GHOST_PINK, 40),
#         GhostAnimation((3 * SCREEN_WIDTH // 4, SCREEN_HEIGHT // 3 + 60), GHOST_CYAN, 40)
#     ]
    
#     # Create maze background
#     maze_bg = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
#     draw_maze_background(maze_bg)
    
#     # Flashing text effect
#     flash_counter = 0
#     flash_speed = 5
    
#     while True:
#         mouse_pos = pygame.mouse.get_pos()
#         flash_counter = (flash_counter + 2) % (4 * flash_speed)
#         flash_on = flash_counter < flash_speed
        
#         for event in pygame.event.get():
#             if event.type == pygame.QUIT:
#                 pygame.quit()
#                 sys.exit()
                
#             if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
#                 pygame.quit()
#                 sys.exit()
                
#             if restart_button.is_clicked(event):
#                 return True  # Signal to restart the game
                
#             if quit_button.is_clicked(event):
#                 pygame.quit()
#                 sys.exit()
        
#         # Update animations and buttons
#         for ghost in ghosts:
#             ghost.update()
            
#         restart_button.update(mouse_pos)
#         quit_button.update(mouse_pos)
        
#         # Draw
#         screen.fill(BG_COLOR)
        
#         # Draw maze background
#         screen.blit(maze_bg, (0, 0))
        
#         # Draw frame
#         frame_rect = pygame.Rect(
#             SCREEN_WIDTH // 6, 
#             SCREEN_HEIGHT // 6, 
#             2 * SCREEN_WIDTH // 3, 
#             2 * SCREEN_HEIGHT // 3
#         )
#         pygame.draw.rect(screen, MAZE_BLUE, frame_rect, 4, border_radius=20)
        
#         # Draw flashing game over text
#         if flash_on:
#             game_over_text = resources['fonts']['title_font'].render("GAME OVER", True, RED)
#             game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
#             screen.blit(game_over_text, game_over_rect)
        
#         # Draw animated ghosts
#         for ghost in ghosts:
#             ghost.draw(screen)
        
#         # Draw score with classic arcade style
#         score_label = resources['fonts']['menu_font'].render("SCORE:", True, TEXT_YELLOW)
#         score_value = resources['fonts']['menu_font'].render(f"{score}", True, WHITE)
        
#         score_label_rect = score_label.get_rect(center=(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2))
#         score_value_rect = score_value.get_rect(center=(SCREEN_WIDTH // 2 + 100, SCREEN_HEIGHT // 2))
        
#         screen.blit(score_label, score_label_rect)
#         screen.blit(score_value, score_value_rect)
        
#         # Draw buttons
#         restart_button.draw(screen)
#         quit_button.draw(screen)
        
#         pygame.display.flip()
#         clock.tick(60)

def game_over_screen(score=0, won=False):
    """Enhanced game over/win screen with classic Pac-Man style"""
    screen = pygame.display.get_surface()
    resources = load_resources()
    clock = pygame.time.Clock()
    
    # Create themed buttons
    restart_button = Button(
        "PLAY AGAIN", 
        (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 150),
        resources['fonts']['menu_font'],
        color=TEXT_YELLOW,
        hover_color=WHITE,
        bg_color=(0, 0, 100, 150),
        hover_bg_color=(0, 0, 180, 200)
    )
    
    quit_button = Button(
        "QUIT", 
        (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 250),
        resources['fonts']['menu_font'],
        color=TEXT_YELLOW,
        hover_color=WHITE,
        bg_color=(0, 0, 100, 150),
        hover_bg_color=(0, 0, 180, 200)
    )
    
    # Create animated elements - different for win/lose
    if won:
        # Victory animation - happy Pac-Man and ghosts
        characters = [
            PacManAnimation((SCREEN_WIDTH // 4, SCREEN_HEIGHT // 3 + 60), 50),
            GhostAnimation((SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3 + 60), GHOST_RED, 40),
            GhostAnimation((3 * SCREEN_WIDTH // 4, SCREEN_HEIGHT // 3 + 60), GHOST_PINK, 40)
        ]
        title_text = "VICTORY!"
        title_color = GREEN = (0, 255, 0)
    else:
        # Game over animation - just ghosts
        characters = [
            GhostAnimation((SCREEN_WIDTH // 4, SCREEN_HEIGHT // 3 + 60), GHOST_RED, 40),
            GhostAnimation((SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3 + 60), GHOST_PINK, 40),
            GhostAnimation((3 * SCREEN_WIDTH // 4, SCREEN_HEIGHT // 3 + 60), GHOST_CYAN, 40)
        ]
        title_text = "GAME OVER"
        title_color = RED
    
    # Create maze background
    maze_bg = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    draw_maze_background(maze_bg)
    
    # Flashing text effect
    flash_counter = 0
    flash_speed = 5
    
    while True:
        mouse_pos = pygame.mouse.get_pos()
        flash_counter = (flash_counter + 2) % (4 * flash_speed)
        flash_on = flash_counter < flash_speed
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                if event.key == pygame.K_SPACE:
                    return True  # Signal to restart the game
                    
            if restart_button.is_clicked(event):
                return True  # Signal to restart the game
                
            if quit_button.is_clicked(event):
                pygame.quit()
                sys.exit()
        
        # Update animations and buttons
        for character in characters:
            character.update()
            
        restart_button.update(mouse_pos)
        quit_button.update(mouse_pos)
        
        # Draw
        screen.fill(BG_COLOR)
        
        # Draw maze background
        screen.blit(maze_bg, (0, 0))
        
        # Draw frame
        frame_rect = pygame.Rect(
            SCREEN_WIDTH // 6, 
            SCREEN_HEIGHT // 6, 
            2 * SCREEN_WIDTH // 3, 
            2 * SCREEN_HEIGHT // 3
        )
        pygame.draw.rect(screen, MAZE_BLUE, frame_rect, 4, border_radius=20)
        
        # Draw flashing title text
        if flash_on:
            title_render = resources['fonts']['title_font'].render(title_text, True, title_color)
            title_rect = title_render.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
            screen.blit(title_render, title_rect)
        
        # Draw animated characters
        for character in characters:
            character.draw(screen)
        
        # Draw score with classic arcade style
        score_label = resources['fonts']['menu_font'].render("FINAL SCORE:", True, TEXT_YELLOW)
        score_value = resources['fonts']['menu_font'].render(f"{score}", True, WHITE)
        
        score_label_rect = score_label.get_rect(center=(SCREEN_WIDTH // 2 - 120, SCREEN_HEIGHT // 2))
        score_value_rect = score_value.get_rect(center=(SCREEN_WIDTH // 2 + 80, SCREEN_HEIGHT // 2))
        
        screen.blit(score_label, score_label_rect)
        screen.blit(score_value, score_value_rect)
        
        # Draw buttons
        restart_button.draw(screen)
        quit_button.draw(screen)
        
        # Draw hint text
        hint_text = resources['fonts']['small_font'].render("Press SPACE to restart", True, WHITE)
        hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100))
        screen.blit(hint_text, hint_rect)
        
        pygame.display.flip()
        clock.tick(60)
# Example usage:
if __name__ == "__main__":
    pygame.init()
    pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("PAC-MAN")
    
    # Test the start menu
    start_menu()
    
    # For testing purposes, show pause menu
    pause_menu()
    
    # For testing purposes, show game over screen
    restart_requested = game_over_screen(score=10000)
    if restart_requested:
    # Restart the game logic here
     start_menu()  # <- Replace this with your actual game function

    
    pygame.quit()
    sys.exit()