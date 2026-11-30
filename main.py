#!/usr/bin/env python3
"""World news for Sunday 29 November 2026, drawn as one image.

Standard library only. The program builds a 1024 by 1024 picture in
memory and writes it as a PNG to /output/entry.png, or to the directory
named by MAKEFUN_OUTPUT_DIR when that is set. No network is used and
two runs write identical bytes, because every number here is fixed.
"""
import os
import struct
import zlib
from pathlib import Path

W = 1024
H = 1024
WHITE = (255, 255, 255)
BLACK = (20, 20, 30)
NAVY = (16, 42, 92)
RED = (178, 34, 34)
GREY = (238, 238, 240)
DARKGREY = (90, 90, 100)

FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
}

STORIES = [
    ("1", "SPAIN VOTES RIGHT",
     "Conservatives win the election, Vox surges, and Sanchez concedes defeat."),
    ("2", "RED SEA STRIKES",
     "Saudi-led coalition hits Houthis at Ras Isa. Pakistan sends troops to aid Saudi Arabia."),
    ("3", "IRAN ACCUSED",
     "Iran is accused of using Starlink to attack United States forces in the region."),
    ("4", "SWITZERLAND VOTES",
     "Voters back relaxing the limits on weapons exports from Switzerland."),
    ("5", "KAMCHATKA QUAKE",
     "A magnitude 6.2 earthquake strikes off Kamchatka in the Russian Far East."),
    ("6", "MIKE LOVE DIES",
     "Beach Boys singer Mike Love dies at the age of 85."),
    ("7", "US BANK SEIZED",
     "United Fidelity Bank is taken over, the largest United States bank failure since 2024."),
]


def make_canvas():
    data = bytearray(W * H * 3)
    for i in range(0, len(data), 3):
        data[i] = 255
        data[i + 1] = 255
        data[i + 2] = 255
    return data


def fill_rect(px, x, y, w, h, colour):
    r, g, b = colour
    for yy in range(y, y + h):
        if yy < 0 or yy >= H:
            continue
        base = (yy * W + x) * 3
        for xx in range(w):
            pos = base + xx * 3
            if 0 <= x + xx < W:
                px[pos] = r
                px[pos + 1] = g
                px[pos + 2] = b


def draw_char(px, x, y, ch, scale, colour):
    glyph = FONT.get(ch.upper(), FONT[" "])
    for row in range(7):
        line = glyph[row]
        for col in range(5):
            if line[col] == "#":
                fill_rect(px, x + col * scale, y + row * scale, scale, scale, colour)


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def draw_text(px, x, y, text, scale, colour):
    cx = x
    for ch in text:
        draw_char(px, cx, y, ch, scale, colour)
        cx += 6 * scale


def wrap(text, max_width, scale):
    words = text.split(" ")
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if text_width(trial, scale) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def chunk(data, name):
    out = struct.pack(">I", len(data)) + name + data
    out += struct.pack(">I", zlib.crc32(name + data) & 0xFFFFFFFF)
    return out


def write_png(px, path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        start = y * W * 3
        raw.extend(px[start:start + W * 3])
    body = b"\x89PNG\r\n\x1a\n"
    body += chunk(struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0), b"IHDR")
    body += chunk(zlib.compress(bytes(raw), 9), b"IDAT")
    body += chunk(b"", b"IEND")
    Path(path).write_bytes(body)


def main():
    px = make_canvas()
    fill_rect(px, 0, 0, W, 150, NAVY)
    draw_text(px, 40, 28, "WORLD NEWS", 6, WHITE)
    draw_text(px, 40, 96, "SUNDAY 29 NOVEMBER 2026", 4, WHITE)
    y = 150
    for number, headline, body in STORIES:
        block_h = 118
        if int(number) % 2 == 0:
            fill_rect(px, 0, y, W, block_h, GREY)
        fill_rect(px, 40, y + 22, 52, 52, RED)
        draw_text(px, 52, y + 30, number, 5, WHITE)
        draw_text(px, 120, y + 18, headline, 4, BLACK)
        lines = wrap(body, 860, 3)
        line_y = y + 58
        for line in lines[:2]:
            draw_text(px, 120, line_y, line.upper(), 3, DARKGREY)
            line_y += 28
        y += block_h
    fill_rect(px, 0, 976, W, 48, NAVY)
    draw_text(px, 40, 990, "SEVEN STORIES FROM 29 NOVEMBER 2026", 3, WHITE)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    write_png(px, out_dir / "entry.png")


if __name__ == "__main__":
    main()
