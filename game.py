"""Burger Snake presentation. Rules live in engine.py; this file paints and listens."""

from browser import document, window
from engine import MIN_STEP, START_STEP, SnakeGame

Math = window.Math
PI = Math.PI
PI2 = PI * 2

SIZE = 640
MARGIN = 22
CELL = (SIZE - MARGIN * 2) / SnakeGame().cols
ANGLES = {"right": 0, "down": PI / 2, "left": PI, "up": -PI / 2}
PLANKS = ["#c48955", "#b57848", "#a56b3e", "#bc804c", "#9a6238", "#c48955", "#a56b3e", "#b57848"]
CRUMBS = ["#f0c48a", "#7dce6a", "#e24b4b", "#f2c14e", "#8a4b32", "#f6efe4"]

canvas = document["board"]
ctx = None
dpr = 1
board_sprite = None
burger_sprite = None
game = SnakeGame()
best = 0
new_record = False
state = "menu"
acc = 0
clock = 0
death_t = 0
frozen_p = 0
chomp = 0
flash = 0
food_age = 1
shown_food = None
particles = []
floaters = []
audio = None
reduce_motion = False
looping = False
last_ts = None


def rand():
    return Math.random()


def clamp(value, lo, hi):
    if value < lo:
        return lo
    if value > hi:
        return hi
    return value


def fail(message):
    document["boot"].hidden = False
    document["boot-status"].textContent = message


def prepare_canvas():
    global ctx, dpr
    dpr = float(window.devicePixelRatio or 1)
    if dpr < 1:
        dpr = 1
    canvas.width = int(SIZE * dpr)
    canvas.height = int(SIZE * dpr)
    canvas.style.width = "100%"
    canvas.style.height = "100%"
    ctx = canvas.getContext("2d")
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
    ctx.imageSmoothingEnabled = True
    try:
        ctx.imageSmoothingQuality = "high"
    except Exception:
        pass


def make_sprite(width, height, painter):
    node = document.createElement("canvas")
    node.width = int(width * dpr)
    node.height = int(height * dpr)
    g = node.getContext("2d")
    g.setTransform(dpr, 0, 0, dpr, 0, 0)
    painter(g, width, height)
    return node


def round_fill(g, x, y, w, h, r, fill):
    g.fillStyle = fill
    g.beginPath()
    g.moveTo(x + r, y)
    g.arcTo(x + w, y, x + w, y + h, r)
    g.arcTo(x + w, y + h, x, y + h, r)
    g.arcTo(x, y + h, x, y, r)
    g.arcTo(x, y, x + w, y, r)
    g.closePath()
    g.fill()


def paint_board(g, w, h):
    g.fillStyle = "#2c1a12"
    g.fillRect(0, 0, w, h)
    cols = int(SnakeGame().cols)
    for y in range(cols):
        for x in range(cols):
            px = MARGIN + x * CELL
            py = MARGIN + y * CELL
            light = (x + y) % 2 == 0
            tile = g.createLinearGradient(px, py, px, py + CELL)
            tile.addColorStop(0, "#efc69a" if light else "#e0b184")
            tile.addColorStop(1, "#c48955" if light else "#b57c4b")
            round_fill(g, px + 3, py + 3, CELL - 6, CELL - 6, 14, tile)
            g.fillStyle = "rgba(255, 248, 236, 0.55)"
            g.fillRect(px + 14, py + 9, CELL * 0.38, 3)
    vig = g.createRadialGradient(w / 2, h * 0.42, w * 0.12, w / 2, h / 2, w * 0.72)
    vig.addColorStop(0, "rgba(255, 226, 186, 0.08)")
    vig.addColorStop(1, "rgba(28, 14, 8, 0.38)")
    g.fillStyle = vig
    g.fillRect(0, 0, w, h)


def paint_burger(g, w, h):
    cx = w / 2
    cy = h / 2 + 2
    s = w / 80

    grd = g.createLinearGradient(cx, cy + 4 * s, cx, cy + 22 * s)
    grd.addColorStop(0, "#f6d7ae")
    grd.addColorStop(1, "#c4844a")
    g.fillStyle = grd
    g.beginPath()
    g.ellipse(cx, cy + 14 * s, 22 * s, 9 * s, 0, 0, PI2)
    g.fill()

    grd = g.createLinearGradient(cx, cy + 2 * s, cx, cy + 14 * s)
    grd.addColorStop(0, "#a86444")
    grd.addColorStop(1, "#5c301c")
    g.fillStyle = grd
    g.beginPath()
    g.ellipse(cx, cy + 8 * s, 20 * s, 7 * s, 0, 0, PI2)
    g.fill()
    g.strokeStyle = "rgba(40, 16, 8, 0.4)"
    g.lineWidth = 1.5 * s
    g.lineCap = "round"
    g.beginPath()
    g.moveTo(cx - 10 * s, cy + 6 * s)
    g.lineTo(cx - 4 * s, cy + 10 * s)
    g.moveTo(cx + 2 * s, cy + 6 * s)
    g.lineTo(cx + 9 * s, cy + 10 * s)
    g.stroke()

    g.fillStyle = "#f2c14e"
    g.fillRect(cx - 18 * s, cy + 2 * s, 36 * s, 5.5 * s)
    g.beginPath()
    g.moveTo(cx + 10 * s, cy + 7 * s)
    g.lineTo(cx + 16 * s, cy + 13 * s)
    g.lineTo(cx + 6 * s, cy + 7.5 * s)
    g.fill()

    g.fillStyle = "#7dce6a"
    g.beginPath()
    g.moveTo(cx - 26 * s, cy + 2 * s)
    g.quadraticCurveTo(cx - 18 * s, cy - 6 * s, cx - 10 * s, cy + 1 * s)
    g.quadraticCurveTo(cx - 2 * s, cy + 7 * s, cx + 6 * s, cy)
    g.quadraticCurveTo(cx + 14 * s, cy - 6 * s, cx + 26 * s, cy + 2 * s)
    g.quadraticCurveTo(cx + 8 * s, cy + 6 * s, cx, cy + 4 * s)
    g.quadraticCurveTo(cx - 12 * s, cy + 8 * s, cx - 26 * s, cy + 2 * s)
    g.fill()

    g.fillStyle = "#e24b4b"
    g.beginPath()
    g.ellipse(cx, cy - 1 * s, 16 * s, 3.6 * s, 0, 0, PI2)
    g.fill()

    grd = g.createLinearGradient(cx, cy - 22 * s, cx, cy + 2 * s)
    grd.addColorStop(0, "#f8e0c0")
    grd.addColorStop(0.55, "#e0a15a")
    grd.addColorStop(1, "#c4844a")
    g.fillStyle = grd
    g.beginPath()
    g.arc(cx, cy - 1 * s, 18 * s, PI, 0)
    g.lineTo(cx + 18 * s, cy + 1 * s)
    g.quadraticCurveTo(cx, cy + 5 * s, cx - 18 * s, cy + 1 * s)
    g.closePath()
    g.fill()

    g.fillStyle = "rgba(255,255,255,0.4)"
    g.beginPath()
    g.ellipse(cx - 6 * s, cy - 12 * s, 6 * s, 3 * s, -0.5, 0, PI2)
    g.fill()

    g.fillStyle = "#f8efd8"
    for sx, sy, rot in ((-7, -11, 0.4), (1, -13, -0.2), (8, -10, 0.6), (-1, -8, 0.2)):
        g.beginPath()
        g.ellipse(cx + sx * s, cy + sy * s, 2.2 * s, 1.35 * s, rot, 0, PI2)
        g.fill()


def load_best():
    try:
        raw = window.localStorage.getItem("burger-snake-record")
        if raw is None or raw == "":
            return 0
        return int(str(raw))
    except Exception:
        return 0


def save_best(value):
    try:
        window.localStorage.setItem("burger-snake-record", str(value))
    except Exception:
        pass


def sync_hud(bump=False):
    document["served"].textContent = str(game.burgers)
    document["score"].textContent = str(game.score)
    document["best"].textContent = str(best)
    span = START_STEP - MIN_STEP
    level = 0 if span <= 0 else (START_STEP - game.step_time) / span
    document["heat"].style.width = f"{clamp(level, 0, 1) * 100}%"
    if bump:
        el = document["score"]
        el.classList.remove("pop")
        el.offsetWidth
        el.classList.add("pop")


def note_score():
    global best, new_record
    new_record = game.score > best and game.score > 0
    if new_record:
        best = game.score
        save_best(best)
        sync_hud()


def open_modal(kind):
    kicker = document["modal-kicker"]
    title = document["modal-title"]
    copy = document["modal-copy"]
    play = document["play"]
    if kind == "menu":
        kicker.textContent = "Midnight service"
        title.textContent = "Ready when you are"
        copy.textContent = "Guide the coil. Burgers pay more as the grill heats up. Walls and your own tail are off the menu."
        play.textContent = "Start service"
    elif kind == "paused":
        kicker.textContent = "Ticket on hold"
        title.textContent = "Paused"
        copy.textContent = "The patties can wait."
        play.textContent = "Resume"
    elif kind == "win":
        kicker.textContent = "New record" if new_record else "Board cleared"
        title.textContent = "Every last bite"
        copy.textContent = f"You cleared the grill. {game.score} points."
        play.textContent = "Another shift"
    else:
        kicker.textContent = "New record" if new_record else "Service ended"
        title.textContent = "That's a wrap"
        copy.textContent = f"{game.burgers} burgers · {game.score} points."
        play.textContent = "Try again"
    document["modal"].classList.add("is-open")


def hide_modal():
    document["modal"].classList.remove("is-open")


def unlock_audio():
    global audio
    try:
        if audio is None:
            audio = window.eval("new (window.AudioContext || window.webkitAudioContext)()")
        if audio.state == "suspended":
            audio.resume()
    except Exception:
        audio = None


def tone(freq, dur, kind, vol, slide=0):
    if audio is None:
        return
    try:
        now = audio.currentTime
        osc = audio.createOscillator()
        gain = audio.createGain()
        osc.type = kind
        osc.frequency.setValueAtTime(freq, now)
        if slide:
            osc.frequency.exponentialRampToValueAtTime(max(48, freq + slide), now + dur)
        gain.gain.setValueAtTime(vol, now)
        gain.gain.exponentialRampToValueAtTime(0.001, now + dur)
        osc.connect(gain)
        gain.connect(audio.destination)
        osc.start(now)
        osc.stop(now + dur + 0.02)
    except Exception:
        pass


def play_start():
    tone(392, 0.09, "sine", 0.05)
    tone(523, 0.12, "sine", 0.035)


def play_eat():
    tone(168, 0.09, "triangle", 0.07)
    tone(520, 0.11, "sine", 0.04)


def play_death():
    tone(196, 0.32, "triangle", 0.06, slide=-140)


def to_px(cell):
    return (MARGIN + (cell[0] + 0.5) * CELL, MARGIN + (cell[1] + 0.5) * CELL)


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def visual_cells(p):
    previous = game.previous
    if not previous:
        return game.snake[:]
    pts = [lerp(previous[0], game.snake[0], p)]
    for i in range(1, len(previous)):
        pts.append(lerp(previous[i], previous[i - 1], p))
    if game.grew:
        pts.append(previous[-1])
    return pts


def burst(cell):
    x, y = to_px(cell)
    for _ in range(14):
        ang = rand() * PI2
        speed = 28 + rand() * 110
        particles.append({
            "x": x,
            "y": y,
            "vx": Math.cos(ang) * speed,
            "vy": Math.sin(ang) * speed - 30,
            "life": 1,
            "decay": 0.85 + rand() * 0.7,
            "size": 2.2 + rand() * 2.8,
            "color": CRUMBS[int(rand() * len(CRUMBS)) % len(CRUMBS)],
        })
    if len(particles) > 90:
        del particles[:-90]


def add_floater(cell, text):
    x, y = to_px(cell)
    floaters.append({"x": x, "y": y - 8, "life": 1, "text": text})


def trace(pts, width, color, ox=0, oy=0, shadow=False):
    if len(pts) < 2:
        return
    ctx.save()
    ctx.lineCap = "round"
    ctx.lineJoin = "round"
    ctx.lineWidth = width
    ctx.strokeStyle = color
    if shadow:
        ctx.shadowColor = "rgba(32, 14, 6, 0.38)"
        ctx.shadowBlur = 16
        ctx.shadowOffsetY = 7
    ctx.beginPath()
    ctx.moveTo(pts[0][0] + ox, pts[0][1] + oy)
    for x, y in pts[1:]:
        ctx.lineTo(x + ox, y + oy)
    ctx.stroke()
    ctx.restore()


def draw_tail(ax, ay, bx, by):
    ang = Math.atan2(by - ay, bx - ax)
    ctx.save()
    ctx.translate(bx, by)
    ctx.rotate(ang)
    grd = ctx.createLinearGradient(-CELL * 0.7, 0, 0, 0)
    grd.addColorStop(0, "#146b42")
    grd.addColorStop(1, "#2fbf78")
    ctx.fillStyle = grd
    ctx.beginPath()
    ctx.moveTo(0, 0)
    ctx.quadraticCurveTo(-CELL * 0.34, -CELL * 0.22, -CELL * 0.78, -CELL * 0.16)
    ctx.quadraticCurveTo(-CELL * 0.28, 0, -CELL * 0.78, CELL * 0.16)
    ctx.closePath()
    ctx.fill()
    ctx.restore()


def draw_head(x, y, angle, blink, tongue, chew):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(angle)
    ctx.scale(1 + chew * 0.14, 1 - chew * 0.08)
    r = CELL * 0.4
    grd = ctx.createRadialGradient(-r * 0.35, -r * 0.4, r * 0.15, 0, 0, r * 1.15)
    grd.addColorStop(0, "#e7ffef")
    grd.addColorStop(0.42, "#3dce8c")
    grd.addColorStop(1, "#146b42")
    ctx.fillStyle = grd
    ctx.beginPath()
    ctx.arc(0, 0, r, 0, PI2)
    ctx.fill()
    ctx.fillStyle = "#2fbf78"
    ctx.beginPath()
    ctx.ellipse(r * 0.78, 0, r * 0.36, r * 0.3, 0, 0, PI2)
    ctx.fill()
    ctx.fillStyle = "rgba(255, 118, 108, 0.32)"
    for side in (-1, 1):
        ctx.beginPath()
        ctx.ellipse(r * 0.02, side * r * 0.58, r * 0.16, r * 0.09, 0, 0, PI2)
        ctx.fill()
    for side in (-1, 1):
        ex = r * 0.16
        ey = side * r * 0.32
        er = r * 0.26
        ctx.fillStyle = "#f7fff9"
        ctx.beginPath()
        if blink:
            ctx.ellipse(ex, ey, er, er * 0.12, 0, 0, PI2)
            ctx.fill()
        else:
            ctx.arc(ex, ey, er, 0, PI2)
            ctx.fill()
            ctx.fillStyle = "#1b2a22"
            ctx.beginPath()
            ctx.arc(ex + r * 0.07, ey, er * 0.48, 0, PI2)
            ctx.fill()
            ctx.fillStyle = "#ffffff"
            ctx.beginPath()
            ctx.arc(ex + r * 0.12, ey - er * 0.28, er * 0.2, 0, PI2)
            ctx.fill()
    ctx.strokeStyle = "rgba(12, 58, 34, 0.55)"
    ctx.lineWidth = 1.5
    ctx.lineCap = "round"
    ctx.beginPath()
    ctx.arc(r * 0.62, 0, r * 0.16, 0.25, PI - 0.25)
    ctx.stroke()
    if tongue:
        ctx.strokeStyle = "#e85d6a"
        ctx.lineWidth = 1.7
        ctx.beginPath()
        ctx.moveTo(r * 1.05, 0)
        ctx.lineTo(r * 1.42, 0)
        ctx.lineTo(r * 1.58, -r * 0.12)
        ctx.moveTo(r * 1.42, 0)
        ctx.lineTo(r * 1.58, r * 0.12)
        ctx.stroke()
    ctx.restore()


def draw_steam(x, y):
    if reduce_motion:
        return
    for i in range(3):
        phase = clock * 0.65 + i * 0.85
        rise = (phase % 1.7) / 1.7
        alpha = (1 - rise) * 0.32
        sx = x + Math.sin(phase * 2.4) * 5
        sy = y - CELL * 0.55 - rise * 26
        ctx.fillStyle = f"rgba(255, 246, 236, {alpha})"
        ctx.beginPath()
        ctx.ellipse(sx, sy, 3.4 - rise * 1.4, 2.4, 0, 0, PI2)
        ctx.fill()


def draw_burger_at(x, y, scale, bob, rot):
    ctx.save()
    ctx.translate(x, y + bob)
    ctx.rotate(rot)
    ctx.scale(scale, scale)
    s = CELL / 26
    grd = ctx.createLinearGradient(0, 4 * s, 0, 20 * s)
    grd.addColorStop(0, "#f8e0c0")
    grd.addColorStop(1, "#c4844a")
    ctx.fillStyle = grd
    ctx.beginPath()
    ctx.ellipse(0, 12 * s, 18 * s, 7 * s, 0, 0, PI2)
    ctx.fill()
    ctx.fillStyle = "#6b3a24"
    ctx.beginPath()
    ctx.ellipse(0, 6 * s, 16 * s, 5.2 * s, 0, 0, PI2)
    ctx.fill()
    ctx.fillStyle = "#f2c14e"
    ctx.fillRect(-15 * s, 2 * s, 30 * s, 4.5 * s)
    ctx.beginPath()
    ctx.moveTo(8 * s, 6 * s)
    ctx.lineTo(13 * s, 11 * s)
    ctx.lineTo(5 * s, 6.4 * s)
    ctx.fill()
    ctx.fillStyle = "#6fce62"
    ctx.beginPath()
    ctx.ellipse(0, 1.5 * s, 21 * s, 4.4 * s, 0, 0, PI2)
    ctx.fill()
    ctx.fillStyle = "#e24b4b"
    ctx.beginPath()
    ctx.ellipse(0, -1 * s, 13 * s, 2.8 * s, 0, 0, PI2)
    ctx.fill()
    grd = ctx.createLinearGradient(0, -18 * s, 0, 2 * s)
    grd.addColorStop(0, "#f8e0c0")
    grd.addColorStop(1, "#d4924a")
    ctx.fillStyle = grd
    ctx.beginPath()
    ctx.arc(0, -1 * s, 15 * s, PI, 0)
    ctx.closePath()
    ctx.fill()
    ctx.fillStyle = "rgba(255,255,255,0.45)"
    ctx.beginPath()
    ctx.ellipse(-4 * s, -9 * s, 4 * s, 2 * s, -0.4, 0, PI2)
    ctx.fill()
    ctx.fillStyle = "#fff6e4"
    for sx, sy in ((-6, -8), (1, -10), (7, -7)):
        ctx.beginPath()
        ctx.ellipse(sx * s, sy * s, 1.7 * s, 1.05 * s, 0.4, 0, PI2)
        ctx.fill()
    ctx.restore()


def render(p):
    ctx.clearRect(0, 0, SIZE, SIZE)
    paint_board(ctx, SIZE, SIZE)
    bob = 0 if reduce_motion else Math.sin(clock * 2.3) * 2.4
    rot = 0 if reduce_motion else Math.sin(clock * 1.2) * 0.05
    if game.food is not None:
        fx, fy = to_px(game.food)
        scale = 0.9 + 0.1 * clamp(food_age / 0.18, 0, 1)
        ctx.save()
        ctx.translate(fx, fy + CELL * 0.28)
        ctx.scale(1, 0.32)
        ctx.fillStyle = "rgba(40, 18, 8, 0.3)"
        ctx.beginPath()
        ctx.arc(0, 0, CELL * 0.32, 0, PI2)
        ctx.fill()
        ctx.restore()
        glow = ctx.createRadialGradient(fx, fy, 2, fx, fy, CELL * 0.7)
        glow.addColorStop(0, "rgba(255, 196, 96, 0.28)")
        glow.addColorStop(1, "rgba(255, 196, 96, 0)")
        ctx.fillStyle = glow
        ctx.beginPath()
        ctx.arc(fx, fy, CELL * 0.7, 0, PI2)
        ctx.fill()
        draw_burger_at(fx, fy, scale, bob, rot)
        draw_steam(fx, fy + bob)

    pts = [to_px(c) for c in visual_cells(p)]
    body = pts[:-1] if len(pts) > 1 else pts
    if len(pts) >= 2:
        draw_tail(pts[-2][0], pts[-2][1], pts[-1][0], pts[-1][1])
    trace(body, CELL * 0.8, "#0e5c3a", shadow=True)
    trace(body, CELL * 0.68, "#2fbf78")
    trace(body, CELL * 0.2, "rgba(255,255,255,0.38)", ox=-1.8, oy=-2.8)
    if pts:
        blink = (not reduce_motion) and (clock % 4.2) > 3.95
        tongue = (not reduce_motion) and (clock % 2.7) < 0.12
        draw_head(pts[0][0], pts[0][1], ANGLES[game.direction], blink, tongue, max(0, chomp) / 0.16)

    for bit in particles:
        ctx.globalAlpha = max(0, bit["life"])
        ctx.fillStyle = bit["color"]
        ctx.beginPath()
        ctx.arc(bit["x"], bit["y"], bit["size"] * max(0.2, bit["life"]), 0, PI2)
        ctx.fill()
    ctx.globalAlpha = 1

    ctx.textAlign = "center"
    ctx.font = "700 18px Outfit, sans-serif"
    for floater in floaters:
        ctx.globalAlpha = max(0, floater["life"])
        ctx.fillStyle = "#fff8ee"
        ctx.fillText(floater["text"], floater["x"], floater["y"])
    ctx.globalAlpha = 1

    if flash > 0:
        ctx.fillStyle = f"rgba(255, 228, 190, {flash * 0.28})"
        ctx.fillRect(0, 0, SIZE, SIZE)
    if state == "dying" and not reduce_motion:
        ctx.fillStyle = f"rgba(120, 24, 12, {(1 - death_t / 0.42) * 0.18})"
        ctx.fillRect(0, 0, SIZE, SIZE)


def update_fx(dt):
    global chomp, flash, food_age, shown_food
    chomp = max(0, chomp - dt)
    flash = max(0, flash - dt * 2.4)
    food = game.food
    food_key = None if food is None else (int(food[0]), int(food[1]))
    if food_key != shown_food:
        shown_food = food_key
        food_age = 0
    food_age += dt
    alive_bits = []
    for bit in particles:
        bit["x"] += bit["vx"] * dt
        bit["y"] += bit["vy"] * dt
        bit["vy"] += 220 * dt
        bit["life"] -= bit["decay"] * dt
        if bit["life"] > 0:
            alive_bits.append(bit)
    particles[:] = alive_bits
    alive_text = []
    for floater in floaters:
        floater["y"] -= 28 * dt
        floater["life"] -= dt * 0.85
        if floater["life"] > 0:
            alive_text.append(floater)
    floaters[:] = alive_text


def shake():
    if reduce_motion or state != "dying":
        canvas.style.transform = "none"
        return
    mag = (1 - death_t / 0.42) * 6
    canvas.style.transform = f"translate({(rand() - 0.5) * 2 * mag}px, {(rand() - 0.5) * 2 * mag}px)"


def finish_death():
    global state
    state = "over"
    canvas.style.transform = "none"
    note_score()
    open_modal("over")


def update(dt):
    global acc, clock, death_t, frozen_p, state, chomp, flash
    clock += dt
    update_fx(dt)
    if state == "dying":
        death_t += dt
        if death_t >= 0.42:
            finish_death()
        return
    if state != "playing":
        return
    acc += dt
    while acc >= game.step_time and state == "playing":
        acc -= game.step_time
        result = game.step(rand)
        if result == "ate":
            chomp = 0.16
            flash = 0.35
            burst(game.snake[0])
            add_floater(game.snake[0], f"+{game.last_gain}")
            sync_hud(bump=True)
            play_eat()
        elif result == "dead":
            frozen_p = 0
            death_t = 0
            state = "dying"
            acc = 0
            play_death()
            break
        elif result == "win":
            sync_hud(bump=True)
            note_score()
            state = "win"
            acc = 0
            open_modal("win")
            play_start()
            break


def progress():
    if state == "dying":
        return frozen_p
    if state != "playing" or game.step_time <= 0:
        return 0
    return clamp(acc / game.step_time, 0, 1)


def start_game():
    global state, acc, shown_food, food_age
    game.reset(rand)
    acc = 0
    shown_food = None
    food_age = 0
    particles.clear()
    floaters.clear()
    state = "playing"
    canvas.style.transform = "none"
    hide_modal()
    sync_hud()
    unlock_audio()
    play_start()


def pause():
    global state
    if state != "playing":
        return
    state = "paused"
    open_modal("paused")
    tone(330, 0.05, "sine", 0.03)


def resume():
    global state
    if state != "paused":
        return
    state = "playing"
    hide_modal()
    unlock_audio()


def from_js(command):
    command = str(command)
    if command in ("up", "down", "left", "right"):
        on_direction(command)
    elif command == "pause":
        if state == "playing":
            pause()
        elif state == "paused":
            resume()
        elif state in ("menu", "over", "win"):
            start_game()
    elif command == "restart" and state != "dying":
        start_game()


def on_direction(direction):
    if state in ("menu", "over", "win"):
        start_game()
    if state == "playing":
        game.queue_dir(direction)


def on_play(ev):
    ev.preventDefault()
    if state == "paused":
        resume()
    elif state in ("menu", "over", "win"):
        start_game()


def on_key(ev):
    if ev.repeat:
        ev.preventDefault()
        return
    key = ev.key
    arrows = {
        "ArrowUp": "up", "w": "up", "W": "up",
        "ArrowDown": "down", "s": "down", "S": "down",
        "ArrowLeft": "left", "a": "left", "A": "left",
        "ArrowRight": "right", "d": "right", "D": "right",
    }
    if key in arrows:
        ev.preventDefault()
        on_direction(arrows[key])
    elif key == " " or key == "Spacebar":
        ev.preventDefault()
        if state == "playing":
            pause()
        elif state == "paused":
            resume()
        elif state in ("menu", "over", "win"):
            start_game()
    elif key == "r" or key == "R":
        ev.preventDefault()
        if state != "dying":
            start_game()
    elif key == "Escape" and state == "playing":
        pause()


def on_pad(ev):
    ev.preventDefault()
    on_direction(ev.currentTarget.getAttribute("data-dir"))


def first_touch(ev):
    touches = ev.changedTouches
    try:
        return touches[0]
    except Exception:
        return touches.item(0)


touch_origin = {"x": None, "y": None}


def on_touch_start(ev):
    t = first_touch(ev)
    touch_origin["x"] = t.clientX
    touch_origin["y"] = t.clientY


def on_touch_end(ev):
    if touch_origin["x"] is None:
        return
    t = first_touch(ev)
    dx = t.clientX - touch_origin["x"]
    dy = t.clientY - touch_origin["y"]
    touch_origin["x"] = None
    if max(abs(dx), abs(dy)) < 24:
        return
    if abs(dx) > abs(dy):
        on_direction("right" if dx > 0 else "left")
    else:
        on_direction("down" if dy > 0 else "up")


def on_hide(ev):
    if document.hidden and state == "playing":
        pause()


def frame(ts):
    global last_ts
    ts = float(ts)
    if last_ts is None:
        last_ts = ts
    dt = clamp((ts - last_ts) / 1000, 0, 0.05)
    last_ts = ts
    update(dt)
    render(progress())
    shake()
    window.requestAnimationFrame(frame)


def begin_loop(*_args):
    global looping
    if looping:
        return
    looping = True
    render(0)
    document["boot"].hidden = True
    window.requestAnimationFrame(frame)


def main():
    global best, reduce_motion, board_sprite, burger_sprite
    try:
        reduce_motion = bool(window.matchMedia("(prefers-reduced-motion: reduce)").matches)
    except Exception:
        reduce_motion = False
    prepare_canvas()
    board_sprite = make_sprite(SIZE, SIZE, paint_board)
    burger_sprite = make_sprite(160, 160, paint_burger)
    best = load_best()
    game.reset(rand)
    sync_hud()
    open_modal("menu")
    document.bind("visibilitychange", on_hide)
    window.burgerInput = from_js

    def debug_state():
        food = game.food
        food_text = "null" if food is None else str(int(food[0])) + "," + str(int(food[1]))
        return (
            state + "|" + game.direction + "|" + ",".join(game.queue)
            + "|" + str(game.snake[0][0]) + "," + str(game.snake[0][1])
            + "|" + food_text
            + "|" + str(game.score)
            + "|" + str(game.alive)
        )

    window.burgerDebug = debug_state
    document["play"].bind("click", on_play)
    pad = document.querySelectorAll("[data-dir]")
    for i in range(pad.length):
        pad[i].bind("pointerdown", on_pad)
    canvas.bind("touchstart", on_touch_start)
    canvas.bind("touchend", on_touch_end)
    window.console.log("Burger Snake ready")
    try:
        window.document.fonts.ready.then(begin_loop)
    except Exception:
        begin_loop()
    window.setTimeout(begin_loop, 900)


def boot():
    if getattr(window, "burgerSnakeBooted", False):
        return
    window.burgerSnakeBooted = True
    try:
        main()
    except Exception as exc:
        fail("Couldn't start: " + str(exc))


boot()
