# ============================================================
# eco_env.py — Main 10×10 + Winner 5×5 Eco Environments
# ============================================================

import random


class EcoEnvironment:
    """
    WS2 Eco-Rescue Environment
    --------------------------
    This class supports BOTH:
      • 10×10 main cleanup room
      • 5×5 winner room

    Tiles:
      'C' = polluted (🟥)
      'P' = clean     (🟩)
    """

    def __init__(self, size=10, pollution_rate=0.45):
        """
        Creates a grid of size × size with random pollution.
        If size=10 → main room
        If size=5  → winner room
        """
        self.size = size
        self.pollution_rate = pollution_rate
        self.grid = self._generate_grid()

    # --------------------------------------------------------
    # Generate grid
    # --------------------------------------------------------
    def _generate_grid(self):
        grid = []
        for _ in range(self.size):
            row = []
            for _ in range(self.size):
                if random.random() < self.pollution_rate:
                    row.append("C")   # polluted
                else:
                    row.append("P")   # clean
            grid.append(row)
        return grid

    # --------------------------------------------------------
    # Return polluted cells as list of {"x": x, "y": y}
    # --------------------------------------------------------
    def get_polluted_areas(self):
        polluted = []
        for y in range(self.size):
            for x in range(self.size):
                if self.grid[y][x] == "C":   # polluted
                    polluted.append({"x": x, "y": y})
        return polluted

    # --------------------------------------------------------
    # Convert grid to emojis (used by LLM + animation)
    # --------------------------------------------------------
    def grid_as_emojis(self):
        emoji_map = {
            "C": "🟥",
            "P": "🟩",
        }
        return [
            [emoji_map[cell] for cell in row]
            for row in self.grid
        ]

    # --------------------------------------------------------
    # Text printing (for terminal scout panel)
    # --------------------------------------------------------
    def display(self):
        print(f"\n{self.size}×{self.size} Eco grid (🟥 = polluted, 🟩 = clean)\n")
        for row in self.grid_as_emojis():
            print(" ".join(row))
        print()
