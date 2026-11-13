import sys
sys.path.insert(0, '/home/claude/tools')
from pixedit import *

base0 = widen(load('/home/claude/work/q_frame_00.png'), 0, 12)   # parado
base5 = widen(load('/home/claude/work/q_frame_05.png'), 0, 12)   # passada larga

def jab_windup():
    return overlay(base0, 14, 13, [
        "  ooo  ",
        " ossso ",
        "omssso ",
        "ogzsso ",
        "oggoo  ",
        "ogo    ",
        "oo     ",
    ])

def jab_extend():
    g = shift_rows(base0, 0, 23, 1)
    return overlay(g, 16, 14, [
        "        ooo ",
        "oooooooossso",
        "ollmmmmmssso",
        "ogggggggzsso",
        "ooooooooooo ",
    ])

def jab_recover():
    g = shift_rows(base0, 0, 23, 1)
    return overlay(g, 16, 14, [
        "     ooo ",
        "ooooossso",
        "ollmmssso",
        "ogggzsso ",
        "oooooooo ",
    ])

def cross_windup():
    g = overlay(base5, 15, 12, [
        " ooo ",
        "ossso",
        "mssso",
        "gzsso",
        "oooo ",
    ])
    # tira a mão que estava na cintura (é ela que vai socar)
    return overlay(g, 21, 11, ["ggo", "ggo"])

def cross_extend():
    g = shift_rows(base5, 0, 22, 1)
    g = overlay(g, 16, 13, [
        "           ooo ",
        "ooooooooooossso",
        "olllmmmmmmmssso",
        "ogggggggggzsso ",
        "oooooooooooooo ",
    ])
    return overlay(g, 21, 12, ["go.", "ggo."])

def cross_recover():
    g = shift_rows(base5, 0, 22, 1)
    g = overlay(g, 16, 13, [
        "       ooo ",
        "ooooooossso",
        "olllmmmssso",
        "ogggggzsso ",
        "oooooooooo ",
    ])
    return overlay(g, 21, 12, ["go.", "ggo."])

FRAMES = {
    'jab_windup': jab_windup, 'jab_extend': jab_extend, 'jab_recover': jab_recover,
    'cross_windup': cross_windup, 'cross_extend': cross_extend, 'cross_recover': cross_recover,
}

if __name__ == '__main__':
    items = [(base0, 'base0')] + [(f(), k) for k, f in FRAMES.items()]
    preview(items, '/home/claude/work/punch/punch_v2.png', s=9)
    for k, f in FRAMES.items():
        Image.fromarray(to_rgba(f())).save(f'/home/claude/work/punch/{k}.png')
