"""Grid rules for Burger Snake. No browser or pygame dependencies."""

DIRS = {
    "up": (0, -1),
    "down": (0, 1),
    "left": (-1, 0),
    "right": (1, 0),
}
OPPOSITE = {"up": "down", "down": "up", "left": "right", "right": "left"}

START_STEP = 0.16
MIN_STEP = 0.068
STEP_DROP = 0.008


class SnakeGame:
    def __init__(self, cols=9):
        self.cols = cols
        self.reset(lambda: 0.37)

    def reset(self, rand):
        mid = self.cols // 2
        self.snake = [(3, mid), (2, mid), (1, mid)]
        self.previous = self.snake[:]
        self.direction = "right"
        self.queue = []
        self.score = 0
        self.burgers = 0
        self.last_gain = 0
        self.step_time = START_STEP
        self.grew = False
        self.alive = True
        self.won = False
        self.food = None
        self._place(rand)

    def queue_dir(self, direction):
        if direction not in DIRS or not self.alive or self.won:
            return
        last = self.queue[-1] if self.queue else self.direction
        if direction == last or direction == OPPOSITE[last]:
            return
        if len(self.queue) >= 2:
            return
        self.queue.append(direction)

    def step(self, rand):
        if not self.alive or self.won:
            return "idle"
        if self.queue:
            self.direction = self.queue.pop(0)
        dx, dy = DIRS[self.direction]
        hx, hy = self.snake[0]
        nx, ny = hx + dx, hy + dy
        if nx < 0 or ny < 0 or nx >= self.cols or ny >= self.cols:
            self.alive = False
            return "dead"
        eating = self.food == (nx, ny)
        blocked = self.snake if eating else self.snake[:-1]
        if (nx, ny) in blocked:
            self.alive = False
            return "dead"
        self.previous = self.snake[:]
        self.grew = eating
        self.snake.insert(0, (nx, ny))
        if not eating:
            self.snake.pop()
            return "moved"
        self.burgers += 1
        self.last_gain = 10 + ((self.burgers - 1) // 3) * 2
        self.score += self.last_gain
        if self.burgers % 3 == 0:
            self.step_time = max(MIN_STEP, self.step_time - STEP_DROP)
        if not self._place(rand):
            self.won = True
            self.food = None
            return "win"
        return "ate"

    def _place(self, rand):
        occupied = set(self.snake)
        free = [
            (x, y)
            for y in range(self.cols)
            for x in range(self.cols)
            if (x, y) not in occupied
        ]
        if not free:
            self.food = None
            return False
        idx = int(rand() * len(free))
        if idx >= len(free):
            idx = len(free) - 1
        self.food = free[idx]
        return True
