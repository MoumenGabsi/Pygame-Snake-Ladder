# Snake & Ladder Game

A fun, interactive Snake and Ladder game built with Python and Pygame!

## Features
- Start screen menu
- Player name input
- Score system with difficulty levels
- High score saving
- Pause functionality
- OOP architecture for clean code

## Prerequisites

Before you get started, make sure you have the following installed on your system:

- **Python** (version 3.7 or higher)
  - Download from: https://www.python.org/downloads/
  - When installing, **make sure to check the box "Add Python to PATH"**

## Setup Instructions

### Step 1: Clone or Download the Project
Download the project files to your computer.

### Step 2: Open Terminal in Project Directory
Navigate to the project folder in your terminal/command prompt:
```bash
cd path/to/pygame_snake_ladder
```

### Step 3: Create a Virtual Environment (Optional but Recommended)
```bash
python -m venv .venv
```

Then activate it:
- **Windows (PowerShell):**
  ```bash
  .\.venv\Scripts\Activate.ps1
  ```
- **Windows (Command Prompt):**
  ```bash
  .venv\Scripts\activate.bat
  ```
- **Mac/Linux:**
  ```bash
  source .venv/bin/activate
  ```

### Step 4: Install Dependencies
Install the required packages listed in `requirements.txt`:
```bash
pip install -r requirements.txt
```

This will install:
- `pygame-ce==2.5.7` (Pygame Community Edition)

## How to Run

Once everything is installed, simply run the game with:
```bash
python main.py
```

The game window will open and you can start playing!

## Troubleshooting

- **"pygame module not found"**: Make sure you've run `pip install -r requirements.txt`
- **"Python is not recognized"**: Make sure Python is added to your PATH, or restart your terminal after installation
- **Virtual environment not activating**: Try running PowerShell as Administrator (on Windows)

## Project Structure
```
pygame_snake_ladder/
├── main.py              # Main game file
├── requirements.txt     # Python dependencies
├── README.md           # This file
├── assets/
│   ├── fonts/          # Game fonts
│   └── sounds/         # Game sound files
└── images/             # Game images
```

Enjoy the game! 🎮
