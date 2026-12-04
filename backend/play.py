import uuid
from langgraph.checkpoint.memory import InMemorySaver
from app.game import rules
from app.game.graph import build_graph

def main():
    graph = build_graph(InMemorySaver())
    print("\nTHE LAST SPELL — Practice Mode")
    print("Type a question, 'guess <answer>', or 'hint' when unlocked. Type 'quit' to exit.\n")
    while True:
        secret_id = rules.pick_secret()
        thread_id = uuid.uuid4().hex
        state = {"secret_id": secret_id, "history": [], "used": 0, "hinted": False, "status": "playing", "curse_distance": 0}
        print(f"A secret has been chosen. Category: {rules.BY_ID[secret_id]['category']}.")
        while state["status"] == "playing":
            try: raw = input(f"[{state['used']}/20] Your move> ").strip()
            except (EOFError, KeyboardInterrupt): print("\nLeaving the game. Goodbye!"); return
            if raw.lower() in {"quit", "exit"}: print("Game abandoned."); return
            if raw.lower() == "hint": turn = {"action": "hint"}
            elif raw.lower().startswith("guess "): turn = {"action": "guess", "text": raw[6:].strip()}
            else: turn = {"action": "ask", "text": raw}
            try:
                if turn["action"] in {"ask", "guess"}: turn["text"] = rules.clean_line(turn["text"])
                if turn["action"] == "hint":
                    if state["hinted"]: raise rules.BadMove("You have already used your hint.")
                    if state["used"] < rules.HINT_AFTER: raise rules.BadMove("Hint unlocks after 10 moves.")
                move_thread = f"{thread_id}:{state['used']}"
                result = graph.invoke({"secret_id": secret_id, "turn": turn, "history": [], "used": state["used"], "hinted": state["hinted"], "status": state["status"], "curse_distance": state["curse_distance"]}, {"configurable": {"thread_id": move_thread}})
                state = result
                for item in state.get("history", [])[-2:]:
                    if item.get("who") == "you": print(f"You: {item['text']}")
                    else: print(f"Host: {item['text']}")
                if turn["action"] == "guess" and state.get("curse_distance", 0): print(f"Voldemort distance: {state['curse_distance']} m")
            except rules.BadMove as exc: print(f"Move refused: {exc}")
        if state["status"] == "won": print("\n✨ Harry has won. The curse is broken!")
        else: print(f"\n☠ Harry has been defeated. The answer was {rules.BY_ID[secret_id]['name']}.")
        try: again = input("Play again? [y/N] ").strip().lower()
        except (EOFError, KeyboardInterrupt): return
        if again not in {"y", "yes"}: return

if __name__ == "__main__": main()
