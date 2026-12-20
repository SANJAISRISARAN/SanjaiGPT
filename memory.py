class ConversationMemory:

    def __init__(self, max_history=10):
        self.history = []
        self.max_history = max_history

    def add_message(self, role, message):

        self.history.append({
            "role": role,
            "message": message
        })

        if len(self.history) > self.max_history:
            self.history.pop(0)

    def get_history(self):
        return self.history

    def clear_memory(self):
        self.history = []

    def display_history(self):

        if not self.history:
            print("No conversation history.")
            return

        for item in self.history:
            print(f"{item['role']}: {item['message']}")