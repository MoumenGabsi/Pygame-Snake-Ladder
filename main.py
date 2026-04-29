import pygame
import random
import math
import json
import os

# ============================================================
# SNAKE & LADDER GAME - ENHANCED VERSION
# With: Start Screen, Score System, Difficulty Levels, 
#       High Score Save, Pause Screen, OOP Architecture
# ============================================================

# Game States
STATE_MENU = 0
STATE_NAME_INPUT = 1
STATE_PLAYING = 2
STATE_PAUSED = 3
STATE_GAME_OVER = 4

pos_data = [(10, 523), (70, 523), (130, 523), (190, 523), (250, 523), (310, 523), (370, 523), (430, 523), (490, 523), (550, 523), 
        (550, 466), (490, 466), (430, 466), (370, 466), (310, 466), (250, 466), (190, 466), (130, 466), (70, 466), (10, 466), 
        (10, 409), (70, 409), (130, 409), (190, 409), (250, 409), (310, 409), (370, 409), (430, 409), (490, 409), (550, 409), 
        (550, 352), (490, 352), (430, 352), (370, 352), (310, 352), (250, 352), (190, 352), (130, 352), (70, 352), (10, 352), 
        (10, 295), (70, 295), (130, 295), (190, 295), (250, 295), (310, 295), (370, 295), (430, 295), (490, 295), (550, 295), 
        (550, 238), (490, 238), (430, 238), (370, 238), (310, 238), (250, 238), (190, 238), (130, 238), (70, 238), (10, 238), 
        (10, 181), (70, 181), (130, 181), (190, 181), (250, 181), (310, 181), (370, 181), (430, 181), (490, 181), (550, 181), 
        (550, 124), (490, 124), (430, 124), (370, 124), (310, 124), (250, 124), (190, 124), (130, 124), (70, 124), (10, 124), 
        (10, 67), (70, 67), (130, 67), (190, 67), (250, 67), (310, 67), (370, 67), (430, 67), (490, 67), (550, 67), 
        (550, 10), (490, 10), (430, 10), (370, 10), (310, 10), (250, 10), (190, 10), (130, 10), (70, 10), (10, 10)]

LADDERS = {1:38, 4:14, 9:31, 21:42, 28:84, 51:67, 72:91, 80:99, 17:7, 54:34, 64:60, 87:36, 93:73, 94:75, 98:79}

class Circle:
    """Player token circle"""
    def __init__(self, x, y, height, line_width, color):
        self.x = x
        self.y = y
        self.height = height
        self.line_width = line_width
        self.color = color

    def draw(self, window, border=None):
        center_x = self.x + (self.height // 2)
        center_y = self.y + (self.height // 2)
        radius = self.height // 2
        
        if border:
            pygame.draw.circle(window, border, (center_x, center_y), radius)
        pygame.draw.circle(window, self.color, (center_x, center_y), radius - self.line_width)

class Game:
    """Main game controller class"""
    def __init__(self):
        pygame.init()
        pygame.mixer.init()
        self.window = pygame.display.set_mode((1000, 600))
        pygame.display.set_caption("Snake & Ladder Game")
        self.clock = pygame.time.Clock()
        self.state = STATE_MENU
        self.player_1_name = ""
        self.player_2_name = ""
        self.name_input_player = 1  # 1 for player 1, 2 for player 2
        
        # Colors
        self.BLUE = (26, 167, 236)
        self.GREEN = (27, 121, 20)
        self.WHITE = (255, 255, 255)
        self.BLACK = (0, 0, 0)
        self.LIGHT_BLUE = (0, 180, 216)
        self.BUTTON_COLOR = (70, 130, 180)
        
        # Load assets
        self.image = pygame.image.load("./assests/board.png")
        self.image = pygame.transform.scale(self.image, (600, 600))
        self.dices = []
        for x in range(1, 7):
            img = pygame.image.load(f"./assests/dice_{x}.jpeg")
            img = pygame.transform.scale(img, (40, 40))
            self.dices.append(img)
        
        self.font_large = pygame.font.Font("./assests/fonts/Game_Of_Squids.ttf", 48)
        self.font_medium = pygame.font.Font("./assests/fonts/Game_Of_Squids.ttf", 32)
        self.font_small = pygame.font.Font("./assests/fonts/Game_Of_Squids.ttf", 24)
        
        # Load sounds
        self.sound_slide = pygame.mixer.Sound("./assests/sounds/slide.wav")
        self.sound_victory = pygame.mixer.Sound("./assests/sounds/victory.mp3")
        self.sound_whoosh = pygame.mixer.Sound("./assests/sounds/whoosh.wav")
        
        # Game variables
        self.animation_speed = 0.12  # Fixed speed
        self.reset_game()
    
    def reset_game(self):
        """Reset all game variables for new game"""
        self.player_1_pos = 1
        self.player_2_pos = 1
        self.player_1_anim_pos = [25, 523]
        self.player_2_anim_pos = [10, 523]
        self.player_1_target_pos = [25, 523]
        self.player_2_target_pos = [10, 523]
        
        self.player_1_path = []
        self.player_2_path = []
        self.player_1_path_index = 0
        self.player_2_path_index = 0
        self.player_1_ladder_start = None
        self.player_2_ladder_start = None
        self.player_1_ladder_end = None
        self.player_2_ladder_end = None
        
        self.is_animating = False
        self.current_player = 1
        self.data_sd = 0
    

    def animate_move(self, current_pos, target_pos, speed):
        """Smoothly interpolate between two positions"""
        dx = target_pos[0] - current_pos[0]
        dy = target_pos[1] - current_pos[1]
        distance = math.sqrt(dx**2 + dy**2)
        
        if distance < 2:
            return target_pos, False
        
        move_distance = distance * speed
        new_x = current_pos[0] + (dx / distance) * move_distance
        new_y = current_pos[1] + (dy / distance) * move_distance
        
        return [new_x, new_y], True
    
    def build_movement_path(self, start_pos, end_pos):
        """Create path of boxes to traverse"""
        path = []
        for box_num in range(start_pos + 1, end_pos + 1):
            path.append(list(pos_data[box_num - 1]))
        return path
    
    def go_ladder(self, pos):
        """Apply ladder/snake effect"""
        if pos in LADDERS:
            return LADDERS[pos]
        return pos
    
    def update_pos(self, play_a_pos, play_b_pos, path_a=None, path_b=None):
        """Update positions and render board"""
        if path_a is not None:
            self.player_1_path = path_a
            self.player_1_path_index = 0
            if self.player_1_path:
                self.player_1_target_pos = self.player_1_path[0]
        
        if path_b is not None:
            self.player_2_path = path_b
            self.player_2_path_index = 0
            if self.player_2_path:
                self.player_2_target_pos = self.player_2_path[0]
        
        # Fill background
        self.window.fill(self.LIGHT_BLUE)
        
        # Render board at offset (200, 0)
        self.window.blit(self.image, (200, 0))
        
        # Render players
        if play_a_pos != 0 and play_b_pos != 0:
            if play_a_pos == play_b_pos:
                player_1 = Circle(int(self.player_1_anim_pos[0]) + 200, int(self.player_1_anim_pos[1])+10, 40, 5, self.BLUE)
                player_2 = Circle(int(self.player_2_anim_pos[0]) + 200, int(self.player_2_anim_pos[1])-10, 40, 5, self.GREEN)
            else:
                player_1 = Circle(int(self.player_1_anim_pos[0]) + 200, int(self.player_1_anim_pos[1]), 40, 5, self.BLUE)
                player_2 = Circle(int(self.player_2_anim_pos[0]) + 200, int(self.player_2_anim_pos[1]), 40, 5, self.GREEN)
            
            player_1.draw(self.window, (30, 47, 121))
            player_2.draw(self.window, (20, 91, 15))
    
    def draw_hud(self):
        """Draw heads-up display with player info on sides"""
        # Left panel - Player 1 info
        pygame.draw.rect(self.window, (150, 150, 255), (0, 0, 200, 600))
        
        name_p1 = self.font_small.render(self.player_1_name[:12], True, self.BLACK)
        name_p1_rect = name_p1.get_rect(center=(100, 80))
        self.window.blit(name_p1, name_p1_rect)
        
        pos_p1 = self.font_small.render(f"Box: {self.player_1_pos}", True, self.BLACK)
        pos_p1_rect = pos_p1.get_rect(center=(100, 150))
        self.window.blit(pos_p1, pos_p1_rect)
        
        # Right panel - Player 2 info
        pygame.draw.rect(self.window, (150, 255, 150), (800, 0, 200, 600))
        
        name_p2 = self.font_small.render(self.player_2_name[:12], True, self.BLACK)
        name_p2_rect = name_p2.get_rect(center=(900, 80))
        self.window.blit(name_p2, name_p2_rect)
        
        pos_p2 = self.font_small.render(f"Box: {self.player_2_pos}", True, self.BLACK)
        pos_p2_rect = pos_p2.get_rect(center=(900, 150))
        self.window.blit(pos_p2, pos_p2_rect)
        
        # Center - Dice display
        self.window.blit(self.dices[self.data_sd], (460, 545))
    
    def draw_menu(self):
        """Draw start screen"""
        self.window.fill(self.LIGHT_BLUE)
        
        # Title
        title = self.font_large.render("SNAKE & LADDER", True, self.BLACK)
        title_rect = title.get_rect(center=(500, 150))
        self.window.blit(title, title_rect)
        
        # Subtitle
        subtitle = self.font_medium.render("Enter Player Names", True, self.BLACK)
        subtitle_rect = subtitle.get_rect(center=(500, 250))
        self.window.blit(subtitle, subtitle_rect)
        
        # Start instruction
        start_text = self.font_small.render("Press SPACE to Continue", True, self.BLACK)
        start_rect = start_text.get_rect(center=(500, 400))
        self.window.blit(start_text, start_rect)
        
        pygame.display.update()
    
    def draw_name_input(self):
        """Draw name input screen"""
        self.window.fill(self.LIGHT_BLUE)
        
        # Title
        title = self.font_large.render("ENTER NAMES", True, self.BLACK)
        title_rect = title.get_rect(center=(500, 100))
        self.window.blit(title, title_rect)
        
        # Player 1 name input
        p1_label = self.font_medium.render("Player 1 (Blue):", True, self.BLACK)
        p1_label_rect = p1_label.get_rect(center=(500, 220))
        self.window.blit(p1_label, p1_label_rect)
        
        # Player 1 input box
        p1_color = (0, 255, 0) if self.name_input_player == 1 else (100, 100, 100)
        pygame.draw.rect(self.window, p1_color, (250, 280, 500, 50), 3)
        p1_text = self.font_medium.render(self.player_1_name, True, self.BLACK)
        self.window.blit(p1_text, (260, 290))
        
        # Player 2 name input
        p2_label = self.font_medium.render("Player 2 (Green):", True, self.BLACK)
        p2_label_rect = p2_label.get_rect(center=(500, 380))
        self.window.blit(p2_label, p2_label_rect)
        
        # Player 2 input box
        p2_color = (0, 255, 0) if self.name_input_player == 2 else (100, 100, 100)
        pygame.draw.rect(self.window, p2_color, (250, 440, 500, 50), 3)
        p2_text = self.font_medium.render(self.player_2_name, True, self.BLACK)
        self.window.blit(p2_text, (260, 450))
        
        # Instruction
        instruction = self.font_small.render("TAB to switch | ENTER when done | Backspace to delete", True, self.BLACK)
        instruction_rect = instruction.get_rect(center=(500, 550))
        self.window.blit(instruction, instruction_rect)
        
        pygame.display.update()
    
    def draw_pause(self):
        """Draw pause screen overlay"""
        overlay = pygame.Surface((800, 600))
        overlay.set_alpha(128)
        overlay.fill(self.BLACK)
        self.window.blit(overlay, (0, 0))
        
        # Pause text
        pause_text = self.font_large.render("PAUSED", True, self.WHITE)
        pause_rect = pause_text.get_rect(center=(400, 250))
        self.window.blit(pause_text, pause_rect)
        
        # Resume instruction
        resume_text = self.font_medium.render("Press P to Resume", True, self.WHITE)
        resume_rect = resume_text.get_rect(center=(400, 350))
        self.window.blit(resume_text, resume_rect)
        
        pygame.display.update()
    
    def draw_game_over(self, winner):
        """Draw game over screen"""
        # Play victory sound
        self.sound_victory.play()
        
        # Set background color based on winner
        winner_color = self.BLUE if winner == 1 else self.GREEN
        self.window.fill(winner_color)
        
        # Winner's name and "Wins" text
        winner_text = self.font_large.render(self.player_1_name if winner == 1 else self.player_2_name, True, self.WHITE)
        winner_rect = winner_text.get_rect(center=(500, 200))
        self.window.blit(winner_text, winner_rect)
        
        wins_text = self.font_large.render("WINS", True, self.WHITE)
        wins_rect = wins_text.get_rect(center=(500, 350))
        self.window.blit(wins_text, wins_rect)
        
        # Options
        option_text = self.font_small.render("Press SPACE for Menu or ESC to Quit", True, self.WHITE)
        option_rect = option_text.get_rect(center=(500, 500))
        self.window.blit(option_text, option_rect)
        
        pygame.display.update()
    
    def handle_menu_events(self):
        """Handle menu screen events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    self.state = STATE_NAME_INPUT
        
        return True
    
    def handle_name_input_events(self):
        """Handle name input screen events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_TAB:
                    self.name_input_player = 2 if self.name_input_player == 1 else 1
                
                if event.key == pygame.K_RETURN:
                    if self.player_1_name and self.player_2_name:
                        self.reset_game()
                        self.state = STATE_PLAYING
                
                if event.key == pygame.K_BACKSPACE:
                    if self.name_input_player == 1:
                        self.player_1_name = self.player_1_name[:-1]
                    else:
                        self.player_2_name = self.player_2_name[:-1]
                
                elif event.unicode.isalnum() or event.unicode == ' ':
                    if self.name_input_player == 1 and len(self.player_1_name) < 15:
                        self.player_1_name += event.unicode
                    elif self.name_input_player == 2 and len(self.player_2_name) < 15:
                        self.player_2_name += event.unicode
        
        return True
    
    def handle_game_events(self):
        """Handle game screen events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p:
                    self.state = STATE_PAUSED
                
                if event.key == pygame.K_ESCAPE:
                    self.state = STATE_MENU
                
                if event.key == pygame.K_SPACE and not self.is_animating:
                    self.current_player *= -1
                    self.data_sd = random.randint(0, random.randint(0, 5))
                    
                    if self.current_player == 1:
                        if 100 - self.player_1_pos > 6:
                            dice_move = self.data_sd + 1
                            landing_pos = self.player_1_pos + dice_move
                            final_pos = self.go_ladder(landing_pos)
                            
                            path = self.build_movement_path(self.player_1_pos, landing_pos)
                            
                            if final_pos != landing_pos:
                                # Check if snake (going down) or ladder (going up)
                                if final_pos < landing_pos:
                                    self.sound_whoosh.play()  # Snake sound
                                else:
                                    self.sound_slide.play()  # Ladder sound
                                self.player_1_ladder_start = landing_pos
                                self.player_1_ladder_end = list(pos_data[final_pos - 1])
                            
                            self.player_1_pos = final_pos
                            self.update_pos(self.player_1_pos, self.player_2_pos, path_a=path)
                        
                        elif (100 - self.player_1_pos) <= 6 and (self.data_sd + 1) <= (100 - self.player_1_pos):
                            dice_move = self.data_sd + 1
                            landing_pos = self.player_1_pos + dice_move
                            final_pos = self.go_ladder(landing_pos)
                            
                            path = self.build_movement_path(self.player_1_pos, landing_pos)
                            
                            if final_pos != landing_pos:
                                # Check if snake (going down) or ladder (going up)
                                if final_pos < landing_pos:
                                    self.sound_whoosh.play()  # Snake sound
                                else:
                                    self.sound_slide.play()  # Ladder sound
                                self.player_1_ladder_start = landing_pos
                                self.player_1_ladder_end = list(pos_data[final_pos - 1])
                            
                            self.player_1_pos = final_pos
                            self.update_pos(self.player_1_pos, self.player_2_pos, path_a=path)
                    
                    elif self.current_player == -1:
                        if 100 - self.player_2_pos > 6:
                            dice_move = self.data_sd + 1
                            landing_pos = self.player_2_pos + dice_move
                            final_pos = self.go_ladder(landing_pos)
                            
                            path = self.build_movement_path(self.player_2_pos, landing_pos)
                            
                            if final_pos != landing_pos:
                                # Check if snake (going down) or ladder (going up)
                                if final_pos < landing_pos:
                                    self.sound_whoosh.play()  # Snake sound
                                else:
                                    self.sound_slide.play()  # Ladder sound
                                self.player_2_ladder_start = landing_pos
                                self.player_2_ladder_end = list(pos_data[final_pos - 1])
                            
                            self.player_2_pos = final_pos
                            self.update_pos(self.player_1_pos, self.player_2_pos, path_b=path)
                        
                        elif (100 - self.player_2_pos) <= 6 and (self.data_sd + 1) <= (100 - self.player_2_pos):
                            dice_move = self.data_sd + 1
                            landing_pos = self.player_2_pos + dice_move
                            final_pos = self.go_ladder(landing_pos)
                            
                            path = self.build_movement_path(self.player_2_pos, landing_pos)
                            
                            if final_pos != landing_pos:
                                # Check if snake (going down) or ladder (going up)
                                if final_pos < landing_pos:
                                    self.sound_whoosh.play()  # Snake sound
                                else:
                                    self.sound_slide.play()  # Ladder sound
                                self.player_2_ladder_start = landing_pos
                                self.player_2_ladder_end = list(pos_data[final_pos - 1])
                            
                            self.player_2_pos = final_pos
                            self.update_pos(self.player_1_pos, self.player_2_pos, path_b=path)
        
        return True
    
    def handle_pause_events(self):
        """Handle pause screen events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p:
                    self.state = STATE_PLAYING
                if event.key == pygame.K_ESCAPE:
                    self.state = STATE_MENU
        
        return True
    
    def handle_game_over_events(self):
        """Handle game over screen events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    self.state = STATE_MENU
                if event.key == pygame.K_ESCAPE:
                    return False
        
        return True
    
    def update_animation(self):
        """Update all player animations"""
        # Player 1 animation
        if self.player_1_path and self.player_1_path_index < len(self.player_1_path):
            self.player_1_anim_pos, still_moving = self.animate_move(
                self.player_1_anim_pos, self.player_1_target_pos, self.animation_speed
            )
            if not still_moving:
                self.player_1_path_index += 1
                if self.player_1_path_index < len(self.player_1_path):
                    self.player_1_target_pos = self.player_1_path[self.player_1_path_index]
                elif self.player_1_ladder_start is not None:
                    self.player_1_target_pos = self.player_1_ladder_end
        elif self.player_1_ladder_start is not None:
            self.player_1_anim_pos, still_moving = self.animate_move(
                self.player_1_anim_pos, self.player_1_target_pos, self.animation_speed
            )
            if not still_moving:
                self.player_1_ladder_start = None
                self.player_1_ladder_end = None
        
        # Player 2 animation
        if self.player_2_path and self.player_2_path_index < len(self.player_2_path):
            self.player_2_anim_pos, still_moving = self.animate_move(
                self.player_2_anim_pos, self.player_2_target_pos, self.animation_speed
            )
            if not still_moving:
                self.player_2_path_index += 1
                if self.player_2_path_index < len(self.player_2_path):
                    self.player_2_target_pos = self.player_2_path[self.player_2_path_index]
                elif self.player_2_ladder_start is not None:
                    self.player_2_target_pos = self.player_2_ladder_end
        elif self.player_2_ladder_start is not None:
            self.player_2_anim_pos, still_moving = self.animate_move(
                self.player_2_anim_pos, self.player_2_target_pos, self.animation_speed
            )
            if not still_moving:
                self.player_2_ladder_start = None
                self.player_2_ladder_end = None
        
        # Check if animating
        self.is_animating = (self.player_1_path_index < len(self.player_1_path)) or \
                           (self.player_2_path_index < len(self.player_2_path)) or \
                           (self.player_1_ladder_start is not None) or \
                           (self.player_2_ladder_start is not None)
    
    def check_win(self):
        """Check if any player won"""
        if self.player_1_pos >= 100:
            return 1
        elif self.player_2_pos >= 100:
            return 2
        return 0
    
    def run(self):
        """Main game loop"""
        running = True
        
        while running:
            self.clock.tick(60)
            
            if self.state == STATE_MENU:
                running = self.handle_menu_events()
                self.draw_menu()
            
            elif self.state == STATE_NAME_INPUT:
                running = self.handle_name_input_events()
                self.draw_name_input()
            
            elif self.state == STATE_PLAYING:
                running = self.handle_game_events()
                self.update_animation()
                self.update_pos(self.player_1_pos, self.player_2_pos)
                self.draw_hud()
                
                # Check win
                winner = self.check_win()
                if winner:
                    self.state = STATE_GAME_OVER
                
                pygame.display.update()
            
            elif self.state == STATE_PAUSED:
                running = self.handle_pause_events()
                self.draw_pause()
            
            elif self.state == STATE_GAME_OVER:
                winner = self.check_win()
                running = self.handle_game_over_events()
                self.draw_game_over(winner)
        
        pygame.quit()

# Run the game
if __name__ == "__main__":
    game = Game()
    game.run()
