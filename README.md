# Chess coach

Upload one completed game per PGN under `games/` on `main`, then ask Codex **“Review my latest chess upload.”** Use the repo skill at `.agents/skills/chess-coach/SKILL.md`. The original game at `1` is supported. A dated filename helps browsing, and Git history determines upload order.

| Path | Purpose |
| --- | --- |
| `games/` | Raw PGNs for games you want to learn from. Keep the game link and clock comments if exported. |
| `reviews/` | One Markdown review per game ID, with verified positions, recurring themes, and a drill. |
| `progress.md` | Weekly Chess.com rapid rating checkpoints across all rated rapid games, including games you never upload. |

Stockfish verifies moves and tactics. The coach selects teachable positions, explains what to look for at the board, and turns one position into a retry. Start with one focus for your next five rapid games. After five reviewed uploads, use the recurring themes to choose the next focus. When reviewing a game, you can optionally tell the coach which moment frustrated you and what you were considering.

## Engine setup

Install Stockfish and put it on PATH, or supply its executable with `--engine`. Install the PGN parser in your Python environment with `python -m pip install python-chess==1.999`. From the repo root, run:

```sh
python analyze.py 1
```

Use the selected game path in place of `1` for later uploads. The command emits JSON for the coach and can run locally in a Codex checkout. The GitHub connector can read the PGNs and write reviews. Engine execution requires a runtime with Stockfish.

## Measure progress

Track Pawn2Purpose's rated Chess.com rapid games. Use roughly 900 as provisional until the first checkpoint. Log the date, rating, and count of rated rapid games since the previous checkpoint. Compare the median postgame rating from your first 20 rated rapid games with your latest 20 after at least 40 games, and use the same platform and rating pool throughout. Aim first for a 1,000 median, then 1,100 and 1,200. Review progress weekly. In the selected reviews, separately track recurring mistakes and whether you solved the retry unassisted.
