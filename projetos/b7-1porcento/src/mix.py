#!/usr/bin/env python3
"""Sound spotting + mix. SFX times come from render.EV (same events the picture uses)."""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import render as R  # noqa: E402
from b7_pure_pixel_kit import write_ending_keys_wav  # noqa: E402

ROOT = R.ROOT
LIB = os.path.join(ROOT, "audio", "lib", "audio")
LIB2 = os.path.join(ROOT, "audio", "lib2", "audio")
F = {
    "click": (os.path.join(LIB, "kenney-interface/click_002.ogg"), "kenney-interface-click-002"),
    "click2": (os.path.join(LIB, "kenney-interface/click_004.ogg"), "kenney-interface-click-004"),
    "powerup": (os.path.join(LIB, "kenney-digital/powerUp2.ogg"), "kenney-digital-power-up2"),
    "phaserup": (os.path.join(LIB, "kenney-digital/phaserUp3.ogg"), "kenney-digital-phaser-up3"),
    "phaserdown": (os.path.join(LIB, "kenney-digital/phaserDown2.ogg"), "kenney-digital-phaser-down2"),
    "flip1": (os.path.join(LIB, "kenney-rpg/bookFlip1.ogg"), "kenney-rpg-book-flip1"),
    "flip2": (os.path.join(LIB, "kenney-rpg/bookFlip2.ogg"), "kenney-rpg-book-flip2"),
    "flip3": (os.path.join(LIB, "kenney-rpg/bookFlip3.ogg"), "kenney-rpg-book-flip3"),
    "stone1": (os.path.join(LIB, "rubberduck-general-100-2/sfx100v2_stones_01.ogg"), "rubberduck-general-100-2-sfx100v2-stones-01"),
    "stone2": (os.path.join(LIB, "rubberduck-general-100-2/sfx100v2_stones_02.ogg"), "rubberduck-general-100-2-sfx100v2-stones-02"),
    "stone3": (os.path.join(LIB, "rubberduck-general-100-2/sfx100v2_stones_03.ogg"), "rubberduck-general-100-2-sfx100v2-stones-03"),
    "step0": (os.path.join(LIB2, "kenney-impact/footstep_concrete_000.ogg"), "kenney-impact-footstep-concrete-000"),
    "step1": (os.path.join(LIB2, "kenney-impact/footstep_concrete_001.ogg"), "kenney-impact-footstep-concrete-001"),
    "thud": (os.path.join(LIB2, "kenney-impact/impactGeneric_light_002.ogg"), "kenney-impact-impact-generic-light-002"),
}
MUSIC = os.path.join(LIB, "music/bgm-bit-quest.mp3")


def cues():
    E = R.EV
    c = [
        ("press1", "click", E["press1"], 0.55, "Hand contacts the +1% wall button"),
        ("press1", "powerup", E["press1"] + 0.06, 0.22, "+0.01 gain appears over the button"),
        ("page1", "flip1", E["page1"] - 0.12, 0.7, "Page lifts and turns in the book insert"),
        ("brick_place", "stone1", E["brick_place"], 0.6, "First brick set down on the pavement"),
        ("graph_click", "click2", E["graph_click"], 0.55, "Cursor clicks X1.01"),
        ("graph_click", "phaserup", E["graph_click"] + 0.05, 0.25, "Exponential curve shoots up"),
        ("hop_on_wall", "step1", E["hop_on_wall"] + 0.2, 0.5, "C lands on the low wall"),
        ("grow_start", "phaserup", E["grow_start"], 0.3, "Tower starts climbing"),
        ("stamp37", "thud", E["stamp37"], 0.55, "37X stamp lands"),
        ("minus_click", "click", E["minus_click"], 0.55, "Cursor clicks; button flips to -1%"),
        ("minus_click", "phaserdown", E["minus_click"] + 0.05, 0.3, "Red -1% state"),
        ("brick_today", "stone3", E["brick_today"], 0.55, "Today's brick set down"),
    ]
    for k, tt in enumerate(E["passerby_steps"]):
        c.append(("passerby_steps", "step%d" % (k % 2), tt, 0.16, "Passer-by footfall (background)"))
    for k, tt in enumerate(E["flip_days30"]):
        c.append(("flip_days30", "flip%d" % (2 + k % 2), tt - 0.1, 0.35, "Calendar page flip"))
    for k, tt in enumerate(E["flip_days365"]):
        c.append(("flip_days365", "flip%d" % (2 + k % 2), tt - 0.1, 0.3, "Calendar page flip"))
    for k, tt in enumerate(E["crumbles"]):
        c.append(("crumbles", "stone%d" % (k % 3 + 1), tt, 0.5, "Block crumbles a step"))
    return c


def main():
    out_dir = os.path.join(ROOT, "build")
    keys = os.path.join(out_dir, "ending_keys.wav")
    if R.ENDING:
        write_ending_keys_wav(R.END_PLAN, R.DURATION, keys, peak=0.09)
    else:  # no end screen: silent key track keeps the graph identical
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono",
                        "-t", "%.3f" % R.DURATION, keys], check=True)
    D = R.DURATION
    se = R.EV["speech_end"]
    e0, e1 = R.SC[9][1], R.SC[9][2]
    # music envelope: 0.11 under speech, planned dip during the -1% erosion, lift after speech, fade out
    vol = ("if(lt(t,%.2f),0.16,if(lt(t,%.2f),0.16-0.11*min(1,(t-%.2f)/0.4),if(lt(t,%.2f),0.05+0.11*min(1,(t-%.2f)/0.5),"
           "if(lt(t,%.2f),0.16+0.16*min(1,(t-%.2f)/1.0),0.32*max(0,1-(t-%.2f)/1.4)))))"
           % (e0, e1, e0, se, e1, D - 1.4, se + 0.1, D - 1.4)) if R.ENDING else (
           "if(lt(t,%.2f),0.16,if(lt(t,%.2f),0.16-0.11*min(1,(t-%.2f)/0.4),if(lt(t,%.2f),0.05+0.11*min(1,(t-%.2f)/0.5),"
           "0.16*max(0,1-(t-%.2f)/0.45))))" % (e0, e1, e0, D - 0.45, e1, D - 0.45))
    cs = cues()
    inputs = ["-i", os.path.join(ROOT, "audio", "narration.wav"), "-i", MUSIC, "-i", keys]
    filt = ["[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,adelay=%d|%d,apad,atrim=0:%.3f[v]" % (R.OFF * 1000, R.OFF * 1000, D),
            "[1:a]aresample=48000,atrim=0:%.3f,volume='%s':eval=frame[m]" % (D, vol),
            "[2:a]aresample=48000,pan=stereo|c0=c0|c1=c0,atrim=0:%.3f,volume=0.9[k]" % D]
    labels = ["[v]", "[m]", "[k]"]
    for i, (ev, key, tt, g, why) in enumerate(cs):
        inputs += ["-i", F[key][0]]
        ms = int(round(tt * 1000))
        filt.append("[%d:a]aresample=48000,aformat=channel_layouts=stereo,volume=%.2f,adelay=%d|%d[s%d]" % (3 + i, g, ms, ms, i))
        labels.append("[s%d]" % i)
    filt.append("%samix=inputs=%d:normalize=0:duration=first,alimiter=limit=0.89,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[mix]" % ("".join(labels), len(labels)))
    stems = os.path.join(out_dir, "mix.wav")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *inputs, "-filter_complex", ";".join(filt),
                    "-map", "[mix]", "-t", "%.3f" % D, stems], check=True)
    json.dump([{"event": e, "sfx": k, "asset_id": F[k][1], "time": round(t, 3), "gain": g, "purpose": w} for e, k, t, g, w in cs],
              open(os.path.join(out_dir, "sfx_cues.json"), "w"), indent=1, ensure_ascii=False)
    print("cues", len(cs))


if __name__ == "__main__":
    main()
