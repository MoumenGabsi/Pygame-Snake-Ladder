# Snake & Ladder Game - Complete Documentation

## Table of Contents

1. [Project Overview](#project-overview)
2. [Key Data Structures](#key-data-structures)
3. [Core Functions](#core-functions)
4. [Main Game Loop](#main-game-loop)
5. [Game Flow](#game-flow)
6. [Key Mechanics](#key-mechanics)
7. [Controls](#controls)
8. [File Structure](#file-structure)

---

## Project Overview

This is a 2-player Snake and Ladder board game built with Pygame featuring:

- **Smooth animations**: Players smoothly transition between boxes instead of teleporting
- **Ladder/Snake mechanics**: Land on a ladder to climb up, or a snake to slide down
- **Box-by-box movement**: Players hop through each box sequentially for visual appeal
- **Dynamic player positioning**: When both players land on the same box, they're slightly offset so they don't overlap
- **Randomized dice**: Press SPACE to roll and move

---

## Key Data Structures

### 1. `pos_data` - Board Coordinates

```python
pos_data = [(10, 523), (70, 523), (130, 523), ..., (10, 10)]
```

**What it is**: A list of 100 (x, y) pixel positions representing the center of each board box

**How it works**:

- Box 1 is at index 0: (10, 523)
- Box 100 is at index 99: (10, 10)
- The board follows a **snake pattern**:
  - Boxes 1-10: Left to right at bottom
  - Boxes 11-20: Right to left (reversed)
  - Boxes 21-30: Left to right again
  - Pattern repeats for 100 boxes (10×10 grid)

**Purpose**: Maps logical box numbers to actual screen pixel coordinates for rendering

**Example**: To find pixel position of box 15:

```python
box_15_position = pos_data[14]  # Index 14 for box 15
# Result: approximately (490, 466)
```

---

### 2. Position & Animation Variables

| Variable                | Type   | Purpose                                                  |
| ----------------------- | ------ | -------------------------------------------------------- |
| `player_1_pos`          | int    | Current box number for player 1 (1-100)                  |
| `player_2_pos`          | int    | Current box number for player 2 (1-100)                  |
| `player_1_anim_pos`     | [x, y] | Real-time animated position (updates every frame)        |
| `player_1_target_pos`   | [x, y] | Destination coordinate for current animation             |
| `player_1_path`         | list   | All box coordinates to traverse this turn                |
| `player_1_path_index`   | int    | Current position in the path (0 = first box)             |
| `player_1_ladder_start` | int    | Box number where ladder/snake animation begins           |
| `player_1_ladder_end`   | [x, y] | Pixel coordinate where ladder/snake ends                 |
| `is_animating`          | bool   | Whether any player is currently moving                   |
| `animation_speed`       | float  | Speed multiplier (0.12 = move 12% of distance per frame) |

---

## Core Functions

### 1. `build_movement_path(start_pos, end_pos)`

```python
def build_movement_path(start_pos, end_pos):
    """Create a list of box positions from start to end"""
    path = []
    for box_num in range(start_pos + 1, end_pos + 1):
        path.append(list(pos_data[box_num - 1]))
    return path
```

**Purpose**: Generate the animation path for box-by-box movement

**Parameters**:

- `start_pos`: Starting box number (e.g., 5)
- `end_pos`: Ending box number (e.g., 9)

**Returns**: List of pixel coordinates for boxes between start and end (inclusive of end)

**Example**:

```python
path = build_movement_path(5, 9)
# Returns: [pos_data[5], pos_data[6], pos_data[7], pos_data[8]]
# (pixels for boxes 6, 7, 8, 9)
```

**Why it matters**: Without this, players would jump directly. With it, they hop through each intermediate box.

---

### 2. `animate_move(current_pos, target_pos, speed)`

```python
def animate_move(current_pos, target_pos, speed):
    """Smoothly interpolate between current and target position"""
    dx = target_pos[0] - current_pos[0]
    dy = target_pos[1] - current_pos[1]
    distance = math.sqrt(dx**2 + dy**2)

    if distance < 2:  # Close enough to target
        return target_pos, False

    # Move towards target
    move_distance = distance * speed
    new_x = current_pos[0] + (dx / distance) * move_distance
    new_y = current_pos[1] + (dy / distance) * move_distance

    return [new_x, new_y], True
```

**Purpose**: Calculate smooth animation between two points

**How it works**:

1. Calculate direction vector from current → target
2. Calculate Euclidean distance
3. If less than 2 pixels away, snap to target (reached it)
4. Otherwise, move `speed` fraction of remaining distance
5. Return new position and whether still moving

**Parameters**:

- `current_pos`: [x, y] current location
- `target_pos`: [x, y] destination
- `speed`: 0.12 means move 12% closer each frame

**Returns**: `([new_x, new_y], still_moving)`

**Example with speed=0.12**:

- Frame 1: Move to 88% of distance remaining
- Frame 2: Move to 88% of new distance
- Takes ~10 frames to reach target (exponential decay)

---

### 3. `circle` Class

```python
class circle():
    def __init__(self, x, y, height, line_width, color:tuple):
        self.x = x
        self.y = y
        self.height = height
        self.line_width = line_width
        self.color = color

    def draw(self, window, border=None):
        if border:
            pygame.draw.circle(window, border, (self.x+(self.height//2),
                               self.y+(self.height//2)), self.height//2)
        pygame.draw.circle(window, self.color, (self.x+(self.height//2),
                           self.y+(self.height//2)), (self.height//2)-(self.line_width))
```

**Purpose**: Represents a player token on the board

**Parameters**:

- `x, y`: Top-left corner of bounding box
- `height`: Size of the circle (40 pixels)
- `line_width`: Border thickness (5 pixels)
- `color`: RGB tuple (blue or green)

**How draw() works**:

1. If border provided: Draw outer circle in border color (creates visible edge)
2. Draw inner circle in player color with reduced radius (creates donut effect)
3. This creates a filled circle with a distinct border

**Example**:

```python
player_1 = circle(25, 523, 40, 5, (26, 167, 236))  # Blue player
player_1.draw(window, (30, 47, 121))  # With dark blue border
```

---

### 4. `draw_game()`

```python
def draw_game():
    img_surface.blit(image, (0, 0))
    window.blit(img_surface,(0, 0))
    pygame.draw.rect(window, (121, 126, 246), (0, 560, 600, 40))
    pygame.display.update()
```

**Purpose**: Initial setup and rendering of the game board

**What it does**:

1. `img_surface.blit(image, (0, 0))`: Draw board image onto intermediate surface
2. `window.blit(img_surface, (0, 0))`: Copy surface to display window
3. `pygame.draw.rect()`: Draw blue bar at bottom (560 is y-coordinate, 40 is height)
4. `pygame.display.update()`: Refresh screen

**Why two surfaces?**: Using an intermediate surface (`img_surface`) allows clean layering of board + players

---

### 5. `change_dice(data_sd)`

```python
def change_dice(data_sd):
    # Clear the dice area by redrawing the bottom bar
    pygame.draw.rect(window, (121, 126, 246), (0, 560, 600, 40))
    # Draw the new dice
    window.blit(dices[data_sd], (260, 560))
    pygame.display.update()
```

**Purpose**: Display current dice roll value

**Parameters**:

- `data_sd`: Dice index (0-5 representing dice showing 1-6)

**What it does**:

1. Clears previous dice image by redrawing the blue bar
2. Draws new dice image at coordinates (260, 560)
3. Updates display

**Why clear first?**: Without clearing, old dice images stack, creating a "trail" effect

---

### 6. `go_ladder(pos)`

```python
def go_ladder(pos=0):
    LADDERS = {
        1:38, 4:14, 9:31, 21:42, 28:84, 51:67, 72:91, 80:99,
        17:7, 54:34, 64:60, 87:36, 93:73, 94:75, 98:79
    }
    if pos in LADDERS.keys():
        return LADDERS[pos]
    else:
        return pos
```

**Purpose**: Apply ladder/snake effects when landing on a box

**How it works**:

- Dictionary maps "snake/ladder start box" → "destination box"
- If player lands on a key, they're moved to the value
- Otherwise, return original position

**Example**:

- Land on box 28 → Returns 84 (climb ladder)
- Land on box 64 → Returns 60 (slide down snake)
- Land on box 50 → Returns 50 (no ladder/snake)

**The ladders/snakes defined**:

- Ladders (go up): 1→38, 4→14, 9→31, 21→42, 28→84, 51→67, 72→91, 80→99
- Snakes (go down): 17→7, 54→34, 64→60, 87→36, 93→73, 94→75, 98→79

---

### 7. `check_win()`

```python
def check_win():
    if player_1_pos >= 100:
        show_winner("1")
    elif player_2_pos >= 100:
        show_winner("2")
```

**Purpose**: Check if either player reached the winning box (100)

**How it works**:

- Checks if player 1 or 2 position ≥ 100
- If true, calls `show_winner()` to display winner screen
- Game loop doesn't explicitly break (loop ends when window closes)

---

### 8. `show_winner(winner)`

```python
def show_winner(winner):
    font = pygame.font.Font("./assests/fonts/Game_Of_Squids.ttf", 32)
    window.fill((0,180,216))  # Light blue background
    if winner=="1":
        text = font.render("Blue won", True, (0, 0, 0))
    elif winner=="2":
        text = font.render("Green won", True, (0, 0, 0))
    text_rect = text.get_rect()
    text_rect.topleft = (200, 250)
    window.blit(text, text_rect)
    pygame.display.update()
```

**Purpose**: Display winner announcement

**What it does**:

1. Load custom font from assets
2. Fill entire window with light blue
3. Render "Blue won" or "Green won" in black
4. Center text at position (200, 250)
5. Update display

---

### 9. `update_pos(play_a_pos, play_b_pos, path_a=None, path_b=None)`

```python
def update_pos(play_a_pos, play_b_pos, path_a=None, path_b=None):
    global player_1_target_pos, player_2_target_pos, player_1_path, player_2_path
    global player_1_path_index, player_2_path_index

    # Update paths if provided (new move)
    if path_a is not None:
        player_1_path = path_a
        player_1_path_index = 0
        if player_1_path:
            player_1_target_pos = player_1_path[0]

    if path_b is not None:
        player_2_path = path_b
        player_2_path_index = 0
        if player_2_path:
            player_2_target_pos = player_2_path[0]

    img_surface.blit(image, (0, 0))
    window.blit(img_surface, (0, 0))

    # Render players at their animated positions
    if play_a_pos != 0 and play_b_pos != 0:
        if play_a_pos == play_b_pos:
            # Same box - apply offset to separate them
            player_1 = circle(int(player_1_anim_pos[0]), int(player_1_anim_pos[1])+10, 40, 5, BLUE)
            player_2 = circle(int(player_2_anim_pos[0]), int(player_2_anim_pos[1])-10, 40, 5, GREEN)
        else:
            # Different boxes - render normally
            player_1 = circle(int(player_1_anim_pos[0]), int(player_1_anim_pos[1]), 40, 5, BLUE)
            player_2 = circle(int(player_2_anim_pos[0]), int(player_2_anim_pos[1]), 40, 5, GREEN)
        player_1.draw(window, (30, 47, 121))
        player_2.draw(window, (20, 91, 15))
    pygame.display.update()
```

**Purpose**: Main rendering function and animation path setup

**What it does**:

1. **Path setup**: If new path provided, initialize it for animation
2. **Rendering**:
   - Draw board background
   - Check if both players on same box
   - If yes: Offset them (+10/-10 pixels vertically)
   - If no: Render at exact positions
3. **Display**: Update screen

**Why offset on same box?**: Prevents complete overlap when both players land on same box

---

## Main Game Loop

### `main_game()` - Overall Structure

```python
def main_game():
    # === INITIALIZATION ===
    player_1_pos = 1
    player_2_pos = 1
    player = 1  # 1 = player 1's turn, -1 = player 2's turn
    data_sd = random.randint(0, random.randint(0, 5))

    while loop:
        # === ANIMATION UPDATE (Every Frame) ===
        # === EVENT HANDLING (Player Input) ===
        # === RENDER ===
```

---

### Animation Update Phase (60 times per second)

```python
# UPDATE PLAYER 1 ANIMATION
if player_1_path and player_1_path_index < len(player_1_path):
    player_1_anim_pos, still_moving = animate_move(player_1_anim_pos, player_1_target_pos, animation_speed)
    if not still_moving:  # Reached current target box
        player_1_path_index += 1  # Move to next box in path
        if player_1_path_index < len(player_1_path):
            player_1_target_pos = player_1_path[player_1_path_index]
        elif player_1_ladder_start is not None:  # Start ladder/snake
            player_1_target_pos = player_1_ladder_end
elif player_1_ladder_start is not None:  # Animating ladder/snake slide
    player_1_anim_pos, still_moving = animate_move(player_1_anim_pos, player_1_target_pos, animation_speed)
    if not still_moving:
        player_1_ladder_start = None
        player_1_ladder_end = None
```

**How it works**:

1. Check if player has a movement path to follow
2. If yes: Animate towards current target box
3. When reached (still_moving = False):
   - Advance to next box in path
   - If path empty but ladder exists: Start ladder animation
4. If animating ladder/snake: Slide smoothly to final box
5. When complete: Clear ladder state

**Flow Diagram**:

```
Has Path?
  Yes → Animate to next box
         Reached? Yes → Advance to next
                        More boxes? Yes → Animate
                                   No → Check for ladder
         Reached? No → Keep animating
  No → Has Ladder?
       Yes → Animate ladder slide
             Reached? Yes → Clear ladder
             Reached? No → Keep sliding
       No → Idle (wait for next move)
```

---

### Event Handling Phase (When Player Presses SPACE)

```python
if events.key == pygame.K_SPACE and not is_animating:
    player *= -1  # Switch to other player
    data_sd = random.randint(0, random.randint(0, 5))  # Roll dice

    # ===== PLAYER 1 TURN =====
    if player == 1:
        if 100 - player_1_pos > 6:  # Can roll full value
            dice_move = data_sd + 1  # Convert 0-5 to 1-6
            landing_pos = player_1_pos + dice_move
            final_pos = go_ladder(landing_pos)  # Apply snake/ladder

            path = build_movement_path(player_1_pos, landing_pos)

            if final_pos != landing_pos:  # Ladder/snake exists
                player_1_ladder_start = landing_pos
                player_1_ladder_end = list(pos_data[final_pos - 1])

            player_1_pos = final_pos
            update_pos(player_1_pos, player_2_pos, path_a=path)

        elif (100 - player_1_pos) <= 6 and (data_sd + 1) <= (100 - player_1_pos):
            # Special rule: Can only move if won't overshoot 100
            # Same logic as above...
```

**Key Points**:

- **Can't move during animation**: `not is_animating` condition
- **Player alternation**: `player *= -1` switches from 1 to -1 or vice versa
- **Dice value**: 0-5 range converted to 1-6 with `data_sd + 1`
- **Two movement rules**:
  1. Normal: Move full dice value if landing pos < 100
  2. Near finish: Only move if exactly hitting or just before 100

---

## Game Flow

```
┌─────────────────────────────┐
│   START GAME                │
│   Both players at Box 1     │
└──────────────┬──────────────┘
               │
               ▼
┌─────────────────────────────┐
│  WAIT FOR PLAYER INPUT      │
│  (Press SPACE)              │
│  Can't move if animating    │
└──────────────┬──────────────┘
               │
               ▼
┌─────────────────────────────┐
│  ROLL DICE (1-6)            │
│  Display dice image         │
└──────────────┬──────────────┘
               │
               ▼
┌─────────────────────────────┐
│  CALCULATE LANDING BOX      │
│  current_pos + dice_value   │
└──────────────┬──────────────┘
               │
               ▼
┌─────────────────────────────┐
│  CHECK FOR LADDER/SNAKE     │
│  Apply if at landing box    │
└──────────────┬──────────────┘
               │
               ▼
┌─────────────────────────────┐
│  BUILD MOVEMENT PATH        │
│  All boxes to traverse      │
└──────────────┬──────────────┘
               │
               ▼
┌─────────────────────────────┐
│  ANIMATE BOX-BY-BOX         │
│  Hop through each box       │
│  (60 FPS, smooth motion)    │
└──────────────┬──────────────┘
               │
               ▼
┌─────────────────────────────┐
│  LADDER/SNAKE SLIDE?        │
│  If yes, smoothly slide     │
│  to final destination       │
└──────────────┬──────────────┘
               │
               ▼
┌─────────────────────────────┐
│  CHECK WIN CONDITION        │
│  Position >= 100?           │
└──────────────┬──────────────┘
               │
        ┌──────┴──────┐
        │             │
       Yes           No
        │             │
        ▼             ▼
   WINNER!     SWITCH PLAYER
   (Display)   & REPEAT
```

---

## Key Mechanics

### 1. Box-by-Box Movement

**Without animation**:

- Press SPACE → Player jumps from box 5 directly to box 10
- Instant, no visual feedback

**With animation** (current):

- Press SPACE → Player hops: 5→6→7→8→9→10
- ~8-10 frames for entire sequence at 60 FPS
- Creates satisfying visual progression

**Implementation**:

```python
# Build path of all intermediate boxes
path = build_movement_path(5, 10)  # Returns [[x6,y6], [x7,y7], ..., [x10,y10]]

# Each frame, animate to next box
player_1_target_pos = path[player_1_path_index]
animate_move(player_1_anim_pos, player_1_target_pos, 0.12)
```

---

### 2. Ladder/Snake Sliding

**Landing sequence**:

1. Player hops through boxes normally to landing position
2. If ladder/snake exists at landing position:
   - Animation pauses briefly at landing box
   - Smooth slide animation begins to final destination
   - No hopping during slide (direct path)
3. If no ladder/snake: Animation complete

**Why two animations?**

- Hopping: Shows deliberate progression through board
- Sliding: Visually distinct, shows fast movement along ladder/snake

---

### 3. Player Offset on Overlap

**Scenario**: Both players land on box 25

**Rendering logic**:

```python
if play_a_pos == play_b_pos:  # Same box
    player_1.y += 10  # Blue: Shift down
    player_2.y -= 10  # Green: Shift up
else:  # Different boxes
    # No offset, render at exact positions
```

**Visual effect**: Creates slight separation so both players visible

---

### 4. Dice Value Distribution

```python
data_sd = random.randint(0, random.randint(0, 5))
```

**This is weighted randomness**:

- Inner `random.randint(0, 5)` generates 0-5 (six outcomes)
- Outer uses that as upper limit: `random.randint(0, X)`
- Results: More 0s, fewer 5s (not uniform distribution)

**Better for fair dice** (uniformly distributed):

```python
data_sd = random.randint(0, 5)  # Pure uniform 0-5
```

---

## Controls

| Input     | Action                                     |
| --------- | ------------------------------------------ |
| **SPACE** | Roll dice and move (if animation complete) |
| **ESC**   | Exit game                                  |

**Important**: Can only move when `is_animating == False` (prevents overlapping inputs)

---

## File Structure

```
pygame_snake_ladder-main/
├── main.py                      # Main game (play this)
├── test_main.py                 # Test version (customizable dice)
├── requirements.txt             # Dependencies (pygame-ce)
├── DOCUMENTATION.md             # This file
├── assests/                     # Game assets
│   ├── board.png               # 600×600 board image
│   ├── dice_1.jpeg to dice_6.jpeg
│   └── fonts/
│       └── Game_Of_Squids.ttf   # Title font
└── images/                      # Sample screenshots
    ├── game.jpg
    └── win.jpg
```

---

## Installation & Running

### Requirements

- Python 3.12+ (tested on 3.14.3)
- pygame-ce 2.5.7

### Setup

```bash
# Create virtual environment
python -m venv .venv
.venv\Scripts\activate

# Install dependencies
pip install pygame-ce==2.5.7
```

### Running

```bash
# Play normal game
python main.py

# Play test game (with customizable settings)
python test_main.py
```

### Test Mode Configuration

Edit top of `test_main.py`:

```python
SAME_DICE_FOR_BOTH = True  # Both players get same dice
PREDEFINED_SEQUENCE = [3, 5, 2, 6, ...]  # Exact dice sequence
ANIMATION_SPEED = 0.12  # 0.05=slow, 0.20=fast
```

---

## Known Behaviors

1. **Game doesn't auto-close on win**: Display winner screen, close manually with window close button
2. **Dice shows previous value while moving**: Updates after animation completes
3. **Players can overshoot box 100**: But game checks `>= 100`, so winning works correctly
4. **Animation speed is consistent**: All players/ladders use same speed for fairness

---

## Future Enhancement Ideas

- [ ] Add sound effects for dice roll, ladder climb, snake slide
- [ ] Add timer to auto-move after delay
- [ ] Replay/Reset button after game ends
- [ ] Difficulty levels (change ladder/snake positions)
- [ ] 4-player support
- [ ] Keyboard input for player turns (instead of just SPACE)
- [ ] Score tracking across multiple games

---

**Created**: April 2026  
**Last Updated**: April 22, 2026  
**Language**: Python 3.14  
**Game Framework**: Pygame CE 2.5.7
