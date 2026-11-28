from game_state import GameState
from game_engine import GameEngine


class FakeValidator:
    def __init__(self, words):
        self.words = set(words)

    def is_valid(self, word, length):
        return len(word) == length and word in self.words


def make(secret, extra=()):
    state = GameState({"word": secret, "Length": len(secret)}, 1)
    return GameEngine(state, FakeValidator([secret, *extra]))


def test_duplicate_letters_are_consumed():
    # crane vs eerie: the final 'e' is correct, so both other e's are extra
    engine = make("crane", ["eerie"])
    result = engine.make_guess("eerie")

    assert result["wrong_positioned_letters"] == ["r"]
    assert result["not_present_letters"] == ["e", "i"]


def test_duplicate_letter_partially_misplaced():
    # apple vs allow: only one 'l' is hidden in the secret word
    engine = make("apple", ["allow"])
    result = engine.make_guess("allow")

    assert result["wrong_positioned_letters"] == ["l"]
    assert result["not_present_letters"] == ["o", "w"]


def test_eliminated_letters_accumulate_and_exclude_present_letters():
    engine = make("crane", ["eerie", "allow"])

    engine.make_guess("eerie")
    # 'e' is in the word (already revealed) so it must not be eliminated
    assert engine.state.eliminated_letters == {"i"}

    engine.make_guess("allow")
    assert engine.state.eliminated_letters == {"i", "l", "o", "w"}


def test_invalid_and_repeated_guesses_do_not_count():
    engine = make("crane", ["eerie"])

    assert engine.make_guess("zzzzz")["status"] == "invalid"
    assert engine.state.total_attempts == 0
    assert engine.state.incorrect_attempts == 0

    assert engine.make_guess("eerie")["status"] == "wrong"
    assert engine.make_guess("eerie")["status"] == "repeated"
    assert engine.state.total_attempts == 1
    assert engine.state.incorrect_attempts == 1


def test_clue_needs_five_distinct_valid_wrong_guesses():
    engine = make("crane", ["eerie", "apple", "allow", "stone", "plumb"])

    for word in ["eerie", "apple", "allow", "stone"]:
        engine.make_guess(word)
        assert not engine.clue_available()

    engine.make_guess("plumb")
    assert engine.clue_available()


def test_correct_guess_wins():
    engine = make("crane")
    result = engine.make_guess("crane")

    assert result["status"] == "won"
    assert engine.state.won
