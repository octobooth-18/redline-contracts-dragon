"""An ivory-and-scarlet name tag with a friendly, offline red dragon."""

import math
import os
import sys

from badgeware import State

APP_DIR = "/system/apps/neon_dragon"
os.chdir(APP_DIR)
sys.path.insert(0, APP_DIR)

DISPLAY_NAME = "Edward Li"
TAGLINE = "Ask me about my dragon or legal review of commercial contracts!"
DRAGON_NAME = "Redline Dragon"
STATE_KEY = "neon_dragon"

badge.mode(HIRES | VSYNC)
screen.antialias = image.OFF
screen.fill_rule = image.EVEN_ODD
WIDTH, HEIGHT = screen.width, screen.height
name_font = font.load("/system/assets/fonts/DynaPuff-Medium.af")
dragons = image.load("assets/dragon.png").spritesheet(4, 3)
sprites = [dragons.sprite(i % 4, i // 4) for i in range(12)]


def load_optional(path):
    try:
        return image.load(path)
    except OSError:
        return None


# Personal assets are not published; add your own PNGs to enable them.
linkedin_qr = load_optional("assets/linkedin_qr.png")
linkedin_photo = load_optional("assets/linkedin_photo.png")

BG = color.rgb(238, 236, 231)
INK = color.rgb(20, 16, 7)
MUTED = color.rgb(106, 99, 88)
RED = color.rgb(202, 28, 18)
SHADOW = color.rgb(207, 200, 188)
PAPER = color.rgb(255, 253, 248)
BUBBLE = color.rgb(252, 250, 246)
FLAMES = (
    color.rgb(255, 246, 176),
    color.rgb(255, 204, 64),
    color.rgb(250, 128, 42),
    color.rgb(222, 56, 38),
)
THEMES = (
    (RED, INK, "SCARLET"),
    (INK, RED, "INK"),
    (color.rgb(34, 30, 21), MUTED, "CHARCOAL"),
)
CONTRACTS = (("NDA", 1), ("DPA", 2), ("MSA", 3))
DEFAULTS = {"fullness": 80, "joy": 85, "theme": 0, "quiet": False}
state = dict(DEFAULTS)
State.load(STATE_KEY, state)
for key in ("fullness", "joy", "theme"):
    limit = len(THEMES) - 1 if key == "theme" else 100
    value = state.get(key)
    if type(value) not in (int, float) or not 0 <= value <= limit:
        print("neon_dragon: invalid saved " + key + "; restoring default")
        state[key] = DEFAULTS[key]
state["theme"] = int(state["theme"])
if type(state.get("quiet")) is not bool:
    print("neon_dragon: invalid saved quiet mode; restoring default")
    state["quiet"] = False

GROUND = 201
STRIP_TOP = 92
SPRITE_W, SPRITE_H = 100, 88
MIN_X, MAX_X = 14, WIDTH - 14 - SPRITE_W
WALK_SPEED = 30
STRIDE = 5.5
FEED_TIME, PLAY_TIME, FLY_TIME = 2.8, 3.0, 3.2
HOP_TIME, FIRE_START, FIRE_END, CHOMP_END = 0.6, 0.6, 2.4, 1.6
WALK, STAND, BLINK, FIRE, SIT = 0, 4, 5, 6, 7
WINGS = (8, 9, 10, 9)
SIT_BLINK = 11

elapsed = 0.0
action = "idle"
action_left = 0.0
contract_index = 0
last_fed_contract = CONTRACTS[contract_index]
qr_visible = False
notice = ""
notice_left = 0.0
dragon_x = float((WIDTH - SPRITE_W) // 2)
facing = -1
wander = "pause"
wander_left = 1.5
target_x = dragon_x
stride = 0.0
fly_from = fly_to = dragon_x
breathing_fire = False
plays_since_fire = 0
seed = 2026
frame_outer = shape.rounded_rectangle(5, 5, WIDTH - 10, HEIGHT - 10, 13).stroke(1)
frame_inner = shape.rounded_rectangle(8, 8, WIDTH - 16, HEIGHT - 16, 11).stroke(1)
stars = [(18 + (i * 67) % (WIDTH - 36), STRIP_TOP + 6 + (i * 29) % 80) for i in range(19)]


def text(message, x, y, pen=INK):
    screen.font = font.nope
    screen.pen = pen
    screen.text(message, x, y)


def centered(message, y, pen=INK):
    screen.font = font.nope
    width, _ = screen.measure_text(message)
    text(message, (WIDTH - width) // 2, y, pen)


def right_aligned(message, y, pen=INK):
    screen.font = font.nope
    width, _ = screen.measure_text(message)
    text(message, WIDTH - 10 - int(width), y, pen)


def wrap_tagline(message):
    screen.font = font.nope
    lines = []
    line = ""
    for word in message.split():
        candidate = line + " " + word if line else word
        if line and screen.measure_text(candidate)[0] > WIDTH - 38:
            lines.append(line)
            line = word
        else:
            line = candidate
    if line:
        lines.append(line)
    return lines


tagline_lines = wrap_tagline(TAGLINE)
screen.font = name_font
name_size = 32
while name_size > 12 and screen.measure_text(DISPLAY_NAME, font_size=name_size)[0] > WIDTH - 34:
    name_size -= 1
name_width, _ = screen.measure_text(DISPLAY_NAME, font_size=name_size)
name_x = (WIDTH - name_width) // 2


def save():
    State.save(STATE_KEY, state)


def cycle_contract():
    global contract_index
    contract_index = (contract_index + 1) % len(CONTRACTS)


def rand():
    global seed
    seed = (seed * 75 + 74) % 65537
    return seed / 65537


def face_open_side():
    global facing
    facing = 1 if dragon_x + SPRITE_W / 2 < WIDTH / 2 else -1


def rest():
    global wander, wander_left
    if rand() < 0.3:
        wander, wander_left = "sit", 3 + rand() * 3
    else:
        wander, wander_left = "pause", 1 + rand() * 2.5


def start_walk():
    global wander, target_x, facing
    for _ in range(4):
        target = MIN_X + rand() * (MAX_X - MIN_X)
        if abs(target - dragon_x) >= 40:
            break
    else:
        target = MIN_X if dragon_x > (MIN_X + MAX_X) / 2 else MAX_X
    target_x = target
    facing = 1 if target_x > dragon_x else -1
    wander = "walk"


def interact(kind):
    global action, action_left, notice, notice_left, last_fed_contract
    global breathing_fire, plays_since_fire, fly_from, fly_to, facing
    if kind == "feed":
        last_fed_contract = CONTRACTS[contract_index]
        state["fullness"] = min(100, state["fullness"] + 18 * last_fed_contract[1])
        face_open_side()
        action, action_left = "feed", FEED_TIME
    elif kind == "play":
        state["joy"] = min(100, state["joy"] + 20)
        breathing_fire = plays_since_fire >= 2 or rand() < 0.34
        plays_since_fire = 0 if breathing_fire else plays_since_fire + 1
        if breathing_fire:
            face_open_side()
        action, action_left = "play", PLAY_TIME
    elif kind == "fly":
        state["joy"] = min(100, state["joy"] + 8)
        fly_from = dragon_x
        if dragon_x + SPRITE_W / 2 < WIDTH / 2:
            fly_to = MAX_X - rand() * 40
        else:
            fly_to = MIN_X + rand() * 40
        facing = 1 if fly_to > fly_from else -1
        action, action_left = "fly", FLY_TIME
    elif kind == "theme":
        state["theme"] = (state["theme"] + 1) % len(THEMES)
        notice = THEMES[state["theme"]][2] + " STYLE"
        notice_left = 2.0
    elif kind == "quiet":
        state["quiet"] = not state["quiet"]
        notice = "NAME TAG MODE" if state["quiet"] else "COMPANION MODE"
        notice_left = 2.0
    else:
        raise ValueError("Unknown dragon interaction: " + kind)
    save()


def wander_step(seconds):
    global dragon_x, stride, wander_left
    if wander == "walk":
        distance = target_x - dragon_x
        step = min(abs(distance), WALK_SPEED * seconds)
        dragon_x += step if distance > 0 else -step
        stride += step
        if abs(target_x - dragon_x) < 0.5:
            dragon_x = target_x
            rest()
    else:
        wander_left -= seconds
        if wander_left <= 0:
            start_walk()


def advance(seconds):
    global elapsed, action_left, action, notice_left, dragon_x
    elapsed += seconds
    notice_left = max(0, notice_left - seconds)
    if action == "idle":
        wander_step(seconds)
    else:
        action_left = max(0, action_left - seconds)
        if action == "fly":
            progress = 1 - action_left / FLY_TIME
            eased = progress * progress * (3 - 2 * progress)
            dragon_x = fly_from + (fly_to - fly_from) * eased
        if action_left == 0:
            action = "idle"
            rest()
    if not state["quiet"]:
        state["fullness"] = max(0, state["fullness"] - seconds / 24)
        state["joy"] = max(0, state["joy"] - seconds / 36)


def action_time(total):
    return total - action_left


def hop(t):
    return abs(math.sin(t * math.pi / HOP_TIME)) * 9


def fire_active():
    t = action_time(PLAY_TIME)
    return action == "play" and breathing_fire and FIRE_START <= t < FIRE_END


def pose():
    if action == "fly":
        progress = 1 - action_left / FLY_TIME
        lift = math.sin(math.pi * progress) * 22
        return WINGS[int(elapsed * 10) % 4], lift
    if action == "play":
        if fire_active():
            return FIRE, 0
        return STAND, hop(action_time(PLAY_TIME))
    if action == "feed":
        t = action_time(FEED_TIME)
        if t < CHOMP_END:
            return (FIRE if int(t * 5) % 2 == 0 else STAND), 0
        return STAND, 0
    if wander == "walk":
        return WALK + int(stride / STRIDE) % 4, 0
    blink = elapsed % 4.6 > 4.4
    if wander == "sit":
        return (SIT_BLINK if blink else SIT), 0
    return (BLINK if blink else STAND), 0


def heart(x, y, pen):
    screen.pen = pen
    screen.rectangle(x + 1, y, 3, 2)
    screen.rectangle(x + 5, y, 3, 2)
    screen.rectangle(x, y + 2, 9, 3)
    screen.rectangle(x + 1, y + 5, 7, 1)
    screen.rectangle(x + 2, y + 6, 5, 1)
    screen.rectangle(x + 3, y + 7, 3, 1)
    screen.rectangle(x + 4, y + 8, 1, 1)


def meter(label, value, x, y, pen):
    text(label, x, y, MUTED)
    screen.pen = color.rgb(213, 208, 197)
    screen.rectangle(x, y + 12, 43, 4)
    screen.pen = pen
    screen.rectangle(x, y + 12, max(0, int(43 * value / 100)), 4)


def background(accent, secondary, ground=True):
    screen.pen = BG
    screen.rectangle(screen.clip)
    for i in range(8):
        screen.pen = color.rgb(236 - i, 232 - i, 223 - i)
        screen.rectangle(10, STRIP_TOP + i * 14, WIDTH - 20, 14)
    for i, (x, y) in enumerate(stars):
        shade = 172 + int(18 * (1 + math.sin(elapsed * 1.7 + i)))
        screen.pen = color.rgb(shade + 8, shade + 3, shade - 7)
        screen.rectangle(x, y, 1, 1)
    if ground:
        screen.pen = color.rgb(201, 196, 187)
        screen.line(14, GROUND + 1, WIDTH - 14, GROUND + 1)
        for x in range(26, WIDTH - 20, 37):
            screen.line(x, GROUND - 1, x + 2, GROUND + 1)
            screen.line(x + 5, GROUND - 2, x + 4, GROUND + 1)
    screen.pen = color.rgb(206, 201, 191)
    screen.shape(frame_inner)
    screen.pen = accent
    screen.shape(frame_outer)
    screen.pen = secondary
    screen.line(25, 5, 83, 5)
    screen.line(WIDTH - 83, HEIGHT - 6, WIDTH - 25, HEIGHT - 6)


def header(accent, secondary):
    screen.font = name_font
    screen.antialias = image.X2
    screen.pen = color.rgb(213, 208, 197)
    screen.text(DISPLAY_NAME, name_x + 2, 12, font_size=name_size)
    screen.pen = accent
    screen.text(DISPLAY_NAME, name_x, 10, font_size=name_size)
    screen.antialias = image.OFF
    for index, line in enumerate(tagline_lines):
        centered(line, 46 + index * 11)


def status_row(accent, secondary):
    contract = CONTRACTS[contract_index][0]
    if state["quiet"]:
        heart(24, 74, RED)
        text("SAY HI!", 38, 72, MUTED)
        text(contract, 38 + int(screen.measure_text("SAY HI!")[0]) + 10, 72, accent)
    else:
        meter("SNACKS", state["fullness"], 22, 68, accent)
        text(contract, 22 + int(screen.measure_text("SNACKS")[0]) + 4, 68, accent)
        meter("JOY", state["joy"], 118, 68, secondary)
    right_aligned(DRAGON_NAME.upper(), 72, accent)


def speech():
    if action == "feed":
        contract, units = last_fed_contract
        return contract + " FILED!", "+" + str(units) + " FOOD UNIT" + ("" if units == 1 else "S")
    if action == "fly":
        return "Wheee!", "So high!"
    if action == "play":
        if fire_active():
            return None
        if breathing_fire and action_time(PLAY_TIME) >= FIRE_END:
            return "Toasty!", "Hehe!"
        return "Besties!", "Forever!"
    if wander == "walk":
        return None
    if not state["quiet"]:
        if state["fullness"] < 30:
            return "Hungry?", "LEFT Feed"
        if state["joy"] < 30:
            return "Play?", "SELECT"
    return "I love", "contracts!"


def bubble(lines, x, top, accent, gap):
    screen.font = font.nope
    width = int(max(screen.measure_text(line)[0] for line in lines)) + 12
    height = 11 * len(lines) + 7
    front = x - gap - width if facing < 0 else x + SPRITE_W + gap
    back = x + SPRITE_W + 2 if facing < 0 else x - width - 2
    bx = front if 12 <= front <= WIDTH - 12 - width else back
    bx = max(12, min(WIDTH - 12 - width, bx))
    by = max(STRIP_TOP, top + 2)
    tip_x = bx + width if bx < x else bx
    side = 1 if bx < x else -1
    screen.antialias = image.X2
    screen.pen = BUBBLE
    screen.shape(shape.rounded_rectangle(bx, by, width, height, 6))
    screen.shape(shape.custom([
        vec2(tip_x - side, by + 9), vec2(tip_x + side * 6, by + 13), vec2(tip_x - side, by + 17),
    ]))
    screen.pen = accent
    screen.shape(shape.rounded_rectangle(bx, by, width, height, 6).stroke(1))
    screen.antialias = image.OFF
    screen.pen = BUBBLE
    screen.line(tip_x - side, by + 10, tip_x - side, by + 17)
    screen.pen = accent
    screen.line(tip_x, by + 9, tip_x + side * 6, by + 13)
    screen.line(tip_x + side * 6, by + 13, tip_x, by + 17)
    for index, line in enumerate(lines):
        text(line, bx + 6, by + 4 + index * 11, INK if index == 0 else MUTED)


def flames(mx, my):
    reach = min(1, (action_time(PLAY_TIME) - FIRE_START) / 0.35) * 86
    puffs = []
    for i in range(14):
        progress = (elapsed * 1.8 + i / 14) % 1
        distance = 4 + progress * 86
        if distance <= reach:
            puffs.append((progress, i, distance))
    puffs.sort(reverse=True)
    screen.antialias = image.X2
    for progress, i, distance in puffs:
        radius = 3 + progress * 10 if progress < 0.75 else (1 - progress) * 42
        cx = mx + facing * distance
        cy = my - progress * 8 + math.sin(elapsed * 14 + i * 2.1) * progress * 8
        screen.pen = FLAMES[min(3, int(progress * 4.4))]
        screen.shape(shape.circle(cx, cy, max(1, radius)))
    screen.pen = FLAMES[0]
    screen.shape(shape.circle(mx + facing * 3, my, 3))
    screen.antialias = image.OFF


def contract_snack(mx, my):
    t = action_time(FEED_TIME)
    if t >= CHOMP_END:
        return
    height = max(2, int(15 * (1 - t / CHOMP_END)))
    px = mx - 13 if facing < 0 else mx + 2
    py = my - 7 + 15 - height
    screen.pen = PAPER
    screen.rectangle(px, py, 11, height)
    screen.pen = INK
    screen.rectangle(px, py, 11, 1)
    screen.rectangle(px, py + height - 1, 11, 1)
    screen.rectangle(px, py, 1, height)
    screen.rectangle(px + 10, py, 1, height)
    screen.pen = MUTED
    for line_y in range(py + 3, py + height - 2, 3):
        screen.line(px + 2, line_y, px + 8, line_y)
    screen.pen = PAPER
    for i in range(3):
        fall = (elapsed * 30 + i * 6) % 18
        screen.rectangle(px + 3 + i * 3, my + 8 + int(fall), 2, 2)


def draw_dragon(accent, secondary):
    frame, lift = pose()
    x = int(dragon_x)
    top = GROUND - SPRITE_H + 1 - int(lift)
    shadow = max(24, 62 - int(lift * 1.4))
    screen.pen = SHADOW
    screen.shape(shape.rounded_rectangle(x + 50 - shadow // 2, GROUND - 2, shadow, 4, 2))
    if action == "fly":
        tail_x = x + SPRITE_W - 6 if facing < 0 else x + 6
        for i in range(4):
            screen.pen = secondary if i % 2 else accent
            sx = tail_x - facing * (6 + i * 7)
            sy = top + 52 + int(math.sin(elapsed * 6 + i) * 6)
            screen.line(sx - 1, sy, sx + 2, sy)
            screen.line(sx, sy - 1, sx, sy + 2)
    if facing > 0:
        screen.blit(sprites[frame], rect(x, top, -SPRITE_W, SPRITE_H))
    else:
        screen.blit(sprites[frame], rect(x, top, SPRITE_W, SPRITE_H))
    mx = x + 9 if facing < 0 else x + SPRITE_W - 9
    my = top + 26
    if fire_active():
        flames(mx, my)
    elif action == "play":
        head_x = x + 30 if facing < 0 else x + SPRITE_W - 34
        for i in range(3):
            rise = (elapsed * 24 + i * 8) % 22
            heart(head_x + i * 11 - 11, int(top + 4 - rise), RED)
    elif action == "feed":
        contract_snack(mx, my)
    lines = speech()
    if lines:
        bubble(lines, x, top, accent, 16 if action == "feed" else 2)


def draw_linkedin_qr(accent, secondary):
    background(accent, secondary, ground=False)
    centered("LINKEDIN", 12, accent)
    if linkedin_photo:
        screen.blit(linkedin_photo, rect(22, 27, 44, 44))
    screen.font = name_font
    screen.antialias = image.X2
    screen.pen = accent
    screen.text(DISPLAY_NAME, 74, 27, font_size=17)
    screen.antialias = image.OFF
    text("Leading GTM @ Crosby |", 74, 47, MUTED)
    text("Ex-Bain | UCI Alum", 74, 58, MUTED)
    if linkedin_qr:
        screen.blit(linkedin_qr, rect(WIDTH // 2 - 80, 70, 160, 160))
    else:
        centered("Add assets/linkedin_qr.png", 140, MUTED)
    right_aligned("BACK Return", 12, MUTED)


def draw_companion_screen(accent, secondary):
    background(accent, secondary)
    header(accent, secondary)
    status_row(accent, secondary)
    draw_dragon(accent, secondary)
    if notice_left > 0:
        centered(notice, HEIGHT - 34, accent)
    elif state["quiet"]:
        centered("UP LinkedIn QR", HEIGHT - 34, accent)
    else:
        centered("UP LinkedIn QR   DOWN Contract   LEFT Feed", HEIGHT - 34, INK)
    centered("SELECT Play RIGHT Fly MENU Color BACK Tag", HEIGHT - 22, MUTED)


def update():
    global qr_visible
    advance(badge.ticks_delta / 1000)
    accent, secondary, _ = THEMES[state["theme"]]
    if qr_visible:
        if badge.pressed(BUTTON_BACK):
            qr_visible = False
            draw_companion_screen(accent, secondary)
        else:
            draw_linkedin_qr(accent, secondary)
        return
    if badge.pressed(BUTTON_UP):
        qr_visible = True
        draw_linkedin_qr(accent, secondary)
        return
    if badge.pressed(BUTTON_DOWN):
        cycle_contract()
    for button, kind in (
        (BUTTON_LEFT, "feed"),
        (BUTTON_SELECT, "play"),
        (BUTTON_RIGHT, "fly"),
        (BUTTON_MENU, "theme"),
        (BUTTON_BACK, "quiet"),
    ):
        if badge.pressed(button):
            interact(kind)
    draw_companion_screen(accent, secondary)


def on_exit():
    save()


run(update)
