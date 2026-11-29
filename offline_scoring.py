class OfflineScoring:
    def __init__(self, level):
        self.level = level

    def calculate_points(self, game_state):
        if game_state.won:
            return self.win_points(
                game_state.hints_used,
                game_state.total_incorrect_attempts
            )
        if game_state.forfeited:
            return self.forfeit_points()
        return 0

    def win_points(self, hints_used, incorrect_attempts=0):
        base_point = self.level * 100

        points = base_point * (100 - 15 * hints_used) // 100

        points -= self.incorrect_attempts_penalty(incorrect_attempts)

        return max(0, points)

    def incorrect_attempts_penalty(self, incorrect_attempts):

        return (incorrect_attempts // 10) * (self.level * 10)

    def forfeit_points(self):
        return int(-(self.level * 25))
