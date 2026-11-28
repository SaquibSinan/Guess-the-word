import random
from collections import Counter


class GameEngine:

    def __init__(self, game_state, validator):
        self.state = game_state
        self.validator = validator

    def make_guess(self, guess):
        guess = guess.strip().lower()
        state = self.state

        # Invalid words cost nothing (no attempt, no progress toward a clue)
        if not self.validator.is_valid(guess, state.length):
            return {
                "status": "invalid",
                "message": "Invalid word or outside of the game's word list."
            }

        # Repeating a word costs nothing either
        if guess in state.guessed_words:
            return {
                "status": "repeated",
                "message": "You already tried that word."
            }

        state.guessed_words.add(guess)
        state.total_attempts += 1

        if guess == state.word:
            state.reveal_all()
            state.won = True

            return {
                "status": "won",
                "wrong_positioned_letters": [],
                "not_present_letters": [],
                "total_attempts": state.total_attempts
            }

        # Pass 1: reveal letters that are in the correct position
        for i in range(state.length):
            if guess[i] == state.word[i]:
                state.revealed[i] = True

        # Letters of the secret word that are still hidden, with counts
        hidden = Counter(
            state.word[i]
            for i in range(state.length)
            if not state.revealed[i]
        )

        # Pass 2: each hidden letter can be matched only once
        wrong_positioned_letters = set()
        not_present_letters = set()

        for i in range(state.length):
            letter = guess[i]

            if letter == state.word[i]:
                continue

            if hidden[letter] > 0:
                hidden[letter] -= 1
                wrong_positioned_letters.add(letter)
            else:
                not_present_letters.add(letter)

        # A letter cannot be both "wrong position" and "not present"
        not_present_letters -= wrong_positioned_letters

        # Letters that are not in the secret word at all stay eliminated
        state.eliminated_letters |= {
            letter for letter in guess if letter not in state.word
        }

        state.incorrect_attempts += 1

        if all(state.revealed):
            state.won = True
            return {
                "status": "revealed",
                "wrong_positioned_letters": sorted(wrong_positioned_letters),
                "not_present_letters": sorted(not_present_letters),
                "message": "You revealed the word by wrong guesses."
            }

        return {
            "status": "wrong",
            "wrong_positioned_letters": sorted(wrong_positioned_letters),
            "not_present_letters": sorted(not_present_letters)
        }

    def clue_available(self):
        return self.state.clue_available()

    def give_clue(self):

        if not self.state.clue_available():
            return {
                "status": "unavailable",
                "message": "A clue is not available."
            }

        unrevealed_positions = [
            i
            for i in range(self.state.length)
            if not self.state.revealed[i]
        ]

        if not unrevealed_positions:
            return {
                "status": "unavailable",
                "message": "All letters have already been revealed."
            }

        position = random.choice(unrevealed_positions)

        self.state.use_hint()
        self.state.revealed[position] = True

        if all(self.state.revealed):
            self.state.won = True
            return {
                "status": "won"
            }

        return {
            "status": "hint",
        }

    def forfeit(self):
        if not self.state.can_forfeit():
            return {
                "status": "unavailable",
                "message": "Forfeit is not available yet."
            }

        self.state.reveal_all()
        self.state.forfeited = True

        return {
            "status": "forfeited",
            "word": self.state.word
        }
