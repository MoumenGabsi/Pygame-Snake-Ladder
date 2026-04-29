# Snake & Ladder Game - Complete Project Guide

## 📋 Table of Contents
1. [Project Overview](#project-overview)
2. [Game Architecture](#game-architecture)
3. [Data Structures](#data-structures)
4. [Game States](#game-states)
5. [Class: Circle](#class-circle)
6. [Class: Game](#class-game)
7. [All Functions Explained](#all-functions-explained)
8. [Game Flow Diagram](#game-flow-diagram)
9. [Game Mechanics](#game-mechanics)
10. [Sound System](#sound-system)
11. [Important Line Explanations](#important-line-explanations)

---

## 🎮 Project Overview

**Snake & Ladder Game** is a 2-player educational game built with Pygame-CE where:
- Two players compete to reach box 100 first
- Players roll dice and move across a 10×10 board
- Landing on certain boxes triggers ladders (go UP) or snakes (go DOWN)
- Smooth animations show box-by-box movement
- Sound effects provide audio feedback
- Complete game UI with menus, pause, and win screen

**Technology Stack:**
- Python 3.14.3
- Pygame-CE 2.5.7 (Community Edition for Python 3.14 support)
- OOP Architecture using a Game class
- State Machine for screen management

---

## 🏗️ Game Architecture

The game uses **Object-Oriented Programming** with a single main `Game` class that controls everything:

```
Game Class
├── Initialization (__init__)
├── Game Management (reset_game, save_high_score, load_high_score)
├── Animation System (animate_move, update_animation)
├── Game Logic (build_movement_path, go_ladder, check_win)
├── Rendering (draw_menu, draw_name_input, draw_hud, draw_pause, draw_game_over, update_pos)
├── Event Handling (handle_menu_events, handle_name_input_events, handle_game_events, etc.)
└── Main Loop (run)
```

---

## 📊 Data Structures

### 1. `pos_data` - Board Box Coordinates
```python
pos_data = [(10, 523), (70, 523), ..., (10, 10)]  # 100 tuples for 100 boxes
```
- **Purpose:** Stores pixel coordinates for each of the 100 game boxes
- **Structure:** Each tuple is `(x, y)` pixel position
- **Layout:** 
  - Boxes 1-10: Row 1 (left to right)
  - Boxes 11-20: Row 2 (right to left) - alternating direction
  - ... continues for 10 rows
- **Box 1:** `(10, 523)` - bottom-left
- **Box 100:** `(10, 10)` - top-left

**Why this matters:** When a player is on box N, their position is `pos_data[N-1]`

### 2. `LADDERS` Dictionary - Ladder & Snake Mappings
```python
LADDERS = {1:38, 4:14, 9:31, 21:42, 28:84, 51:67, 72:91, 80:99, 17:7, 54:34, 64:60, 87:36, 93:73, 94:75, 98:79}
```
- **Purpose:** Maps landing boxes to final destinations
- **Key:** Box where player lands
- **Value:** Box where player ends up
- **Ladders:** `key < value` (going UP, e.g., 1→38)
- **Snakes:** `key > value` (going DOWN, e.g., 17→7)

**Example:** Land on box 1 → instantly teleport to box 38

### 3. Game States
```python
STATE_MENU = 0           # Start screen
STATE_NAME_INPUT = 1     # Enter player names
STATE_PLAYING = 2        # Main game loop
STATE_PAUSED = 3         # Pause screen
STATE_GAME_OVER = 4      # Victory screen
```

---

## 🔄 Game States (State Machine)

```
START
  ↓
[STATE_MENU] ← Player sees title, presses SPACE
  ↓
[STATE_NAME_INPUT] ← Players enter names, press ENTER
  ↓
[STATE_PLAYING] ← Main game (press SPACE to roll, P to pause)
  ├→ [STATE_PAUSED] ← Press P (press P again to resume or ESC to menu)
  └→ [STATE_GAME_OVER] ← Someone reaches box 100
       ↓
       [STATE_MENU] ← Press SPACE to go to menu or ESC to quit
```

---

## 🎨 Class: Circle

**Purpose:** Represents a player token (the colored circle on the board)

```python
class Circle:
    def __init__(self, x, y, height, line_width, color):
        self.x = x              # X pixel coordinate
        self.y = y              # Y pixel coordinate
        self.height = height    # Size (40 pixels)
        self.line_width = width # Border thickness (5 pixels)
        self.color = color      # RGB color tuple
    
    def draw(self, window, border=None):
        # Draws the circle on the screen
        # If border specified, draws outer dark circle first
        # Then draws main colored circle on top
```

**Used by:** `update_pos()` to draw Player 1 (Blue) and Player 2 (Green)

**Example Usage:**
```python
player_1 = Circle(250, 500, 40, 5, self.BLUE)  # Create blue circle at (250, 500)
player_1.draw(self.window, (30, 47, 121))       # Draw with dark blue border
```

---

## 🎮 Class: Game (Main Controller)

### `__init__()` - Initialization
**Purpose:** Set up the entire game

```python
def __init__(self):
    pygame.init()                           # Initialize Pygame
    pygame.mixer.init()                     # Initialize audio system
    self.window = pygame.display.set_mode((1000, 600))  # Create 1000×600 window
    self.state = STATE_MENU                 # Start at menu
    
    # Load board image and scale to 600×600
    self.image = pygame.image.load("./assests/board.png")
    self.image = pygame.transform.scale(self.image, (600, 600))
    
    # Load and scale dice images (6 dice faces)
    self.dices = []
    for x in range(1, 7):
        img = pygame.image.load(f"./assests/dice_{x}.jpeg")
        img = pygame.transform.scale(img, (40, 40))
        self.dices.append(img)
    
    # Load sound effects
    self.sound_slide = pygame.mixer.Sound("./assests/sounds/slide.wav")
    self.sound_victory = pygame.mixer.Sound("./assests/sounds/victory.mp3")
    self.sound_whoosh = pygame.mixer.Sound("./assests/sounds/whoosh.wav")
    
    self.reset_game()  # Initialize game variables
```

**Key Lines:**
- `pygame.mixer.init()` - Enables audio support
- `self.dices.append(img)` - Creates list of 6 dice images [0-5] for quick access
- Sound files loaded once for efficiency (not every time they're played)

---

## 🔧 All Functions Explained

### 1. `reset_game()`
**Purpose:** Initialize/reset all game variables for a new game

```python
def reset_game(self):
    self.player_1_pos = 1                      # Player 1 starts at box 1
    self.player_2_pos = 1                      # Player 2 starts at box 1
    self.player_1_anim_pos = [25, 523]         # Current animation position
    self.player_2_anim_pos = [10, 523]         # Used during smooth movement
    self.player_1_target_pos = [25, 523]       # Where to animate towards
    self.player_2_target_pos = [10, 523]
    
    self.player_1_path = []                    # List of boxes to traverse
    self.player_1_path_index = 0               # Current index in path
    self.player_1_ladder_start = None          # Starting box of ladder/snake
    self.player_1_ladder_end = None            # Ending box of ladder/snake
    
    self.is_animating = False                  # Animation status
    self.current_player = 1                    # Whose turn (1 or -1)
    self.data_sd = 0                           # Current dice result (0-5)
    self.player_1_score = 0                    # Points earned
    self.player_2_score = 0
```

**When Called:** 
- When game starts (`__init__`)
- When starting a new game (after name input)

---

### 2. `load_high_score()` & `save_high_score(score)`
**Purpose:** Persist high score to disk

```python
def load_high_score(self):
    if os.path.exists(self.high_score_file):  # Check if file exists
        try:
            with open(self.high_score_file, 'r') as f:
                data = json.load(f)            # Read JSON file
                return data.get("high_score", 0)
        except:
            return 0                            # If error, return 0
    return 0                                    # If no file, return 0
```

**File Format:** `{"high_score": 45}`

---

### 3. `animate_move(current_pos, target_pos, speed)`
**Purpose:** Smoothly move from one position to another (box-by-box animation)

```python
def animate_move(self, current_pos, target_pos, speed):
    dx = target_pos[0] - current_pos[0]        # Distance in X
    dy = target_pos[1] - current_pos[1]        # Distance in Y
    distance = math.sqrt(dx**2 + dy**2)        # Total distance (Pythagorean theorem)
    
    if distance < 2:                            # If close enough, snap to target
        return target_pos, False
    
    move_distance = distance * speed            # Move 12% closer each frame (speed=0.12)
    new_x = current_pos[0] + (dx / distance) * move_distance
    new_y = current_pos[1] + (dy / distance) * move_distance
    
    return [new_x, new_y], True                 # Return new position and "still moving" flag
```

**How It Works:**
- Called 60 times per second (60 FPS)
- Each frame moves 12% closer to target
- Creates exponential decay animation (fast start, slow finish)
- Returns `True` if still moving, `False` if reached target

**Example:** Moving from box 1 to box 2
- Frame 1: 88% remaining
- Frame 2: 77% remaining
- Frame 3: 68% remaining
- Eventually reaches target

---

### 4. `build_movement_path(start_pos, end_pos)`
**Purpose:** Create list of intermediate boxes to traverse

```python
def build_movement_path(self, start_pos, end_pos):
    path = []
    for box_num in range(start_pos + 1, end_pos + 1):  # From next box to landing box
        path.append(list(pos_data[box_num - 1]))       # Get pixel coordinates
    return path
```

**Example:** Player at box 5, rolls 3
- `start_pos = 5, end_pos = 8`
- Creates path: `[pos_data[6], pos_data[7]]` (boxes 7, 8)
- Player animates through boxes 6, 7, 8 sequentially

**Why Two-Phase?**
1. **Phase 1:** Hop through all boxes (path)
2. **Phase 2:** If ladder/snake, slide to final position

---

### 5. `go_ladder(pos)`
**Purpose:** Check if landing position has ladder/snake effect

```python
def go_ladder(self, pos):
    if pos in LADDERS:              # Check if this box is in LADDERS dictionary
        return LADDERS[pos]         # Return destination box
    return pos                      # No effect, return same box
```

**Used by:** Game logic to determine if player should be moved after landing

---

### 6. `update_pos(play_a_pos, play_b_pos, path_a=None, path_b=None)`
**Purpose:** Update animation state and render everything on screen

```python
def update_pos(self, play_a_pos, play_b_pos, path_a=None, path_b=None):
    # Update paths if new movement started
    if path_a is not None:
        self.player_1_path = path_a
        self.player_1_path_index = 0            # Reset animation to start of path
    
    # Fill background with light blue
    self.window.fill(self.LIGHT_BLUE)
    
    # Draw board at position (200, 0) - offset from left side panel
    self.window.blit(self.image, (200, 0))
    
    # Render player circles
    if play_a_pos == play_b_pos:               # Same box?
        # Offset positions so they don't overlap
        player_1 = Circle(int(self.player_1_anim_pos[0]) + 200, int(self.player_1_anim_pos[1])+10, 40, 5, self.BLUE)
        player_2 = Circle(int(self.player_2_anim_pos[0]) + 200, int(self.player_2_anim_pos[1])-10, 40, 5, self.GREEN)
    else:                                       # Different boxes?
        # Draw normally
        player_1 = Circle(int(self.player_1_anim_pos[0]) + 200, int(self.player_1_anim_pos[1]), 40, 5, self.BLUE)
        player_2 = Circle(int(self.player_2_anim_pos[0]) + 200, int(self.player_2_anim_pos[1]), 40, 5, self.GREEN)
    
    player_1.draw(self.window, (30, 47, 121))
    player_2.draw(self.window, (20, 91, 15))
```

**Key Details:**
- `+200` offset because board is at x=200 (left 200px is player panel)
- `+10` and `-10` offset prevents overlap when on same box
- Called every frame to keep everything synchronized

---

### 7. `draw_hud()`
**Purpose:** Draw player information panels on sides

```python
def draw_hud(self):
    # LEFT PANEL (Player 1 - Blue)
    pygame.draw.rect(self.window, (150, 150, 255), (0, 0, 200, 600))
    
    # Draw Player 1 name
    name_p1 = self.font_small.render(self.player_1_name[:12], True, self.BLACK)
    name_p1_rect = name_p1.get_rect(center=(100, 80))
    self.window.blit(name_p1, name_p1_rect)
    
    # Draw Player 1 current box
    pos_p1 = self.font_small.render(f"Box: {self.player_1_pos}", True, self.BLACK)
    pos_p1_rect = pos_p1.get_rect(center=(100, 150))
    self.window.blit(pos_p1, pos_p1_rect)
    
    # RIGHT PANEL (Player 2 - Green)
    pygame.draw.rect(self.window, (150, 255, 150), (800, 0, 200, 600))
    # ... similar code for Player 2 ...
    
    # CENTER - Dice display
    self.window.blit(self.dices[self.data_sd], (460, 545))
```

**Layout:**
- 0-200px: Left panel (Player 1)
- 200-800px: Game board
- 800-1000px: Right panel (Player 2)

---

### 8. Screen Drawing Functions (`draw_menu`, `draw_name_input`, `draw_pause`, `draw_game_over`)

#### `draw_menu()`
Shows start screen with title

#### `draw_name_input()`
Two input fields with TAB to switch between them

#### `draw_pause()`
Dark overlay with "PAUSED" text

#### `draw_game_over(winner)`
Winner's color as background, their name + "WINS"

---

### 9. Event Handling Functions

#### `handle_game_events()`
**Purpose:** Process player input during gameplay

```python
if event.key == pygame.K_SPACE and not self.is_animating:  # SPACE to roll
    self.current_player *= -1          # Switch player (1 ↔ -1)
    self.data_sd = random.randint(0, 5)  # Roll dice (0-5)
    
    if self.current_player == 1:       # Player 1's turn
        # Calculate new position
        landing_pos = self.player_1_pos + self.data_sd + 1
        final_pos = self.go_ladder(landing_pos)  # Apply ladder/snake
        
        # Build animation path
        path = self.build_movement_path(self.player_1_pos, landing_pos)
        
        # Check for ladder/snake sound
        if final_pos != landing_pos:
            if final_pos < landing_pos:
                self.sound_whoosh.play()  # Snake (going down)
            else:
                self.sound_slide.play()   # Ladder (going up)
        
        self.player_1_pos = final_pos
        self.update_pos(self.player_1_pos, self.player_2_pos, path_a=path)
```

**Key Controls:**
- `SPACE`: Roll dice
- `P`: Pause/Resume
- `ESC`: Return to menu
- `TAB` (during name input): Switch fields
- `ENTER` (during name input): Start game

---

### 10. `update_animation()`
**Purpose:** Update player positions frame-by-frame during animation

```python
def update_animation(self):
    # Handle Player 1 moving through path
    if self.player_1_path and self.player_1_path_index < len(self.player_1_path):
        self.player_1_anim_pos, still_moving = self.animate_move(
            self.player_1_anim_pos, 
            self.player_1_target_pos, 
            self.animation_speed
        )
        if not still_moving:                    # Reached this box
            self.player_1_path_index += 1       # Move to next box
            if self.player_1_path_index < len(self.player_1_path):
                self.player_1_target_pos = self.player_1_path[self.player_1_path_index]
            elif self.player_1_ladder_start is not None:  # Ladder/snake phase
                self.player_1_target_pos = self.player_1_ladder_end
    
    # Handle ladder/snake animation phase
    elif self.player_1_ladder_start is not None:
        self.player_1_anim_pos, still_moving = self.animate_move(
            self.player_1_anim_pos, 
            self.player_1_target_pos, 
            self.animation_speed
        )
        if not still_moving:
            self.player_1_ladder_start = None   # Animation complete
```

**Two-Phase Animation:**
1. **Path Phase:** Move through intermediate boxes
2. **Ladder Phase:** Slide to final position on ladder/snake

---

### 11. `check_win()`
**Purpose:** Check if anyone reached box 100

```python
def check_win(self):
    if self.player_1_pos >= 100:
        return 1                    # Player 1 wins
    elif self.player_2_pos >= 100:
        return 2                    # Player 2 wins
    return 0                        # No winner yet
```

---

### 12. `run()`
**Purpose:** Main game loop (60 FPS)

```python
def run(self):
    running = True
    
    while running:
        self.clock.tick(60)         # Limit to 60 frames per second
        
        if self.state == STATE_MENU:
            running = self.handle_menu_events()
            self.draw_menu()
        
        elif self.state == STATE_NAME_INPUT:
            running = self.handle_name_input_events()
            self.draw_name_input()
        
        elif self.state == STATE_PLAYING:
            running = self.handle_game_events()
            self.update_animation()             # Update positions
            self.update_pos(self.player_1_pos, self.player_2_pos)  # Render
            self.draw_hud()                     # Draw info panels
            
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
    
    pygame.quit()  # Close window
```

**Execution Order Each Frame:**
1. Tick at 60 FPS
2. Handle player input (keypresses)
3. Update animations
4. Render everything
5. Update display

---

## 📊 Game Flow Diagram

```
PROGRAM START
    ↓
__init__() - Initialize Game
    ├─ pygame.init()
    ├─ Load images (board, dice)
    ├─ Load sounds
    └─ reset_game()
    ↓
run() - Start Main Loop
    ↓
┌─ Tick 60 FPS ─────────────┐
│                           │
│  if STATE_MENU:           │
│  ├─ Draw menu             │
│  └─ SPACE → STATE_NAME_INPUT
│                           │
│  if STATE_NAME_INPUT:     │
│  ├─ Draw name boxes       │
│  ├─ TAB to switch         │
│  └─ ENTER → STATE_PLAYING
│                           │
│  if STATE_PLAYING:        │
│  ├─ Handle input (SPACE to roll)
│  ├─ Update animations     │
│  ├─ Check ladder/snake    │
│  ├─ Render board & players
│  ├─ P → STATE_PAUSED      │
│  └─ Reach box 100 → STATE_GAME_OVER
│                           │
│  if STATE_PAUSED:         │
│  ├─ Draw overlay          │
│  ├─ P → STATE_PLAYING     │
│  └─ ESC → STATE_MENU      │
│                           │
│  if STATE_GAME_OVER:      │
│  ├─ Play victory sound    │
│  ├─ Draw winner screen    │
│  ├─ SPACE → STATE_MENU    │
│  └─ ESC → Quit            │
│                           │
└───────────────────────────┘
```

---

## 🎲 Game Mechanics

### 1. Dice Roll System
```python
self.data_sd = random.randint(0, random.randint(0, 5))
```
- Generates random number 0-5 (represents dice showing 1-6 when +1 applied)
- Accessed as `self.dices[self.data_sd]` to show dice image

### 2. Movement System (Two-Phase)

**Phase 1: Box Hopping**
- Build path of boxes between current and landing position
- Animate through each box sequentially
- Player hops: Box 5 → 6 → 7 → 8

**Phase 2: Ladder/Snake Effect**
- If landing position has ladder/snake, apply effect
- Smooth slide from landing box to final box
- Play appropriate sound (slide for ladder, whoosh for snake)

### 3. Position Offset
When two players on same box:
- Player 1: Y offset +10 pixels
- Player 2: Y offset -10 pixels
- Prevents complete overlap

---

## 🔊 Sound System

**Three Sound Effects:**

| Sound | Trigger | File |
|-------|---------|------|
| Slide | Landing on ladder (going up) | `slide.wav` |
| Whoosh | Landing on snake (going down) | `whoosh.wav` |
| Victory | Winning the game | `victory.mp3` |

**Detection Logic:**
```python
if final_pos < landing_pos:     # Going DOWN
    self.sound_whoosh.play()    # Snake sound
else:                           # Going UP
    self.sound_slide.play()     # Ladder sound
```

---

## 🖥️ Important Line Explanations

### Window Setup
```python
self.window = pygame.display.set_mode((1000, 600))
# Creates 1000×600 pixel window
# 1000 = 200 (left panel) + 600 (board) + 200 (right panel)
# 600 = board height
```

### Board Rendering with Offset
```python
self.window.blit(self.image, (200, 0))
# Draws 600×600 board starting at pixel 200
# Left 200px reserved for Player 1 panel
# Right 200px reserved for Player 2 panel
```

### Player Rendering with Offset
```python
player_1 = Circle(int(self.player_1_anim_pos[0]) + 200, ...)
# Animation position is relative to board (0-600)
# +200 offset converts to window coordinates
```

### Smooth Animation
```python
move_distance = distance * speed  # speed = 0.12
# Each frame: move 12% of remaining distance
# Creates smooth, exponential deceleration
```

### Dice Selection
```python
self.window.blit(self.dices[self.data_sd], (460, 545))
# self.data_sd ranges 0-5
# Indexes into self.dices list [0] = dice 1, [1] = dice 2, etc
```

### Path Building Logic
```python
for box_num in range(start_pos + 1, end_pos + 1):
# If at box 5, roll 3: range(6, 9) → boxes 6, 7, 8
# Creates smooth hopping animation
```

### Ladder/Snake Detection
```python
if pos in LADDERS:
    return LADDERS[pos]
# Checks if position exists as key in LADDERS dict
# Returns destination if found, else returns same position
```

### Screen Center Position
```python
title_rect.center = (500, 150)
# Window width 1000 → center is 500
# Used for centering text on all menus
```

### State Machine Switching
```python
self.state = STATE_PLAYING  # Just change this single variable
# run() loop checks state and executes appropriate branch
# Clean separation of concerns
```

---

## 🔧 How to Modify

### Change Colors
```python
self.BLUE = (26, 167, 236)      # RGB values
self.GREEN = (27, 121, 20)      # Modify these tuples
```

### Change Animation Speed
```python
self.animation_speed = 0.12     # Higher = faster (0.20 = very fast)
```

### Add New Ladder/Snake
```python
LADDERS = {1:38, 4:14, 9:31, ...}
# Add entry: box_landing: box_destination
# 50:80 means landing on 50 sends you to 80 (ladder)
# 60:10 means landing on 60 sends you to 10 (snake)
```

### Change Board Size
- Modify window size: `set_mode((1000, 600))`
- Adjust panel sizes and board offset
- Update pos_data with new coordinates

### Add Sound Toggle
- Add pause menu option to mute/unmute
- Set volume: `self.sound_slide.set_volume(0.0)` to mute

---

## 📚 Summary

This game demonstrates:
- **OOP:** Single Game class managing everything
- **State Machine:** Clean state transitions
- **Graphics:** Image rendering, text rendering, shapes
- **Animation:** Smooth interpolation using exponential decay
- **Audio:** Sound effects triggered by game events
- **Data Structure:** Dictionaries for mapping, lists for paths
- **Game Logic:** Turn-based gameplay, rule enforcement
- **UI/UX:** Multiple screens, input handling, visual feedback

Everything flows through the `Game` class which maintains state and orchestrates all systems to create a complete, functional game! 🎮
