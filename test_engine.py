"""Focused rules tests for Burger Snake."""

from engine import SnakeGame


def test_step_moves_without_growing():
    game = SnakeGame()
    game.food = (0, 0)
    before = game.snake[:]
    assert game.step(lambda: 0) == "moved"
    assert len(game.snake) == len(before)
    assert game.snake[0] == (before[0][0] + 1, before[0][1])
    assert game.previous == before


def test_eat_grows_and_scores():
    game = SnakeGame()
    head = game.snake[0]
    game.food = (head[0] + 1, head[1])
    length = len(game.snake)
    assert game.step(lambda: 0) == "ate"
    assert len(game.snake) == length + 1
    assert game.score == 10
    assert game.last_gain == 10
    assert game.food not in game.snake


def test_reverse_is_rejected():
    game = SnakeGame()
    game.queue_dir("left")
    assert game.queue == []
    assert game.step(lambda: 0) == "moved"
    assert game.alive


def test_turn_buffer_keeps_two_corners():
    game = SnakeGame()
    game.queue_dir("up")
    game.queue_dir("left")
    game.queue_dir("down")
    assert game.queue == ["up", "left"]
    assert game.step(lambda: 0) == "moved"
    assert game.direction == "up"
    assert game.queue == ["left"]


def test_wall_and_body_kill():
    game = SnakeGame()
    game.snake = [(0, 1), (1, 1), (1, 0)]
    game.direction = "left"
    game.previous = game.snake[:]
    assert game.step(lambda: 0) == "dead"

    game = SnakeGame()
    game.snake = [(5, 5), (5, 6), (4, 6), (4, 5), (4, 4)]
    game.direction = "left"
    game.previous = game.snake[:]
    assert game.step(lambda: 0) == "dead"


def test_moving_into_vacating_tail_lives():
    game = SnakeGame()
    game.snake = [(1, 0), (0, 0), (0, 1), (1, 1)]
    game.direction = "down"
    game.food = (4, 4)
    game.previous = game.snake[:]
    assert game.step(lambda: 0) == "moved"
    assert game.snake[0] == (1, 1)
    assert game.alive


def test_clearing_the_board_wins_and_scores():
    game = SnakeGame(cols=6)
    last = game.cols - 1
    cells = [(x, y) for y in range(game.cols) for x in range(game.cols)]
    head = (last - 1, last)
    food = (last, last)
    game.snake = [head] + [c for c in cells if c not in (head, food)]
    game.direction = "right"
    game.food = food
    game.previous = game.snake[:]
    assert game.step(lambda: 0) == "win"
    assert game.won
    assert game.food is None
    assert game.score == 10


def test_food_never_spawns_on_the_snake():
    game = SnakeGame()
    for i in range(40):
        game._place(lambda i=i: (i * 0.17) % 1)
        assert game.food not in game.snake


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
    print("ok")
