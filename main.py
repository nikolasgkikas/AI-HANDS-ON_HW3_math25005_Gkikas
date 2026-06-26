"""
Ονοματεπώνυμο: Γκίκας Νικόλαος
Αριθμός Μητρώου: math25005
Σχολή: ΣΕΜΦΕ, ΕΜΠ
Μεταπτυχιακό: Μαθηματική Προτυποποίηση σε Σύγχρονες Τεχνολογίες και στη Χρηματοοικονομική 
Μάθημα: AI Hands On
Εργασία: 3rd Assignment - Agentic AI
"""

import uuid
from dotenv import load_dotenv
from src.graph import run

load_dotenv()


def main():
    print("=" * 50)
    print("  Multi-Agent AI System - HW3")
    print("  Agents: Weather, Search, RAG, SQL, General")
    print("=" * 50)
    print()

    conv_input = input("Enter conversation_id (or press Enter for new): ").strip()
    if not conv_input:
        conversation_id = str(uuid.uuid4())
        print(f"New conversation started: {conversation_id}")
    else:
        conversation_id = conv_input
        print(f"Resuming conversation: {conversation_id}")

    print("\nType 'quit' to exit, 'new' for new conversation.\n")

    while True:
        user_input = input("You: ").strip()

        if not user_input:
            continue

        if user_input.lower() == "quit":
            print("Goodbye!")
            break

        if user_input.lower() == "new":
            conversation_id = str(uuid.uuid4())
            print(f"New conversation started: {conversation_id}\n")
            continue

        print("Thinking...")
        result = run(user_input, conversation_id)

        print(f"\n[Agent: {result['agent_used']} | Route: {result['route']}]")
        print(f"Assistant: {result['response']}\n")
        print("-" * 50)


if __name__ == "__main__":
    main()