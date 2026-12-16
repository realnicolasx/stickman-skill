#!/usr/bin/env python3
"""B7 Pixel Theater · "1% melhor por dia" · native 9:16 (180x320 logical, 6x nearest -> 1080x1920).

Project-local renderer. Uses the copied B7 primitives/kit/ending helpers in this folder.
One event table (EVENTS) drives picture contacts, SFX spotting and the plan ledger.
"""
import json
import math
import os
import sys
from fractions import Fraction

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b7_pixel_primitives as P  # noqa: E402

# ---------------------------------------------------------------- glyphs
# Portuguese needs accents + %. We switch the whole bitmap map to 10 rows
# (2 accent rows above, 7-row approved body, 1 descender row) IN PLACE, so every
# helper (captions, kit labels, EndingPlan) uses the same grid. Body rows unchanged.
_base = dict(P.GLYPHS)
_base.update({
    "%": ["11001", "11010", "00010", "00100", "01000", "01011", "10011"],
    "=": ["0000", "0000", "1111", "0000", "1111", "0000", "0000"],
    "X": _base["X"],
})
ACC = {"acute": ["00010", "00100"], "circ": ["00100", "01010"], "tilde": ["01101", "10010"]}
NEW = {}
for ch, rows in _base.items():
    w = len(rows[0])
    NEW[ch] = ["0" * w, "0" * w] + rows + ["0" * w]
for ch, (base, acc) in {"Á": ("A", "acute"), "É": ("E", "acute"), "Ó": ("O", "acute"), "Ú": ("U", "acute"),
                        "Â": ("A", "circ"), "Ê": ("E", "circ"), "Ô": ("O", "circ"),
                        "Ã": ("A", "tilde"), "Õ": ("O", "tilde")}.items():
    NEW[ch] = ACC[acc] + _base[base] + ["00000"]
NEW["Í"] = ["001", "010"] + _base["I"] + ["000"]
NEW["Ç"] = ["00000", "00000"] + _base["C"] + ["00100"]
P.GLYPHS.clear()
P.GLYPHS.update(NEW)

import b7_pure_pixel_kit as K  # noqa: E402  (imports after glyph swap share the same dict)
from b7_reflective_ending import EndingPlan  # noqa: E402

INK, CREAM, TEAL, WHITE = P.INK, P.CREAM, P.TEAL, P.WHITE
W, H, SCALE, FPS = 180, 320, 6, 24
OFF = 0.25                      # voice starts 0.25 s into the film
GROUND = 236                    # world floor line (logical y) in normal shots
BAND = (257, 276)               # caption band
GREEN, RED, GOLD = "#7fd08a", "#e0675a", "#e8c66a"

ROOT = os.path.dirname(HERE)
WORDS = json.load(open(os.path.join(ROOT, "audio", "scribe.json"), encoding="utf-8"))["words"]


def n(i, edge="start"):
    """Film time of narration word i."""
    return WORDS[i][edge] + OFF


def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def ease(u):
    u = clamp(u)
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    return a + (b - a) * u


# ---------------------------------------------------------------- captions
GROUPS = [
    ("E SE VOCÊ FICASSE", 0, 3), ("SÓ 1% MELHOR", 4, 8), ("POR DIA?", 9, 10),
    ("UMA PÁGINA DE LIVRO.", 11, 14), ("UMA FLEXÃO.", 15, 16), ("DEZ MINUTOS", 17, 18), ("DE ESTUDO.", 19, 20),
    ("NO PRIMEIRO DIA,", 21, 23), ("NINGUÉM PERCEBE.", 24, 25), ("NEM VOCÊ.", 26, 27),
    ("NO TRIGÉSIMO DIA,", 28, 30), ("PARECE QUE", 31, 32), ("NADA MUDOU.", 33, 34),
    ("MAS 1% NÃO SOMA.", 35, 40), ("ELE MULTIPLICA.", 41, 42),
    ("DEPOIS DE UM ANO,", 43, 46), ("VOCÊ NÃO FICA", 47, 49), ("365% MELHOR.", 50, 57),
    ("FICA 37 VEZES", 58, 62), ("MELHOR.", 63, 63),
    ("E O CONTRÁRIO", 64, 66), ("TAMBÉM VALE.", 67, 68),
    ("1% PIOR POR DIA,", 69, 74), ("E EM UM ANO", 75, 78), ("QUASE NADA SOBRA.", 79, 81),
    ("VOCÊ NÃO PRECISA", 82, 84), ("DE UM DIA PERFEITO.", 85, 88),
    ("SÓ PRECISA", 89, 90), ("DO 1% DE HOJE.", 91, 96),
]
CAP_MAX = 116  # logical px incl. shadow (64.4% of 180)


def build_captions():
    caps = []
    for k, (text, a, b) in enumerate(GROUPS):
        start = max(0.0, n(a) - 0.04)
        caps.append({"id": "c%02d" % (k + 1), "text": text, "start": round(start, 3), "w0": a, "w1": b})
    for k, c in enumerate(caps):
        c["end"] = round(caps[k + 1]["start"], 3) if k + 1 < len(caps) else round(n(caps[-1]["w1"], "end") + 0.35, 3)
        w, h = P.text_size(c["text"])
        drawn = w + 1
        if drawn > CAP_MAX:
            raise SystemExit("Caption too wide: %r %d" % (c["text"], drawn))
        x = (W - drawn) // 2
        c["logical"] = {"x": x, "y": 262, "w": drawn, "h": h + 1}
    return caps


CAPS = build_captions()


def draw_caption_band(img, t, dark="#141a29"):
    d = ImageDraw.Draw(img)
    d.rectangle([0, BAND[0], W - 1, BAND[1]], fill=dark)
    for c in CAPS:
        if c["start"] <= t < c["end"]:
            P.draw_label(d, (c["logical"]["x"], c["logical"]["y"]), c["text"], CREAM)
            break


def hud(img, day, mult, mult_col=TEAL, blink_q=False):
    d = ImageDraw.Draw(img)
    d.rectangle([4, 4, 52, 18], fill="#10141f", outline="#2c3446")
    P.draw_label(d, (7, 5), "DIA %03d" % day, CREAM)
    txt = mult if isinstance(mult, str) else ("%.2fX" % mult)
    tw, _ = P.text_size(txt)
    d.rectangle([W - tw - 10, 4, W - 5, 18], fill="#10141f", outline="#2c3446")
    if not blink_q:
        P.draw_label(d, (W - tw - 7, 5), txt, mult_col)


# ---------------------------------------------------------------- actor
def hero(img, x, foot_y, look=1, mode="idle", expr="neutral", blink=False, hands=None, crouch=0.0,
         walk_t=None, satchel=True, band=True, lean=0.0, cap=None, phone=False):
    """White-C actor (approved geometry) + accessories: teal wristband, satchel."""
    hip_y = foot_y - 16.8 + crouch
    feet = None
    kb = None
    if walk_t is not None:
        s1, s2 = math.sin(walk_t), math.sin(walk_t + math.pi)
        hip_y = foot_y - 15.6 - abs(math.cos(walk_t)) * 0.8
        feet = {"left": (x + s1 * 4.2 * look, foot_y - max(0.0, -math.cos(walk_t)) * 2.8),
                "right": (x + s2 * 4.2 * look, foot_y - max(0.0, -math.cos(walk_t + math.pi)) * 2.8)}
    elif crouch > 0:
        feet = {"left": (x - 2 + look * 1, foot_y), "right": (x + 2 + look * 1, foot_y)}
        kb = {"left": 1 if look > 0 else -1, "right": 1 if look > 0 else -1}
    pose = P.make_pose((x, hip_y), mode=mode, look=look, lean=lean, feet=feet, hand_offsets=hands, knee_bends=kb)
    P.draw_actor(img, pose, look=look, expression=expr, blink=blink)
    d = ImageDraw.Draw(img)
    if band:
        hx, hy = round(pose["left_hand"][0]), round(pose["left_hand"][1])
        d.rectangle([hx - 1, hy - 1, hx, hy], fill=TEAL)
    if satchel:
        sx, sy = round(pose["shoulder"][0]), round(pose["shoulder"][1])
        hx, hy = round(pose["hip"][0]), round(pose["hip"][1])
        K.px_line(img, sx - look, sy + 1, hx + look * 3, hy + 2, "#8c5a2b")
        bx, by = hx + look * 2, hy + 1
        d.rectangle([bx, by, bx + 5, by + 5], fill="#d49442", outline=INK)
    if cap:
        hx, hy = round(pose["head"][0]), round(pose["head"][1])
        d.rectangle([hx - 4, hy - 6, hx + 4, hy - 4], fill=cap, outline=INK)
        d.line([(hx + 4 * look, hy - 4), (hx + 7 * look, hy - 4)], fill=cap)
    if phone:
        px, py = round(pose["right_hand"][0]), round(pose["right_hand"][1])
        d.rectangle([px - 1, py - 3, px + 1, py], fill="#9ec6e8", outline=INK)
    return pose


def brick(img, x, y, w=16, h=8, col="#b8664a", hi="#d88a66", lo="#7c3e2e"):
    d = ImageDraw.Draw(img)
    x, y = round(x), round(y)
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=col, outline=INK)
    if w > 3 and h > 3:
        d.line([(x + 1, y + 1), (x + w - 2, y + 1)], fill=hi)
        d.line([(x + 1, y + h - 2), (x + w - 2, y + h - 2)], fill=lo)


def tower(img, x, base_y, height_px, col="#b8664a"):
    """Stack of 8 px brick courses; the top course may be partial."""
    d = ImageDraw.Draw(img)
    hp = max(0, int(round(height_px)))
    if hp <= 0:
        return
    top = base_y - hp
    d.rectangle([x, top, x + 15, base_y - 1], fill=col, outline=INK)
    for cy in range(base_y - 8, top, -8):
        d.line([(x + 1, cy), (x + 14, cy)], fill="#7c3e2e")
        row = (base_y - cy) // 8
        jx = x + (8 if row % 2 else 4)
        d.line([(jx, cy - 7 if cy - 7 > top else top + 1), (jx, cy - 1)], fill="#7c3e2e")
    d.line([(x + 1, top + 1), (x + 14, top + 1)], fill="#d88a66")


def zoom2(img, cx, cy):
    """Integer 2x camera push: crop 90x128 of the stage and enlarge NEAREST (pixel size stays uniform x2)."""
    x0 = int(clamp(round(cx - 45), 0, W - 90))
    y0 = int(clamp(round(cy - 64), 0, 256 - 128))
    img.paste(img.crop((x0, y0, x0 + 90, y0 + 128)).resize((180, 256), Image.Resampling.NEAREST), (0, 0))


def room(img, wall="#343248", wl="#43405a", wd="#262538", floor=("#252338", "#37354e")):
    K.draw_speckled_wall(img, 0, 0, W, GROUND, wall, wl, wd)
    K.draw_stone_tiles(img, GROUND, H, floor[0], floor[1])
    ImageDraw.Draw(img).line([(0, GROUND), (W - 1, GROUND)], fill="#4a4762")


def window(img, x, y, w, h, top, bot, sun=None):
    d = ImageDraw.Draw(img)
    d.rectangle([x - 2, y - 2, x + w + 1, y + h + 1], fill="#6b5c6e", outline=INK)
    sub = Image.new("RGB", (w, h))
    K.bayer_gradient(sub, 0, h, K.hex_rgb(top), K.hex_rgb(bot))
    if sun is not None:
        K.px_circle(sub, sun[0], sun[1], 5, fill="#f4d58a")
    # skyline
    sd = ImageDraw.Draw(sub)
    for i, bh in enumerate((14, 22, 10, 18, 26, 12)):
        bx = i * (w // 6)
        sd.rectangle([bx, h - bh, bx + w // 6 - 2, h - 1], fill="#2a2f45")
    img.paste(sub, (x, y))
    d.line([(x + w // 2, y), (x + w // 2, y + h - 1)], fill="#6b5c6e")


# ---------------------------------------------------------------- events (single source of truth)
def build_events():
    E = {}
    E["press1"] = n(8) - 0.05           # "melhor" -> hand hits +1% button
    E["page1"] = n(12) + 0.05           # "página" -> page turn contact
    E["pushdown1"] = n(16) + 0.05       # "flexão"
    E["brick_place"] = n(22) + 0.10     # "primeiro" -> places first brick
    E["passerby_steps"] = [n(24) - 0.3 + k * 0.33 for k in range(6)]
    E["flip_days30"] = [n(28) + k * 0.27 for k in range(5)]
    E["graph_click"] = n(42) + 0.05     # "multiplica"
    E["hop_on_wall"] = n(44) + 0.05
    E["flip_days365"] = [n(43) + 0.2 + k * 0.22 for k in range(4)]
    E["ghost_outline"] = n(50)
    E["grow_start"] = n(58) + 0.05      # "Fica"
    E["stamp37"] = n(62) + 0.02         # "vezes"
    E["minus_click"] = n(67) + 0.05     # "também"
    E["crumbles"] = [n(72) + 0.05, n(78), n(80) + 0.05]  # pior / ano / nada
    E["pickup"] = n(84) + 0.1
    E["brick_today"] = n(94) + 0.05     # "cento" of "1% de hoje"
    E["speech_end"] = n(96, "end")
    return E


EV = build_events()

# Scene boundaries (film seconds)
SC = [
    ("s01-bedroom", 0.0, n(11) - 0.05),
    ("s02-book", n(11) - 0.05, n(15) - 0.05),
    ("s03-pushup", n(15) - 0.05, n(17) - 0.05),
    ("s04-desk", n(17) - 0.05, n(21) - 0.05),
    ("s05-day1", n(21) - 0.05, n(28) - 0.05),
    ("s06-day30", n(28) - 0.05, n(35) - 0.05),
    ("s07-graph", n(35) - 0.05, n(43) - 0.05),
    ("s08-tower", n(43) - 0.05, n(64) - 0.05),
    ("s09-minus", n(64) - 0.05, n(69) - 0.05),
    ("s10-erosion", n(69) - 0.05, n(82) - 0.05),
    ("s11-today", n(82) - 0.05, EV["speech_end"] + 0.55),
]
END_START = SC[-1][2]
END_LINES = ("UM TIJOLO NÃO É NADA.", "365 SÃO UMA TORRE.")
END_FPC = 2
END_PLAN = EndingPlan(END_LINES, start_frame=int(round(END_START * FPS)) + 6, fps=Fraction(FPS, 1),
                      frames_per_character=END_FPC, canvas=(360, 640), font_scale=2, line_y=(96, 126), margin=30,
                      pulse_period=1.2, minimum_opacity=0.42)
END_COMPLETE_T = END_PLAN.complete_frame / FPS
ENDING = False  # user default: video ends when the narration ends (no end screen)
DURATION = round(END_COMPLETE_T + 3.1, 3) if ENDING else round(EV["speech_end"] + 0.5, 3)
TOTAL_FRAMES = int(round(DURATION * FPS))


# ---------------------------------------------------------------- scenes
def s_bedroom(img, t):
    room(img)
    window(img, 104, 70, 50, 48, "#e9a46a", "#6a5a8a", sun=(16, 40 - int(6 * clamp(t / 3))))
    K.draw_pixel_bed(img, 4, GROUND)
    K.draw_pixel_plant(img, 166, GROUND)
    K.draw_pixel_corkboard(img, 18, 96, 56, 34)
    # +1% wall button at shoulder height, within fixed-length reach
    pressed = EV["press1"] <= t < EV["press1"] + 0.25
    K.draw_bevel_button(img, 120, 189, 146, 207, mode="teal", pressed=pressed, label="+1%")
    # actor: stretch (0.25-1.1), walk to button (1.1-1.95), press (press1), happy
    tp = EV["press1"]
    if t < 1.15:
        u = ease((t - 0.2) / 0.5) - ease((t - 0.8) / 0.35)
        hero(img, 98, GROUND, look=1, hands={"left": (-4 * u - 2, 14.4 - 26 * u), "right": (4 * u + 2, 14.4 - 26 * u)},
             expr="neutral", blink=t < 0.35)
    elif t < tp - 0.35:
        u = (t - 1.15) / (tp - 0.35 - 1.15)
        x = lerp(98, 112, u)
        hero(img, x, GROUND, look=1, walk_t=(x - 98) / 2.67)
    else:
        reach = ease((t - (tp - 0.35)) / 0.35) - 0.6 * ease((t - tp - 0.25) / 0.3)
        # button face centre (135,159): shoulder of actor at x=112 is ~ (112, 207)
        hand_r = (lerp(4, 9.0, reach), lerp(13.5, -9.0, reach))
        hero(img, 112, GROUND, look=1, hands={"right": hand_r}, expr="happy" if t > tp + 0.15 else "neutral")
    # HUD + floating gain
    mult = 1.00 if t < tp else 1.01
    hud(img, 1, mult)
    if tp <= t < tp + 1.0:
        u = (t - tp)
        d = ImageDraw.Draw(img)
        P.draw_label(d, (120, int(176 - 16 * u)), "+0.01", GREEN)


def s_book(img, t):
    t0 = SC[1][1]
    sub = Image.new("RGB", (90, 128), "#1c1a2a")
    K.draw_speckled_wall(sub, 0, 0, 90, 128, "#1c1a2a", "#262438", "#131220", mod=89)
    d = ImageDraw.Draw(sub)
    d.rectangle([0, 92, 89, 127], fill="#5a4636")  # desk
    d.line([(0, 92), (89, 92)], fill="#7a5e44")
    # open book
    d.rectangle([12, 60, 44, 92], fill="#e8dcc0", outline=INK)
    d.rectangle([45, 60, 77, 92], fill="#efe4ca", outline=INK)
    for yy in range(66, 90, 4):
        d.line([(16, yy), (40, yy)], fill="#b8a888")
        d.line([(49, yy), (73, yy)], fill="#b8a888")
    tc = EV["page1"]
    # turning page: right page lifts and sweeps to left around spine x=44.5
    u = clamp((t - (tc - 0.25)) / 0.55)
    if 0 < u < 1:
        wpx = int(round(32 * math.cos(math.pi * u)))
        if wpx > 0:
            d.rectangle([45, 58, 45 + wpx, 90], fill="#fff6de", outline=INK)
        elif wpx < 0:
            d.rectangle([44 + wpx, 58, 44, 90], fill="#fff6de", outline=INK)
        hand = (45 + wpx, 74)
    else:
        hand = (76, 80) if u == 0 else (14, 80)
    # arm from lower right (white line + wristband) to page edge
    hx = hand[0] if 0 < u < 1 else lerp(84, 76, clamp((t - t0) / 0.3)) if u == 0 else lerp(14, 60, clamp((t - tc - 0.35) / 0.4))
    hy = hand[1]
    K.px_line(sub, 89, 112, int(hx), int(hy), WHITE)
    K.px_line(sub, 90, 112, int(hx) + 1, int(hy), "#0c101c")
    d.rectangle([int(hx) - 1, int(hy) - 1, int(hx) + 1, int(hy) + 1], fill=WHITE)
    # page counter tag
    P.draw_label(d, (6, 10), "PÁG %d" % (12 if t < tc else 13), TEAL)
    img.paste(sub.resize((180, 256), Image.Resampling.NEAREST), (0, 0))
    ImageDraw.Draw(img).rectangle([0, 256, W - 1, H - 1], fill="#141a29")


def pushup_body(img, fx, floor, height):
    """Side-view plank: feet planted at fx, hands planted below shoulder; fixed bone lengths."""
    L = 30.0
    sh_y = floor - height
    dx = math.sqrt(max(1.0, L * L - (floor - 1 - sh_y) ** 2))
    foot = (fx, floor - 1)
    sh = (fx - dx, sh_y)
    hip = (lerp(foot[0], sh[0], 18 / 30), lerp(foot[1], sh[1], 18 / 30))
    hand = (sh[0], floor - 1)
    try:
        elbow = P.two_bone(sh, hand, 7.3, 7.3, 1)
    except ValueError:
        elbow = ((sh[0] + hand[0]) / 2, (sh[1] + hand[1]) / 2)
    head = (sh[0] - 7.2, sh[1] - 3.5)
    d = ImageDraw.Draw(img)
    knee = ((foot[0] + hip[0]) / 2, (foot[1] + hip[1]) / 2)
    P.limb(d, [foot, knee, hip])
    P.limb(d, [hip, sh, (head[0] + 4, head[1] + 1.5)])
    P.limb(d, [sh, elbow, hand])
    hx, hy = round(head[0]), round(head[1])
    d.ellipse((hx - 5, hy - 5, hx + 5, hy + 5), fill=INK)
    d.ellipse((hx - 4, hy - 4, hx + 4, hy + 4), fill=WHITE)
    d.line((hx - 3, hy, hx - 1, hy), fill=INK)
    d.point((hx - 2, hy + 1), fill=INK)
    d.line((hx - 3, hy + 3, hx - 1, hy + 3), fill=INK)
    d.line((round(foot[0]) - 1, round(foot[1]), round(foot[0]) + 2, round(foot[1])), fill=WHITE)
    d.rectangle([round(hand[0]) - 1, round(hand[1]) - 1, round(hand[0]), round(hand[1])], fill=TEAL)


def s_pushup(img, t):
    room(img, "#2e3a44", "#3a4854", "#232d36", ("#3b3346", "#4b4258"))
    d = ImageDraw.Draw(img)
    d.rectangle([40, GROUND - 2, 150, GROUND], fill="#5a8a7a", outline=INK)  # mat
    K.draw_pixel_corkboard(img, 20, 120, 60, 36, chart_mode=True)
    K.draw_pixel_plant(img, 162, GROUND)
    t1 = EV["pushdown1"]
    cyc = 0.62
    ph = (t - (t1 - 0.3)) / cyc
    depth = 0.5 - 0.5 * math.cos(2 * math.pi * clamp(ph, 0, 1.75)) if ph > 0 else 0
    height = lerp(13.2, 6.5, depth)
    pushup_body(img, 132, GROUND - 2, height)
    zoom2(img, 112, 200)
    hud(img, 1, 1.01)


def seated_hero(img, seat_x, seat_y, look=1, hands=None, expr="neutral", blink=False, lean=0.09):
    hip = (seat_x, seat_y - 1.5)
    feet = {"left": (seat_x + 7.2 * look, seat_y + 12.2), "right": (seat_x + 10.2 * look, seat_y + 12.2)}
    kb = {"left": -look, "right": -look}
    pose = P.make_pose(hip, mode="sad", look=look, lean=lean * look, feet=feet,
                       hand_offsets=hands or {"left": (2.2, 11.2), "right": (4.8, 11.4)}, knee_bends=kb)
    P.draw_actor(img, pose, look=look, expression=expr, blink=blink)
    d = ImageDraw.Draw(img)
    hx, hy = round(pose["left_hand"][0]), round(pose["left_hand"][1])
    d.rectangle([hx - 1, hy - 1, hx, hy], fill=TEAL)
    return pose


def s_desk(img, t):
    t0 = SC[3][1]
    room(img, "#3a3346", "#4a4258", "#2a2436")
    d = ImageDraw.Draw(img)
    # wall clock: minute hand sweeps 10 minutes during the shot
    u = clamp((t - t0) / (SC[3][2] - t0))
    K.draw_true_pixel_clock(img, 120, 150, 11, -math.pi / 2 + u * math.pi / 3, -math.pi / 2 + math.pi * 0.62, "+10 MIN")
    # desk (pulled close so the seated hand reaches the notebook with fixed arm bones)
    d.rectangle([76, 206, 150, 210], fill="#a68462", outline=INK)
    d.rectangle([80, 210, 83, GROUND - 1], fill="#7a5e44")
    d.rectangle([143, 210, 146, GROUND - 1], fill="#7a5e44")
    d.rectangle([80, 202, 98, 206], fill="#efe4ca", outline=INK)  # notebook
    d.rectangle([120, 198, 126, 206], fill="#5c6c86", outline=INK)  # mug
    # chair
    d.rectangle([54, 214, 74, 217], fill="#5c6c86", outline=INK)
    d.rectangle([54, 190, 57, 214], fill="#5c6c86", outline=INK)
    d.rectangle([56, 217, 58, GROUND - 1], fill="#49576e")
    d.rectangle([70, 217, 72, GROUND - 1], fill="#49576e")
    # writing hand oscillates along the notebook
    wx = 0.5 + 0.5 * math.sin((t - t0) * 9)
    pose = seated_hero(img, 66, 214, look=1, hands={"left": (8, 6), "right": (lerp(10.0, 13.0, wx), 3.0)},
                       blink=(t - t0) % 2.2 > 2.05, lean=0.25)
    px_, py_ = pose["right_hand"]
    K.px_line(img, round(px_), round(py_), round(px_) + 2, round(py_) - 4, GOLD)  # pencil in hand
    zoom2(img, 100, 180)
    hud(img, 1, 1.01)


def street(img, sky_top="#8fb4d8", sky_bot="#e8d6b0"):
    K.bayer_gradient(img, 0, GROUND, K.hex_rgb(sky_top), K.hex_rgb(sky_bot))
    d = ImageDraw.Draw(img)
    for i, (bx, bw, bh) in enumerate(((0, 34, 120), (36, 28, 90), (66, 40, 140), (108, 30, 100), (140, 40, 130))):
        d.rectangle([bx, GROUND - bh, bx + bw, GROUND - 40], fill="#5c6680" if i % 2 else "#4e5872", outline=INK)
        for wy in range(GROUND - bh + 8, GROUND - 46, 12):
            for wx in range(bx + 5, bx + bw - 4, 9):
                d.rectangle([wx, wy, wx + 3, wy + 4], fill="#c9d4e2" if (wx + wy) % 3 else "#e8c66a")
    K.draw_brick_wall(img, 0, GROUND - 40, W, GROUND, "#6e5a58", "#4e3e3e", 8, 16)
    K.draw_stone_tiles(img, GROUND, H, "#5a5a66", "#6c6c7a")
    d.line([(0, GROUND), (W - 1, GROUND)], fill="#8a8a96")


def s_day1(img, t):
    t0 = SC[4][1]
    street(img)
    d = ImageDraw.Draw(img)
    # passers-by in the back lane (y=GROUND-4), walking right, not looking
    for k, (x0, cap, ph) in enumerate(((-20, "#c85a48", False), (-48, None, True))):
        x = x0 + (t - t0) * 24
        if -12 < x < W + 12:
            hero(img, x, GROUND - 4, look=1, walk_t=(x - x0) / 2.67, satchel=False, band=False, cap=cap,
                 phone=ph, hands={"right": (6, 3)} if ph else None)
    tp = EV["brick_place"]
    # C crouches and places the first brick at x=96..111 on the ground (contact tp)
    if t < tp:
        u = ease((t - t0) / (tp - t0))
        crouch = 6.5 * u
        hero(img, 88, GROUND, look=1, crouch=crouch, hands={"left": (5, 11), "right": (8, 11)})
        # brick held between hands
        pose_hand_y = GROUND - 16.8 + crouch - 12 + 11
        brick(img, 92, pose_hand_y - 4 + 4 * u)
    else:
        brick(img, 92, GROUND - 8)
        rise = ease((t - tp - 0.15) / 0.45)
        crouch = 6.5 * (1 - rise)
        nv = n(26)
        look = 1
        expr = "neutral"
        hands = None
        if n(24) <= t < nv:
            look = 1   # watches passers-by going right
            expr = "happy" if t < n(24) + 0.3 else "neutral"
        if t >= nv:
            # "Nem você": looks down at the brick, small shrug
            sh = ease((t - nv) / 0.35)
            hands = {"left": (-2 - 6 * sh, 14.4 - 6 * sh), "right": (2 + 6 * sh, 14.4 - 6 * sh)}
        hero(img, 84, GROUND, look=look, crouch=crouch, hands=hands, expr=expr,
             blink=(t - t0) % 2.4 > 2.28)
    hud(img, 1, 1.01)


def calendar(img, x, y, day, flip_u=None):
    d = ImageDraw.Draw(img)
    d.rectangle([x, y, x + 36, y + 32], fill="#efe4ca", outline=INK)
    d.rectangle([x, y, x + 36, y + 7], fill=RED, outline=INK)
    P.draw_label(d, (x + 9, y - 1), "DIA", WHITE, shadow=False)
    s = str(day)
    tw, _ = P.text_size(s, 2)
    P.draw_label(d, (x + 18 - tw // 2, y + 8), s, INK, scale=2, shadow=False)
    if flip_u is not None and 0 < flip_u < 1:
        hh = int(32 * (1 - flip_u))
        d.rectangle([x, y + 7, x + 36, y + 7 + hh // 2], fill="#fff6de", outline=INK)


def s_day30(img, t):
    t0 = SC[5][1]
    street(img, "#9cc2e0", "#f0dcb4")
    flips = EV["flip_days30"]
    k = sum(1 for f in flips if t >= f)
    day = [1, 7, 14, 21, 26, 30][k]
    fu = None
    for f in flips:
        if f - 0.12 <= t < f:
            fu = (t - (f - 0.12)) / 0.12
    calendar(img, 120, 120, day, fu)
    mult = 1.01 ** day
    tower(img, 92, GROUND, 8 * mult)
    # C beside the wall: looks at it, then scratches head on "parece que nada mudou"
    sc = n(31)
    if t < sc:
        hero(img, 80, GROUND, look=1 if t < flips[-1] else -1, expr="neutral", blink=(t - t0) % 2.3 > 2.18)
    else:
        s = 0.5 + 0.5 * math.sin((t - sc) * 14)
        hero(img, 80, GROUND, look=1, hands={"right": (3 + s * 1.5, -8.5)}, expr="sad")
    hud(img, day, mult)


def s_graph(img, t):
    t0 = SC[6][1]
    sub = Image.new("RGB", (90, 128), "#121622")
    K.draw_speckled_wall(sub, 0, 0, 90, 128, "#121622", "#1b2130", "#0b0e16", mod=97)
    d = ImageDraw.Draw(sub)
    d.rectangle([6, 10, 83, 86], fill="#1a2a36", outline=TEAL)
    ox, oy = 12, 80
    d.line([(ox, 16), (ox, oy)], fill="#8898a8")
    d.line([(ox, oy), (78, oy)], fill="#8898a8")
    # "soma": straight dashed line, draws during "Mas 1% não soma"
    us = clamp((t - (n(35))) / (n(40, "end") - n(35)))
    xe = int(ox + us * 64)
    for x in range(ox, xe, 2):
        y = oy - (x - ox) * 0.42
        sub.putpixel((x, int(y)), K.hex_rgb("#8898a8"))
    if us > 0.6:
        P.draw_label(d, (50, 48), "SOMA", "#8898a8", shadow=False)
    tc = EV["graph_click"]
    # button X1.01
    K.draw_bevel_button(sub, 22, 96, 66, 114, mode="teal", pressed=tc <= t < tc + 0.22, label="X1.01")
    # cursor approaches the button, clicks at tc
    cu = ease((t - (tc - 0.7)) / 0.6)
    K.draw_pixel_cursor_sprite(sub, lerp(76, 44, cu), lerp(124, 104, cu), clicking=tc <= t < tc + 0.18)
    if t >= tc:
        ue = clamp((t - tc) / 0.8)
        prev = None
        for x in range(ox, int(ox + ue * 64) + 1):
            v = (x - ox) / 64.0
            y = oy - 2 - 62 * ((1.01 ** (v * 365) - 1) / (1.01 ** 365 - 1))
            y = max(14, y)
            if prev:
                K.px_line(sub, prev[0], prev[1], x, int(y), GOLD)
            prev = (x, int(y))
        if ue > 0.9:
            P.draw_label(d, (14, 18), "MULTIPLICA", GOLD, shadow=False)
    img.paste(sub.resize((180, 256), Image.Resampling.NEAREST), (0, 0))
    ImageDraw.Draw(img).rectangle([0, 256, W - 1, H - 1], fill="#141a29")


def s_tower(img, t):
    """Tall world 180x720, ground at 690; camera pans up while the tower grows 1.35x -> 37.78x."""
    WH, G = 720, 690
    world = Image.new("RGB", (W, WH))
    K.bayer_gradient(world, 0, G, K.hex_rgb("#2a3a6a"), K.hex_rgb("#f0c890"))
    d = ImageDraw.Draw(world)
    for (cx, cy) in ((20, 120), (150, 80), (90, 40), (40, 260), (160, 300), (110, 200)):  # stars high up
        d.point((cx, cy), fill=CREAM)
    for i, (bx, bw, bh) in enumerate(((0, 30, 90), (32, 26, 60), (120, 34, 110), (156, 24, 70))):
        d.rectangle([bx, G - bh, bx + bw, G], fill="#4e5872", outline=INK)
    K.draw_stone_tiles(world, G, WH, "#5a5a66", "#6c6c7a")
    d.line([(0, G), (W - 1, G)], fill="#8a8a96")
    tg, ts = EV["grow_start"], EV["stamp37"]
    flips = EV["flip_days365"]
    k = sum(1 for f in flips if t >= f)
    day = [30, 120, 210, 300, 365][k]
    # tower height
    if t < tg:
        mult_h = 1.01 ** 30
    else:
        u = ease(clamp((t - tg) / 1.15))
        mult_h = lerp(1.01 ** 30, 1.01 ** 365, u)
    hpx = 8 * mult_h
    TX = 82
    # ghost outline of the additive guess (1 + 3.65 = 4.65 units) with label
    if t >= EV["ghost_outline"]:
        gh = int(8 * 4.65)
        for yy in range(G - gh, G, 2):
            world.putpixel((TX - 1, yy), K.hex_rgb(CREAM))
            world.putpixel((TX + 16, yy), K.hex_rgb(CREAM))
        for xx in range(TX - 1, TX + 17, 2):
            world.putpixel((xx, G - gh), K.hex_rgb(CREAM))
        if t < tg + 0.6:
            P.draw_label(d, (TX - 30, G - gh - 14), "365%", CREAM)
    tower(world, TX, G, hpx)
    top = G - hpx
    # C: stands left of the wall, hops on top at hop_on_wall, then rides the top
    th = EV["hop_on_wall"]
    if t < th - 0.25:
        hero(world, 70, G, look=1, blink=(t % 2.4) > 2.28)
    elif t < th + 0.2:
        u = clamp((t - (th - 0.25)) / 0.45)
        x = lerp(70, TX + 8, u)
        y = lerp(G, top, u) - math.sin(math.pi * u) * 10
        hero(world, x, y, look=1, crouch=3 * math.sin(math.pi * u))
    else:
        happy = t >= tg + 0.4
        arms = None
        if t >= ts:
            w = ease((t - ts) / 0.3)
            arms = {"left": (-2 - 6 * w, 14.4 - 22 * w), "right": (2 + 6 * w, 14.4 - 22 * w)}
        elif t >= tg:
            arms = {"left": (-9, 5), "right": (10, 3)}  # brace while rising
        look = 1
        if t < tg and t >= n(50) - 0.15:
            if t < n(57):  # points at the additive "365%" guess
                look = -1
                pu = ease((t - (n(50) - 0.15)) / 0.3)
                arms = {"right": (lerp(2, 12, pu), lerp(14.4, -4, pu))}
            else:          # "...melhor." -> unimpressed shrug
                su = ease((t - n(57)) / 0.25)
                arms = {"left": (-2 - 7 * su, 14.4 - 7 * su), "right": (2 + 7 * su, 14.4 - 7 * su)}
        hero(world, TX + 8, top, look=look, hands=arms, expr="happy" if happy else "neutral",
             crouch=2.0 if tg <= t < tg + 1.15 else 0.0, blink=(t % 2.4) > 2.28)
    # camera: keep top of tower at ~screen y 120 once it rises
    want = clamp(top - 120, 0, WH - 256)
    y0 = int(round(min(WH - 256, want)))
    img.paste(world.crop((0, y0, W, y0 + 256)), (0, 0))
    ImageDraw.Draw(img).rectangle([0, 256, W - 1, H - 1], fill="#141a29")
    blink_q = (tg - 0.4 <= t < tg) and int(t * 6) % 2 == 0
    mult_txt = "%.2fX" % (1.01 ** day if t >= tg + 1.15 else mult_h) if t >= tg else ("?.??X" if day > 30 else "%.2fX" % (1.01 ** 30))
    hud(img, day, mult_txt, GOLD if t >= tg else TEAL, blink_q)
    if t >= ts:
        u = clamp((t - ts) / 0.12)
        sc = 3 if u >= 1 else 4
        txt = "37X"
        tw, th_ = P.text_size(txt, sc)
        dd = ImageDraw.Draw(img)
        P.draw_label(dd, ((W - tw) // 2, 34), txt, GOLD, scale=sc)


def s_minus(img, t):
    tc = EV["minus_click"]
    sub = Image.new("RGB", (90, 128), "#1a1216")
    K.draw_speckled_wall(sub, 0, 0, 90, 128, "#1a1216", "#26181e", "#100a0e", mod=97)
    flipped = t >= tc
    K.draw_bevel_button(sub, 18, 44, 72, 72, mode="coral" if flipped else "teal",
                        pressed=tc <= t < tc + 0.22, label="-1%" if flipped else "+1%", brackets=flipped)
    cu = ease((t - (tc - 0.6)) / 0.5)
    K.draw_pixel_cursor_sprite(sub, lerp(80, 46, cu), lerp(120, 58, cu), clicking=tc <= t < tc + 0.18)
    img.paste(sub.resize((180, 256), Image.Resampling.NEAREST), (0, 0))
    ImageDraw.Draw(img).rectangle([0, 256, W - 1, H - 1], fill="#1a1216")


def s_erosion(img, t):
    t0 = SC[9][1]
    street(img, "#3a2a3a", "#8a5a5a")
    d = ImageDraw.Draw(img)
    cr = EV["crumbles"]
    # day counter runs 1 -> 365 across the shot; multiplier 0.99^d
    u = clamp((t - (t0 + 0.2)) / (cr[-1] - t0 - 0.1))
    day = max(1, int(round(1 + 364 * u)))
    mult = 0.99 ** day
    h = 8 * mult
    hpx = max(1, int(round(h))) if mult > 0.05 else 1
    TX = 92
    if hpx >= 2:
        tower(img, TX, GROUND, hpx, col="#8a5a4a")
    else:
        d.rectangle([TX + 7, GROUND - 1, TX + 8, GROUND - 1], fill="#8a5a4a")
    # crumble debris after each crumble event
    for k, c in enumerate(cr):
        if c <= t < c + 0.6:
            a = (t - c) / 0.6
            for j in range(4):
                px = TX + 3 + j * 3 + int(a * (j - 1.5) * 6)
                py = int(GROUND - 6 + a * 6) - (j % 2)
                d.point((px, min(GROUND - 1, py)), fill="#8a5a4a")
    # C: looks down, sadder; crouches toward the crumb near the end
    cu = ease((t - cr[-1]) / 0.5)
    hero(img, 78, GROUND, look=1, crouch=6.0 * cu, expr="sad" if t > cr[0] else "neutral",
         hands={"left": (-2, 14.4), "right": (5, 12.5)}, blink=(t - t0) % 2.5 > 2.38)
    hud(img, day, mult, RED)


def s_today(img, t):
    """Dusk. C walks in carrying today's brick and lays it: the first course of a new tower."""
    t0 = SC[10][1]
    street(img, "#3a3a6a", "#e8a070")
    tp, tb = EV["pickup"], EV["brick_today"]
    BX = 96
    if t < tb - 0.6:
        u = clamp((t - t0) / (tb - 0.6 - t0))
        x = lerp(30, 88, ease(u))
        pose = hero(img, x, GROUND, look=1, walk_t=(x - 30) / 2.67, hands={"left": (6, 9), "right": (9, 9)})
        lh, rh = pose["left_hand"], pose["right_hand"]
        brick(img, (lh[0] + rh[0]) / 2 - 8, (lh[1] + rh[1]) / 2 - 6)
    elif t < tb:
        u = ease((t - (tb - 0.6)) / 0.6)
        crouch = 6.5 * u
        hero(img, 88, GROUND, look=1, crouch=crouch, hands={"left": (6, 9 + 2 * u), "right": (9, 9 + 2 * u)})
        brick(img, BX, lerp(GROUND - 22, GROUND - 8, u))
    else:
        brick(img, BX, GROUND - 8)
        rise = ease((t - tb - 0.15) / 0.45)
        hero(img, 88, GROUND, look=1, crouch=6.5 * (1 - rise), expr="happy" if rise > 0.5 else "neutral",
             blink=(t - t0) % 2.6 > 2.48)
    hud(img, 1, 1.01 if t >= tb else 1.00)


def s_ending(img, t, frame):
    """Twilight sky: C sits on today's brick looking up while the reflection types."""
    sky = Image.new("RGB", (W, H))
    K.bayer_gradient(sky, 0, GROUND, K.hex_rgb("#141c3a"), K.hex_rgb("#6a4a6a"))
    img.paste(sky.crop((0, 0, W, GROUND)), (0, 0))
    d = ImageDraw.Draw(img)
    for i, (sx, sy) in enumerate(((14, 20), (160, 34), (40, 140), (130, 150), (88, 12), (24, 96), (168, 108), (70, 168))):
        tw = (math.sin(t * 2.2 + i * 1.7) + 1) / 2
        d.point((sx, sy), fill=CREAM if tw > 0.35 else "#7a7aa0")
    for i, (bx, bw, bh) in enumerate(((0, 34, 70), (36, 28, 50), (120, 30, 64), (152, 28, 44))):
        d.rectangle([bx, GROUND - bh, bx + bw, GROUND], fill="#2a2e48", outline=INK)
        for wy in range(GROUND - bh + 6, GROUND - 8, 10):
            d.rectangle([bx + 6, wy, bx + 9, wy + 3], fill=GOLD if (bx + wy) % 4 else "#5a5e7a")
    K.draw_stone_tiles(img, GROUND, H, "#3a3a4e", "#4a4a62")
    d.line([(0, GROUND), (W - 1, GROUND)], fill="#6a6a86")
    brick(img, 96, GROUND - 8)
    t0 = END_START
    # sit-down (0 -> 0.5 s), then looking up, small hand to knee / point at sky
    su = ease((t - t0) / 0.5)
    if su < 1:
        hero(img, lerp(88, 100, su), GROUND - 8 * su, look=1, crouch=5 * math.sin(math.pi * su), expr="happy")
    else:
        lu = 0.5 + 0.5 * math.sin((t - t0) * 1.3)
        pt = ease((t - END_COMPLETE_T + 0.2) / 0.5) - ease((t - END_COMPLETE_T - 1.6) / 0.5)
        hands = {"left": (2.2, 11.2), "right": (lerp(4.8, 9.0, pt), lerp(11.4, -6.0, pt))}
        seated_hero(img, 101, GROUND - 8, look=1 if lu > 0.2 else -1, hands=hands, expr="happy",
                    blink=(t - t0) % 3.1 > 2.98, lean=-0.12)
    ImageDraw.Draw(img).rectangle([0, BAND[0], W - 1, BAND[1]], fill="#141a29")


SCENES = {"s01-bedroom": s_bedroom, "s02-book": s_book, "s03-pushup": s_pushup, "s04-desk": s_desk,
          "s05-day1": s_day1, "s06-day30": s_day30, "s07-graph": s_graph, "s08-tower": s_tower,
          "s09-minus": s_minus, "s10-erosion": s_erosion, "s11-today": s_today}


def frame_image(fi):
    t = fi / FPS
    img = Image.new("RGB", (W, H), "#000000")
    if ENDING and t >= END_START:
        s_ending(img, t, fi)
        big = img.resize((360, 640), Image.Resampling.NEAREST)
        big = END_PLAN.draw(big, fi)
        out = big.resize((1080, 1920), Image.Resampling.NEAREST)
        fade = clamp((t - (DURATION - 0.6)) / 0.6)
        if fade > 0:
            out = Image.blend(out, Image.new("RGB", out.size, "#000000"), fade)
        return out
    for name, a, b in SC:
        if a <= t < b:
            SCENES[name](img, t)
            break
    draw_caption_band(img, t)
    return P.upscale(img, SCALE)


def main():
    import subprocess
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "build", "picture.mp4")
    only = sys.argv[2] if len(sys.argv) > 2 else None
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if only == "stills":
        for fi in [int(x * FPS) for x in json.loads(sys.argv[3])]:
            frame_image(fi).resize((270, 480), Image.Resampling.NEAREST).save(os.path.join(os.path.dirname(out), "f%05d.png" % fi))
        return
    proc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                             "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                             "-crf", "16", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for fi in range(TOTAL_FRAMES):
        proc.stdin.write(frame_image(fi).tobytes())
    proc.stdin.close()
    proc.wait()
    print(json.dumps({"frames": TOTAL_FRAMES, "duration": DURATION, "end_start": END_START,
                      "end_complete": END_COMPLETE_T}))


if __name__ == "__main__":
    main()
