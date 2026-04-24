# Seam Carving

> This is a textbook seam carving implementation written by AI for speed of prototyping. It's quite slow — the default example takes about 30 minutes on an M1 Mac.

Content-aware image resizing via [seam carving](https://en.wikipedia.org/wiki/Seam_carving).

## Background

I was trying to shrink grocery store photos to save on API tokens while preserving readable text. Naive downsizing blurred everything, so I tried something out of left field — seam carving to remove the "boring parts" while keeping the high-information areas. The input was a 4284x5712 iPhone photo and the output was 952x1269.

The results aren't exactly practical, but the text is surprisingly well preserved and the failures look pretty trippy. Tried a silly optimization idea, accidentally made an art project.

[Original reddit post](https://www.reddit.com/r/computervision/comments/1su3q22/tried_to_use_seam_carving_to_try_to_preserve/)

## Usage

Requires [uv](https://docs.astral.sh/uv/):

```bash
uv run carver.py example.jpg output.jpg --width 952 --height 1269
```

Options: `-W/--width` and `-H/--height` set target dimensions (shrink only).
