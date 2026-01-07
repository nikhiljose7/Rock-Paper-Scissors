# Rock-Paper-Scissors-Plus Game Referee

A conversational game referee built using Google Agent Development Kit (ADK) architecture. The referee interprets natural language input, enforces game rules, and manages a best-of-3 match with an AI opponent.

## Quick Start

```bash
python game.py
```

Enter moves using simple words or natural language:
```
Your move: rock
Your move: I want to use the bomb
Your move: let me choose scissors
```

## State Model

The game uses a structured Python dictionary to maintain deterministic state:

```python
game_state = {
    "round": 0,              # Current round number (0-3)
    "max_rounds": 3,         # Total rounds per game
    "user_score": 0,         # Player wins
    "bot_score": 0,          # Bot wins
    "user_bomb_used": False, # Has player used bomb?
    "bot_bomb_used": False,  # Has bot used bomb?
    "game_over": False       # Game completion flag
}
```

This approach was chosen over prompt-based state management because:
- **Deterministic**: State changes are predictable and testable
- **Efficient**: No LLM context window required
- **Reliable**: No risk of state corruption from prompt engineering
- **Debuggable**: Easy to inspect and validate at any point

## Agent and Tool Design

The implementation follows ADK principles with four explicit tools:

### 1. validate_move(user_input) - Intent Understanding
Interprets user input using keyword containment. Scans the input string for valid move keywords (rock, paper, scissors, bomb) including common misspellings.

**Returns:**
- Valid: `{"valid": True, "move": "rock", "message": "Understood: rock"}`
- Invalid: `{"valid": False, "reason": "multiple_moves", "message": "..."}`

**Design choice:** Keyword containment over fuzzy matching ensures deterministic behavior without external NLP libraries.

### 2. get_bot_move() - Opponent Strategy
Generates the bot's move with 30% probability of using bomb (if available), otherwise random selection from rock/paper/scissors.

**Design choice:** Simple randomness keeps the bot unpredictable but not unbeatable.

### 3. resolve_round(user_move, bot_move) - Game Logic
Applies game rules to determine round winner. Handles bomb special cases, then standard rock-paper-scissors logic.

**Design choice:** Pure function with no side effects - easy to test and reason about.

### 4. update_game_state(user_move, bot_move, winner) - State Mutation
Updates scores, bomb usage flags, and round counter. Checks for game completion.

**Design choice:** Single source of truth for state changes prevents inconsistencies.

## Architecture Separation

```
User Input → validate_move() → get_bot_move() → resolve_round() → update_game_state() → Display
     ↓              ↓                ↓                 ↓                  ↓              ↓
  Intent      Validation        Strategy          Rules            State Update    Response
```

Each layer has a single responsibility and communicates through well-defined interfaces.

## Tradeoffs Made

### 1. Keyword Containment vs. LLM-based Understanding
**Chose:** Keyword containment  
**Why:** Predictable, fast, no API costs, fully testable  
**Tradeoff:** Less flexible than true NLP (e.g., can't handle "not rock" or complex negations)

### 2. Invalid Input Wastes Round
**Chose:** Bot wins on invalid input  
**Why:** Maintains 3-round structure, encourages clear communication  
**Tradeoff:** Punishes users for typos, less forgiving than re-prompting

### 3. Simple Bot Strategy
**Chose:** Random moves with 30% bomb probability  
**Why:** Unpredictable but fair, no complex AI needed  
**Tradeoff:** Bot doesn't learn or adapt to player patterns

### 4. CLI Interface
**Chose:** Terminal-based interaction  
**Why:** Minimal dependencies, works everywhere, easy to test  
**Tradeoff:** Less engaging than GUI, no visual feedback

### 5. Spelling Variations as Hardcoded Lists
**Chose:** Predefined misspelling lists  
**Why:** Fast lookup, deterministic, no external libraries  
**Tradeoff:** Can't handle arbitrary typos, requires manual updates

## What I Would Improve With More Time

### Short-term Improvements
1. **Better error recovery**: Allow re-input instead of wasting rounds on invalid moves
2. **Move history**: Track and display previous rounds for context
3. **Difficulty levels**: Add easy/medium/hard bot strategies (random, defensive, adaptive)
4. **Undo last move**: Let players correct mistakes before bot plays

### Medium-term Enhancements
1. **Full ADK integration**: Connect to Gemini API for true natural language understanding
2. **Conversation memory**: Let the agent remember player preferences and adapt
3. **Multi-game sessions**: Track statistics across multiple games
4. **Configurable rules**: Allow best-of-5, custom moves, or rule variations

### Long-term Vision
1. **Multiplayer support**: Two human players with the agent as referee
2. **Voice interface**: Speech-to-text input for hands-free play
3. **Learning bot**: Train on player patterns to provide challenging opponents
4. **Web interface**: Browser-based UI with animations and sound effects
5. **Tournament mode**: Bracket-style competitions with multiple players

## Technical Details

- **Language:** Python 3.7+
- **Dependencies:** None (uses only standard library)
- **Lines of code:** ~230
- **Architecture:** Google ADK patterns (tools, structured state, separation of concerns)

## Game Rules

- Best of 3 rounds
- Moves: rock, paper, scissors, bomb
- Standard rules: rock beats scissors, paper beats rock, scissors beats paper
- Bomb beats all moves but can only be used once per player
- Bomb vs bomb results in a draw
- Invalid input wastes the round
