import os
import glob

from model import SanjaiGPTModel
from memory import ConversationMemory


# ==================================
# FIND DATASET AUTOMATICALLY
# ==================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

csv_files = glob.glob(
    os.path.join(BASE_DIR, "**", "*.csv"),
    recursive=True
)

if not csv_files:
    print("\nERROR: No CSV dataset found!")
    print("Place your personal CSV inside D:\\SanjaiGPT")
    input("Press Enter to exit...")
    exit()

DATASET_PATH = csv_files[0]

print("\nDataset found:", DATASET_PATH)


# ==================================
# INITIALIZE MODEL
# ==================================

print("\nInitializing SanjaiGPT V3...\n")

model = SanjaiGPTModel(DATASET_PATH)

memory = ConversationMemory()


# ==================================
# CHAT INTERFACE
# ==================================

def chat():

    print("\n" + "=" * 50)
    print("             SANJAIGPT V3")
    print("          PERSONAL AI ASSISTANT")
    print("=" * 50)

    print("\nHello! I am SanjaiGPT.")
    print("Ask me anything about Sanjai.")

    print("\nCommands: exit | clear | history")

    while True:

        user_input = input("\nYou: ").strip()

        if not user_input:
            continue

        if user_input.lower() in ["exit", "quit", "bye"]:
            print("SanjaiGPT: Goodbye!")
            break

        if user_input.lower() == "clear":
            memory.clear_memory()
            print("SanjaiGPT: Memory cleared!")
            continue

        if user_input.lower() == "history":
            memory.display_history()
            continue

        memory.add_message("User", user_input)

        result = model.get_response(user_input)

        response = result["answer"]

        memory.add_message("SanjaiGPT", response)

        print("\nSanjaiGPT:", response)

        print(
            "Confidence:",
            round(result["confidence"] * 100, 2),
            "%"
        )


if __name__ == "__main__":
    chat()