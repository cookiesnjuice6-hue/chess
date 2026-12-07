"""Render a PGN-based coaching replay with Python, Pillow, and FFmpeg (libflite)."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
import textwrap

import chess
import chess.pgn
from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1280, 720
SQUARE = 76
LEFT, TOP = 55, 56
MOVES = {"white": chess.WHITE, "black": chess.BLACK}


def font(size, bold=False):
    return ImageFont.truetype("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", size)


def center(square, orientation):
    file, rank = chess.square_file(square), chess.square_rank(square)
    col, row = (file, 7 - rank) if orientation else (7 - file, rank)
    return LEFT + (col + .5) * SQUARE, TOP + (row + .5) * SQUARE


def card(scene, board, orientation, source, destination, number, total, path):
    img = Image.new("RGB", (WIDTH, HEIGHT), "#111b25")
    draw = ImageDraw.Draw(img)
    for square in chess.SQUARES:
        x, y = center(square, orientation)
        light = (chess.square_file(square) + chess.square_rank(square)) % 2
        draw.rectangle((x-38, y-38, x+37, y+37), fill="#e9dcc3" if light else "#79948b")
    if source is not None:
        x, y = center(source, orientation)
        end_x, end_y = center(destination, orientation)
        draw.line((x, y, end_x, end_y), fill="#dc873a", width=12)
        draw.ellipse((x-10, y-10, x+10, y+10), fill="#dc873a")
        draw.ellipse((end_x-26, end_y-26, end_x+26, end_y+26), outline="#dc873a", width=5)
    for square, piece in board.piece_map().items():
        x, y = center(square, orientation)
        # Use the solid symbols with contrasting outlines for both colors.
        glyph = chess.Piece(piece.piece_type, chess.BLACK).unicode_symbol()
        fill, stroke = ("#fff4dc", "#263740") if piece.color else ("#263740", "#eee3ca")
        draw.text((x, y), glyph, font=font(61), anchor="mm", fill=fill,
                  stroke_width=2, stroke_fill=stroke)
    for index in range(8):
        file = index if orientation else 7-index
        rank = 8-index if orientation else index+1
        draw.text((LEFT+(index+.5)*SQUARE, 687), chr(97+file), anchor="mm",
                  font=font(16), fill="#b9ccc6")
        draw.text((34, TOP+(index+.5)*SQUARE), str(rank), anchor="mm",
                  font=font(16), fill="#b9ccc6")
    x = 714
    draw.text((x, 70), scene["label"].upper(), font=font(21, True), fill="#9ad9c1")
    y = 122
    for line in textwrap.wrap(scene["title"], width=20):
        draw.text((x, y), line, font=font(43, True), fill="#fff4dc")
        y += 54
    y = max(y+25, 293)
    for line in textwrap.wrap(scene["say"], width=35):
        draw.text((x, y), line, font=font(26), fill="#e4eae8")
        y += 37
    draw.rectangle((x, 633, 1220, 638), fill="#32434b")
    draw.rectangle((x, 633, x+506*number/total, 638), fill="#9ad9c1")
    draw.text((x, 651), f"{number} / {total}", font=font(17), fill="#b9ccc6")
    img.save(path)


def ffmpeg(*args, cwd):
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args],
                   cwd=cwd, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pgn", type=Path)
    parser.add_argument("story", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    story = json.loads(args.story.read_text(encoding="utf-8"))
    with args.pgn.open(encoding="utf-8-sig") as source:
        game = chess.pgn.read_game(source)
        if not game or game.errors or chess.pgn.read_game(source) is not None:
            parser.error("Expected a valid PGN containing exactly one game.")
    orientation = MOVES[story["orientation"]]
    positions = {
        (node.parent.board().fullmove_number, node.parent.board().turn): node.parent.board()
        for node in game.mainline()
    }
    output = args.output.resolve()
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        playlist = []
        for index, scene in enumerate(story["scenes"], start=1):
            board = positions[(scene["move"], MOVES[scene.get("side", story["orientation"])])].copy()
            moved = None
            for san in scene.get("line", []):
                moved = board.push_san(san)
            card(scene, board, orientation, moved.from_square if moved else None,
                 moved.to_square if moved else None, index, len(story["scenes"]),
                 work / "card.png")
            (work / "narration.txt").write_text(scene["say"], encoding="utf-8")
            name = f"scene-{index}.mp4"
            ffmpeg("-loop", "1", "-framerate", "24", "-i", "card.png",
                   "-f", "lavfi", "-i", "flite=textfile=narration.txt:voice=slt",
                   "-af", "apad=pad_dur=1.1", "-shortest", "-c:v", "libx264",
                   "-tune", "stillimage", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                   "-c:a", "aac", "-ar", "48000", name, cwd=work)
            playlist.append(f"file '{name}'")
        (work / "scenes.txt").write_text("\n".join(playlist), encoding="utf-8")
        ffmpeg("-f", "concat", "-safe", "1", "-i", "scenes.txt",
               "-c", "copy", "-movflags", "+faststart", str(output), cwd=work)


if __name__ == "__main__":
    main()
