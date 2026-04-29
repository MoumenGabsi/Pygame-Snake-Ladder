# Snake & Ladder Game - Quick Reference Guide

## 🎯 What Each Important Line Does

### Imports (Top of file)

```python
import pygame                    # Graphics & window management
import random                    # Generates random dice rolls
import math                      # sqrt() for distance calculation in animations
import json                      # Save/load high scores from JSON files
import os                        # Check if files exist
```

### Game Constants

```python
STATE_MENU = 0                  # Screen: Title screen
STATE_NAME_INPUT = 1            # Screen: Enter player names
STATE_PLAYING = 2               # Screen: Main game
STATE_PAUSED = 3                # Screen: Game paused
STATE_GAME_OVER = 4             # Screen: Victory screen

pos_data = [(10,523), ...]      # X,Y pixel positions for all 100 boxes
LADDERS = {1:38, 4:14, ...}     # Maps landing box → destination box
```

### Class: Circle (Player Token)

```python
class Circle:
    def __init__(self, x, y, height, line_width, color):
        self.x = x                     # X position on screen
        self.y = y                     # Y position on screen
        self.height = height           # Size (40 pixels)
        self.line_width = line_width   # Border thickness
        self.color = color             # RGB color (e.g., (26, 167, 236) for blue)

    def draw(self, window, border=None):
        center_x = self.x + (self.height // 2)  # Calculate circle center X
        center_y = self.y + (self.height // 2)  # Calculate circle center Y
        radius = self.height // 2               # Circle radius (half of height)

        if border:
            pygame.draw.circle(window, border, (center_x, center_y), radius)
            # Draws outer dark circle (outline)

        pygame.draw.circle(window, self.color, (center_x, center_y), radius - self.line_width)
        # Draws inner colored circle (fills the outline)
```

### Class: Game - Initialization

```python
class Game:
    def __init__(self):
        pygame.init()                           # Start Pygame
        pygame.mixer.init()                     # Start audio system

        self.window = pygame.display.set_mode((1000, 600))
        # Creates window: 1000 wide × 600 tall
        # Layout: [0-200: panel] [200-800: board] [800-1000: panel]

        self.clock = pygame.time.Clock()        # Timer for 60 FPS
        self.state = STATE_MENU                 # Current screen

        # Load main board image
        self.image = pygame.image.load("./assests/board.png")
        self.image = pygame.transform.scale(self.image, (600, 600))
        # Scales board to 600×600 pixels

        # Load dice images
        self.dices = []                         # Empty list for dice
        for x in range(1, 7):                   # Loop 1-6
            img = pygame.image.load(f"./assests/dice_{x}.jpeg")
            img = pygame.transform.scale(img, (40, 40))
            self.dices.append(img)              # Add to list
        # Result: self.dices[0] = dice1, self.dices[1] = dice2, etc

        # Load sounds
        self.sound_slide = pygame.mixer.Sound("./assests/sounds/slide.wav")
        self.sound_victory = pygame.mixer.Sound("./assests/sounds/victory.mp3")
        self.sound_whoosh = pygame.mixer.Sound("./assests/sounds/whoosh.wav")
        # Sound files ready to play instantly

        self.animation_speed = 0.12             # 12% per frame (smoother movement)
        self.reset_game()                       # Initialize variables
```

### Animation Function (Key Concept)

```python
def animate_move(self, current_pos, target_pos, speed):
    dx = target_pos[0] - current_pos[0]        # Difference in X
    dy = target_pos[1] - current_pos[1]        # Difference in Y
    distance = math.sqrt(dx**2 + dy**2)        # Total distance using Pythagorean theorem

    if distance < 2:                           # If 2 pixels or less
        return target_pos, False                # Snap to target, stop animating

    move_distance = distance * speed            # How far to move this frame
    # If speed=0.12, move 12% of remaining distance

    new_x = current_pos[0] + (dx / distance) * move_distance
    # Move X: current + (direction × amount)

    new_y = current_pos[1] + (dy / distance) * move_distance
    # Move Y: current + (direction × amount)

    return [new_x, new_y], True                 # New position, still moving flag
```

**How this creates smooth animation:**

- Frame 1: Move 12% → 88% remaining
- Frame 2: Move 12% of 88% → 77% remaining
- Frame 3: Move 12% of 77% → 68% remaining
- ...continues until within 2 pixels...
- Snap to exact target position

### Building Movement Path

```python
def build_movement_path(self, start_pos, end_pos):
    path = []
    for box_num in range(start_pos + 1, end_pos + 1):
        # range(6, 9) creates [6, 7, 8]
        path.append(list(pos_data[box_num - 1]))
        # pos_data is 0-indexed, boxes are 1-indexed
        # Box 6 is at index 5 → pos_data[5]
    return path
```

**Example:** Player at box 5, rolls 3

- `start_pos = 5, end_pos = 8`
- `range(6, 9)` → [6, 7, 8]
- Path contains pixel positions for boxes 6, 7, 8
- Player animates through each box

### Ladder/Snake Check

```python
def go_ladder(self, pos):
    if pos in LADDERS:                  # Is this box in our LADDERS dict?
        return LADDERS[pos]             # Yes → return destination
    return pos                          # No → return same position (no effect)
```

**Examples:**

- Land on 1 → LADDERS[1] = 38 → move to 38
- Land on 17 → LADDERS[17] = 7 → move to 7
- Land on 50 → 50 not in LADDERS → stay at 50

### Rendering the Board

```python
def update_pos(self, play_a_pos, play_b_pos, path_a=None, path_b=None):
    self.window.fill(self.LIGHT_BLUE)           # Clear screen to light blue

    self.window.blit(self.image, (200, 0))
    # Draw board image at position (200, 0)
    # This leaves 200 pixels on left (player panel) and 200 on right

    # Draw player circles
    player_1 = Circle(
        int(self.player_1_anim_pos[0]) + 200,   # Add 200 to convert from board coords to screen coords
        int(self.player_1_anim_pos[1]),
        40, 5, self.BLUE
    )
    player_1.draw(self.window, (30, 47, 121))   # Draw with dark blue border
```

**Coordinate System:**

- Board internal coordinates: 0-600 (relative to board)
- Screen coordinates: 0-1000
- To convert: screen_x = board_x + 200

### Drawing the HUD (Side Panels)

```python
def draw_hud(self):
    # LEFT PANEL
    pygame.draw.rect(self.window, (150, 150, 255), (0, 0, 200, 600))
    # Draw rectangle: color=(150,150,255), position=(0,0), size=200×600

    name_p1 = self.font_small.render(self.player_1_name[:12], True, self.BLACK)
    # Create text image of player name (first 12 characters)
    # [:12] means "take first 12 characters" to prevent overflow

    name_p1_rect = name_p1.get_rect(center=(100, 80))
    # Get rectangle for text, center it at (100, 80)

    self.window.blit(name_p1, name_p1_rect)
    # Draw text on window at calculated position
```

### Handling Dice Roll

```python
if event.key == pygame.K_SPACE and not self.is_animating:
    # Only roll if SPACE pressed AND not already animating

    self.current_player *= -1           # Switch: 1 → -1, -1 → 1
    self.data_sd = random.randint(0, 5)  # Roll: 0-5 (represents 1-6 when +1)

    dice_move = self.data_sd + 1        # Convert 0-5 to 1-6
    landing_pos = self.player_1_pos + dice_move  # Where player lands
    final_pos = self.go_ladder(landing_pos)     # Apply ladder/snake if any

    path = self.build_movement_path(self.player_1_pos, landing_pos)
    # Create list of intermediate boxes to hop through

    if final_pos != landing_pos:                # Ladder/snake effect?
        if final_pos < landing_pos:
            self.sound_whoosh.play()            # Going DOWN (snake)
        else:
            self.sound_slide.play()             # Going UP (ladder)

    self.player_1_pos = final_pos               # Update position
    self.update_pos(self.player_1_pos, self.player_2_pos, path_a=path)
    # Trigger rendering with new path
```

### Animation Update Loop

```python
def update_animation(self):
    # Phase 1: Moving through path boxes
    if self.player_1_path and self.player_1_path_index < len(self.player_1_path):
        # Still have boxes in path to visit

        self.player_1_anim_pos, still_moving = self.animate_move(
            self.player_1_anim_pos,         # Current position
            self.player_1_target_pos,       # Target box position
            self.animation_speed
        )

        if not still_moving:                # Reached this box?
            self.player_1_path_index += 1   # Move to next box in path

            if self.player_1_path_index < len(self.player_1_path):
                # More boxes in path
                self.player_1_target_pos = self.player_1_path[self.player_1_path_index]
            elif self.player_1_ladder_start is not None:
                # No more path boxes, but have ladder/snake to slide
                self.player_1_target_pos = self.player_1_ladder_end

    # Phase 2: Sliding on ladder/snake
    elif self.player_1_ladder_start is not None:
        self.player_1_anim_pos, still_moving = self.animate_move(
            self.player_1_anim_pos,
            self.player_1_target_pos,
            self.animation_speed
        )

        if not still_moving:                # Finished sliding?
            self.player_1_ladder_start = None  # Clear ladder flag
```

### Main Loop Structure

```python
def run(self):
    running = True

    while running:
        self.clock.tick(60)                 # Wait to maintain 60 FPS

        if self.state == STATE_MENU:
            running = self.handle_menu_events()     # Process input
            self.draw_menu()                        # Draw screen

        elif self.state == STATE_PLAYING:
            running = self.handle_game_events()     # Process input
            self.update_animation()                 # Update positions
            self.update_pos(self.player_1_pos, self.player_2_pos)  # Render
            self.draw_hud()                         # Draw info panels

            winner = self.check_win()               # Anyone at box 100?
            if winner:
                self.state = STATE_GAME_OVER        # Change screen

            pygame.display.update()                 # Show everything

    pygame.quit()  # Close window
```

**Each Frame (60 times per second):**

1. Wait for frame time
2. Check current state
3. Handle input
4. Update positions/animations
5. Render everything
6. Show on screen

---

## 🎮 Key Concepts

### Two-Phase Animation

```
Phase 1: Box Hopping
  5 → 6 → 7 → 8 → [lands on 8]

Phase 2: Ladder/Snake
  [if 8 has ladder to 25]
  8 → [smooth slide] → 25

Sound plays during Phase 2 (ladder/snake transition)
```

### State Machine

Every frame checks `self.state` and executes one branch. Single variable controls entire screen.

### Coordinate Transformation

Board uses 0-600 coords, screen uses 0-1000:

- Screen X = Board X + 200
- Player position on board (0-600) → rendered at screen (200-800)

### Smooth Movement

Distance-based interpolation with speed multiplier creates natural movement:

- Speed 0.12 = move 12% closer per frame
- Frame 1: 88% remaining, Frame 2: 77% remaining, etc.
- Exponential decay = smooth deceleration

---

## 📊 Data Flow

```
Player presses SPACE
    ↓
handle_game_events()
    ├─ Random dice roll (0-5)
    ├─ Calculate landing position
    ├─ Apply ladder/snake effect
    ├─ Build movement path
    ├─ Play appropriate sound
    └─ Update game state
    ↓
Each frame (60×):
    update_animation()
        ├─ Interpolate position 12% closer
        ├─ Check if reached next box
        └─ Eventually reach final position
    ↓
    update_pos()
        ├─ Clear screen
        ├─ Draw board
        └─ Draw players at current positions
    ↓
    pygame.display.update()
        └─ Show on screen
```

---

## 🔊 Sound Triggers

```python
if final_pos < landing_pos:
    self.sound_whoosh.play()  # Landing on SNAKE (going DOWN)
else:
    self.sound_slide.play()   # Landing on LADDER (going UP)

# Victory sound
self.sound_victory.play()     # When reaching box 100
```

---

## 🎯 File Structure

```
pygame_snake_ladder-main/
├── main.py                       # Main game (what we've been editing)
├── test_main.py                  # Testing version with config
├── COMPREHENSIVE_GUIDE.md        # Detailed documentation
├── DOCUMENTATION.md              # Original documentation
├── requirements.txt              # pygame-ce==2.5.7
├── assests/
│   ├── board.png                 # 600×600 game board
│   ├── dice_1.jpeg through dice_6.jpeg
│   ├── fonts/
│   │   └── Game_Of_Squids.ttf    # Game font
│   └── sounds/
│       ├── slide.wav             # Ladder sound
│       ├── whoosh.wav            # Snake sound
│       └── victory.mp3           # Win sound
└── .venv/                        # Python virtual environment
```

Now you have complete documentation of the entire project! 📚
