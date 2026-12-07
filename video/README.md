# Narrated chess replays

Ask **“Review my latest chess upload with a video.”** The video covers the turning points from the written review, using a board from your side, highlighted moves, plain-English narration, and captions. It ends with the same habit for your next five rapid games.

The storyboard next to the review records the starting move number and side, the legal SAN sequence to show, and the narration. Each scene shows the board after the sequence, with the last move highlighted. Break a sequence across scenes to show intermediate positions. Omit the line to hold the starting position. The renderer verifies move legality from the source PGN. Use the engine-backed review to verify the coaching claims before rendering.

## Render locally

Use Python with Pillow and python-chess, DejaVu Sans fonts, and an FFmpeg build with libflite and libx264.

```sh
python -m pip install Pillow python-chess==1.999
python video/render.py 1 reviews/188730229658.video.json replay.mp4
```

The output is a standard MP4 with offline synthetic narration. In a compatible Codex session, the agent can render and deliver the MP4 directly. Store the storyboard beside each review so the same replay can be rendered again.
