"""Emit Stockfish evidence for the player's decisions in one completed PGN."""
import argparse
import json
import shutil
from pathlib import Path

import chess.engine
import chess.pgn


def describe_line(board, info, color):
    score = info["score"].pov(color)
    return {
        "centipawns": score.score(),
        "mate": score.mate(),
        "line": board.variation_san(info["pv"][:6]),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pgn", type=Path)
    parser.add_argument("--engine", default=shutil.which("stockfish"))
    parser.add_argument("--player", default="Pawn2Purpose")
    parser.add_argument("--depth", type=int, default=14)
    parser.add_argument("--move", type=int, help="Only analyze this full move number")
    args = parser.parse_args()
    if not args.engine:
        parser.error("Stockfish is required. Set --engine to its executable path.")
    if args.depth < 1:
        parser.error("--depth must be positive.")

    with args.pgn.open(encoding="utf-8-sig") as source:
        game = chess.pgn.read_game(source)
        if not game or game.errors or chess.pgn.read_game(source) is not None:
            parser.error("Expected a valid PGN containing exactly one game.")
    if game.headers["Result"] not in {"1-0", "0-1", "1/2-1/2"}:
        parser.error("Expected a completed game.")

    colors = [
        color for color, header in [(chess.WHITE, "White"), (chess.BLACK, "Black")]
        if game.headers[header].casefold() == args.player.casefold()
    ]
    if len(colors) != 1:
        parser.error("The player must match exactly one PGN player header.")
    color = colors[0]
    decisions = []
    limit = chess.engine.Limit(depth=args.depth)
    with chess.engine.SimpleEngine.popen_uci(args.engine) as engine:
        for node in game.mainline():
            board = node.parent.board()
            if board.turn != color:
                continue
            if args.move is not None and board.fullmove_number != args.move:
                continue
            best = engine.analyse(board, limit)
            played = best
            if best["pv"][0] != node.move:
                played = engine.analyse(board, limit, root_moves=[node.move])
            decisions.append({
                "move_number": board.fullmove_number,
                "fen": board.fen(),
                "played_move": board.san(node.move),
                "clock_after_move_seconds": node.clock(),
                "best": describe_line(board, best, color),
                "played": describe_line(board, played, color),
            })
        engine_name = engine.id.get("name", args.engine)
    if not decisions:
        parser.error("No player decisions match the requested game and move.")
    print(json.dumps({
        "headers": dict(game.headers),
        "player_color": chess.COLOR_NAMES[color],
        "engine": engine_name,
        "depth": args.depth,
        "decisions": decisions,
    }, indent=2))


if __name__ == "__main__":
    main()
