"""
Rock-Paper-Scissors-Plus Game Referee
A minimal AI game referee using Google ADK architecture patterns.
"""

import random
from typing import Literal

game_state = {
    "round": 0,
    "max_rounds": 3,
    "user_score": 0,
    "bot_score": 0,
    "user_bomb_used": False,
    "bot_bomb_used": False,
    "game_over": False
}

Move = Literal["rock", "paper", "scissors", "bomb"]


def validate_move(user_input: str) -> dict:
    """Validates user input and extracts move using keyword containment."""
    normalized = user_input.lower().strip()
    
    move_keywords = {
        "rock": ["rock", "rok", "roc", "rck"],
        "paper": ["paper", "papper", "papir", "papr", "pape"],
        "scissors": ["scissors", "scissor", "scisors", "sisors", "scisor", "scizzors", "sizors"],
        "bomb": ["bomb", "bom", "bmb", "bumb"]
    }
    
    found_moves = []
    for move, keywords in move_keywords.items():
        for keyword in keywords:
            if keyword in normalized:
                if move not in found_moves:
                    found_moves.append(move)
                break
    
    if len(found_moves) == 0:
        return {
            "valid": False, 
            "reason": "no_match", 
            "move": None,
            "message": "No valid move found in your input."
        }
    
    if len(found_moves) > 1:
        return {
            "valid": False, 
            "reason": "multiple_moves", 
            "move": None,
            "message": f"Multiple moves detected: {', '.join(found_moves)}. Please choose only one."
        }
    
    move = found_moves[0]
    
    if move == "bomb" and game_state["user_bomb_used"]:
        return {
            "valid": False, 
            "reason": "bomb_already_used", 
            "move": None,
            "message": "You already used your bomb this game."
        }
    
    return {
        "valid": True, 
        "move": move, 
        "reason": None,
        "message": f"Understood: {move}"
    }


def get_bot_move() -> Move:
    """Generates bot's move with strategic bomb usage."""
    available_moves = ["rock", "paper", "scissors"]
    
    if not game_state["bot_bomb_used"] and random.random() < 0.3:
        return "bomb"
    
    return random.choice(available_moves)


def resolve_round(user_move: Move, bot_move: Move) -> dict:
    """Determines round winner based on game rules."""
    if user_move == "bomb" and bot_move == "bomb":
        return {"winner": "draw", "reason": "Both used bomb"}
    if user_move == "bomb":
        return {"winner": "user", "reason": "Bomb beats all"}
    if bot_move == "bomb":
        return {"winner": "bot", "reason": "Bomb beats all"}
    
    if user_move == bot_move:
        return {"winner": "draw", "reason": "Same move"}
    
    win_conditions = {
        "rock": "scissors",
        "paper": "rock",
        "scissors": "paper"
    }
    
    if win_conditions[user_move] == bot_move:
        return {"winner": "user", "reason": f"{user_move.capitalize()} beats {bot_move}"}
    else:
        return {"winner": "bot", "reason": f"{bot_move.capitalize()} beats {user_move}"}


def update_game_state(user_move: Move, bot_move: Move, winner: str) -> dict:
    """Updates game state after each round."""
    game_state["round"] += 1
    
    if winner == "user":
        game_state["user_score"] += 1
    elif winner == "bot":
        game_state["bot_score"] += 1
    
    if user_move == "bomb":
        game_state["user_bomb_used"] = True
    if bot_move == "bomb":
        game_state["bot_bomb_used"] = True
    
    if game_state["round"] >= game_state["max_rounds"]:
        game_state["game_over"] = True
    
    return {
        "round": game_state["round"],
        "user_score": game_state["user_score"],
        "bot_score": game_state["bot_score"],
        "game_over": game_state["game_over"]
    }


def play_game():
    """Main game loop."""
    print("=" * 60)
    print("*** ROCK-PAPER-SCISSORS-PLUS REFEREE ***")
    print("=" * 60)
    print("\n[RULES]")
    print("* Best of 3 rounds")
    print("* Moves: rock, paper, scissors, bomb")
    print("* Bomb beats all but can only be used ONCE per player")
    print("* Bomb vs bomb = draw | Invalid input wastes the round")
    print("* You can use natural language (e.g., 'I choose rock')")
    print("=" * 60)
    print()
    
    game_state["round"] = 0
    game_state["user_score"] = 0
    game_state["bot_score"] = 0
    game_state["user_bomb_used"] = False
    game_state["bot_bomb_used"] = False
    game_state["game_over"] = False
    
    while not game_state["game_over"]:
        current_round = game_state["round"] + 1
        print(f"\n>>> ROUND {current_round}/{game_state['max_rounds']}")
        print(f"Score - You: {game_state['user_score']} | Bot: {game_state['bot_score']}")
        
        if game_state["user_bomb_used"]:
            print("[!] Your bomb has been used")
        else:
            print("[*] You still have your bomb available")
        
        user_input = input("\nYour move: ").strip()
        validation = validate_move(user_input)
        
        if not validation["valid"]:
            print(f"[X] Invalid! {validation.get('message', 'Invalid input.')}")
            
            bot_move = get_bot_move()
            result = {"winner": "bot", "reason": "Invalid user input"}
            state = update_game_state("rock", bot_move, "bot")
            
            print(f"\n[BOT] Bot played: {bot_move}")
            print(f"[WIN] Bot wins this round (invalid input)")
            continue
        
        user_move = validation["move"]
        print(f"[OK] {validation.get('message', f'Move: {user_move}')}")
        
        bot_move = get_bot_move()
        result = resolve_round(user_move, bot_move)
        state = update_game_state(user_move, bot_move, result["winner"])
        
        print(f"\n[YOU] You played: {user_move}")
        print(f"[BOT] Bot played: {bot_move}")
        print(f"[INFO] {result['reason']}")
        
        if result["winner"] == "user":
            print("[WIN] You win this round!")
        elif result["winner"] == "bot":
            print("[WIN] Bot wins this round!")
        else:
            print("[DRAW] Round is a draw!")
        
        print(f"\n[SCORE] After round {state['round']}: You {state['user_score']} - {state['bot_score']} Bot")
    
    print("\n" + "=" * 60)
    print("*** GAME OVER! ***")
    print("=" * 60)
    print(f"Final Score: You {game_state['user_score']} - {game_state['bot_score']} Bot")
    
    if game_state["user_score"] > game_state["bot_score"]:
        print("*** YOU WIN! Congratulations! ***")
    elif game_state["bot_score"] > game_state["user_score"]:
        print("*** BOT WINS! Better luck next time! ***")
    else:
        print("*** IT'S A DRAW! Well played! ***")
    print("=" * 60)


if __name__ == "__main__":
    play_game()
