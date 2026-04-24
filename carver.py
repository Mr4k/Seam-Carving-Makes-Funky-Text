#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "opencv-python",
#     "numpy",
#     "numba",
#     "tqdm",
# ]
# ///
"""Content-aware image resizing via seam carving."""
import argparse
import cv2
import numpy as np
from numba import njit
from tqdm import tqdm


def energy_map(gray):
    dx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    dy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    return np.abs(dx) + np.abs(dy)


@njit(cache=True)
def find_vertical_seam(energy):
    """DP for the lowest-energy top-to-bottom seam."""
    h, w = energy.shape
    M = energy.copy()
    back = np.zeros((h, w), dtype=np.int32)

    for i in range(1, h):
        for j in range(w):
            k = j
            v = M[i - 1, j]
            if j > 0 and M[i - 1, j - 1] < v:
                v = M[i - 1, j - 1]
                k = j - 1
            if j < w - 1 and M[i - 1, j + 1] < v:
                v = M[i - 1, j + 1]
                k = j + 1
            back[i, j] = k
            M[i, j] += v

    seam = np.empty(h, dtype=np.int32)
    j_min = 0
    v_min = M[h - 1, 0]
    for j in range(1, w):
        if M[h - 1, j] < v_min:
            v_min = M[h - 1, j]
            j_min = j
    seam[h - 1] = j_min
    for i in range(h - 2, -1, -1):
        seam[i] = back[i + 1, seam[i + 1]]
    return seam


def remove_seam(arr, seam):
    h, w = arr.shape[:2]
    cols = np.arange(w - 1)[None, :]
    idx = cols + (cols >= seam[:, None]).astype(np.int32)
    if arr.ndim == 3:
        return np.take_along_axis(arr, idx[:, :, None], axis=1)
    return np.take_along_axis(arr, idx, axis=1)


def carve(img, n, desc):
    for _ in tqdm(range(n), desc=desc, unit="seam"):
        gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY).astype(np.float32)
        seam = find_vertical_seam(energy_map(gray))
        img = remove_seam(img, seam)
    return img


def main():
    p = argparse.ArgumentParser(description="Resize an image via seam carving (shrink only).")
    p.add_argument("input", help="input image path")
    p.add_argument("output", help="output image path")
    p.add_argument("-W", "--width", type=int, help="target width")
    p.add_argument("-H", "--height", type=int, help="target height")
    args = p.parse_args()

    bgr = cv2.imread(args.input)
    if bgr is None:
        raise SystemExit(f"could not read {args.input}")
    img = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)

    h, w = img.shape[:2]
    tw, th = args.width or w, args.height or h
    if tw > w or th > h:
        raise SystemExit("enlarging not supported; use --width/--height <= original")

    if tw < w:
        img = carve(img, w - tw, "cols")
    if th < h:
        img = np.rot90(img, 1)
        img = carve(img, h - th, "rows")
        img = np.rot90(img, -1)

    cv2.imwrite(args.output, cv2.cvtColor(img, cv2.COLOR_RGB2BGR))
    print(f"saved {args.output} ({img.shape[1]}x{img.shape[0]})")


if __name__ == "__main__":
    main()
