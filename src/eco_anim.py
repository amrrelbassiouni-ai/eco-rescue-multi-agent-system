# ============================================================
# eco_anim.py — Cleanup animations (Worksheet 2)
# ============================================================

import os
from PIL import Image, ImageDraw

# ============================================================
# FIX: Save ALL GIFs into the OUTER outputs/ folder
# ============================================================
OUTPUT_DIR = "outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)


# ============================================================
# Draw a single animation frame
# ============================================================
def _draw_grid_frame(grid, agent_positions, cleaned, cell_size=40):
    """
    Draw one frame of the animation.

    grid = 2D list of emojis ("🟥", "🟩")
    agent_positions = {"A": (x, y) or None, "B": (x, y) or None}
    cleaned = set of coordinates that are already cleaned
    """
    size = len(grid)
    img = Image.new("RGB", (size * cell_size, size * cell_size), "white")
    draw = ImageDraw.Draw(img)

    for y in range(size):
        for x in range(size):
            px = x * cell_size
            py = y * cell_size

            cell = grid[y][x]

            # Polluted
            if cell == "🟥":
                color = (230, 60, 60)
            else:
                color = (160, 230, 160)

            # Cleaned by a drone (blueish)
            if (x, y) in cleaned:
                color = (140, 180, 240)

            draw.rectangle(
                [px, py, px + cell_size, py + cell_size],
                fill=color,
                outline="black"
            )

    # Agent A (blue circle)
    pos_A = agent_positions.get("A")
    if pos_A:
        ax, ay = pos_A
        draw.ellipse(
            [
                ax * cell_size + 6,
                ay * cell_size + 6,
                ax * cell_size + cell_size - 6,
                ay * cell_size + cell_size - 6,
            ],
            fill=(0, 70, 200),
        )

    # Agent B (orange square)
    pos_B = agent_positions.get("B")
    if pos_B:
        bx, by = pos_B
        draw.rectangle(
            [
                bx * cell_size + 8,
                by * cell_size + 8,
                bx * cell_size + cell_size - 8,
                by * cell_size + cell_size - 8,
            ],
            fill=(230, 140, 40),
        )

    return img


# ============================================================
# Manhattan stepping
# ============================================================
def _manhattan_path(start, goal):
    x, y = start
    gx, gy = goal
    path = []

    while (x, y) != (gx, gy):
        if x < gx:
            x += 1
        elif x > gx:
            x -= 1
        elif y < gy:
            y += 1
        elif y > gy:
            y -= 1
        path.append((x, y))

    return path


# ============================================================
# Build full path from cleanup order
# ============================================================
def _build_path_from_order(cleanup_order, start=None):
    if not cleanup_order:
        return []

    coords = [item["coord"] for item in cleanup_order]
    path = []

    if start is None:
        # Appear at first target
        current = coords[0]
        path.append(current)
        targets = coords[1:]
    else:
        current = start
        targets = coords

    for t in targets:
        segment = _manhattan_path(current, t)
        path.extend(segment)
        current = t

    return path


# ============================================================
# Single-agent GIF
# ============================================================
def generate_cleanup_gif(grid, cleanup_order, filename="eco_winner_room.gif"):
    if not cleanup_order:
        return None

    frames = []
    cleaned = set()

    path = _build_path_from_order(cleanup_order)

    for (x, y) in path:
        if grid[y][x] == "🟥":
            cleaned.add((x, y))
        frame = _draw_grid_frame(grid, {"A": (x, y), "B": None}, cleaned)
        frames.append(frame)

    out = os.path.join(OUTPUT_DIR, filename)
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=300, loop=0)
    return out


# ============================================================
# Dual-agent GIF
# ============================================================
def generate_combined_cleanup_gif(
    grid,
    cleanup_order_A,
    cleanup_order_B,
    filename="eco_cleaners_combined.gif",
    start_A=(0, 0),
    start_B=(9, 0),
):
    if not cleanup_order_A and not cleanup_order_B:
        return None

    path_A = _build_path_from_order(cleanup_order_A, start=start_A) if cleanup_order_A else []
    path_B = _build_path_from_order(cleanup_order_B, start=start_B) if cleanup_order_B else []

    frames = []
    cleaned = set()

    max_len = max(len(path_A), len(path_B))
    pos_A = start_A if path_A else None
    pos_B = start_B if path_B else None

    for i in range(max_len):
        if i < len(path_A):
            pos_A = path_A[i]
            if grid[pos_A[1]][pos_A[0]] == "🟥":
                cleaned.add(pos_A)

        if i < len(path_B):
            pos_B = path_B[i]
            if grid[pos_B[1]][pos_B[0]] == "🟥":
                cleaned.add(pos_B)

        frame = _draw_grid_frame(grid, {"A": pos_A, "B": pos_B}, cleaned)
        frames.append(frame)

    out = os.path.join(OUTPUT_DIR, filename)
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=300, loop=0)
    return out
