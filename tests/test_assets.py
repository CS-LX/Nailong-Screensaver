"""Validate the data layout consumed by the vertex shader."""
import math
import struct
import unittest
from pathlib import Path

import pygame

ASSETS = Path(__file__).resolve().parents[1] / "assets"


class Assets(unittest.TestCase):
    def test_mesh(self):
        raw = (ASSETS / "mesh.bin").read_bytes()
        self.assertEqual(len(raw), 36001 * 3 * 40)
        vertices = set()
        for row in struct.iter_unpack("<10f", raw):
            self.assertTrue(all(map(math.isfinite, row)))
            vertices.add(row[:3])
            self.assertAlmostEqual(sum(x*x for x in row[3:6]), 1, places=4)
            self.assertTrue(all(0 <= x <= 1 for x in row[6:]))
        self.assertEqual(len(vertices), 18007)
        self.assertAlmostEqual(min(p[2] for p in vertices), 0)
        self.assertAlmostEqual(max(p[2] for p in vertices), 2)

    def test_textures(self):
        for name, size in [("bake.png", 768), ("Color.jpg", 2048), ("Normal.jpg", 2048)]:
            image = pygame.image.load(str(ASSETS / name))
            self.assertEqual(image.get_size(), (size, size))


if __name__ == "__main__":
    unittest.main()
