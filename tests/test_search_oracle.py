"""Check A* against an independent unit-cost shortest-path calculation."""

from collections import deque
from itertools import product
import unittest

from map_loader import parse_map
from pathfinding import find_path


def shortest_cost_by_breadth_first_search(rows):
    """Visit tiles by distance using only the raw fixture rows."""
    start = (0, 0)
    goal = (len(rows) - 1, len(rows[0]) - 1)
    pending = deque([(start, 0)])
    visited = {start}
    while pending:
        (row, column), cost = pending.popleft()
        if (row, column) == goal:
            return cost
        for neighbor in ((row - 1, column), (row + 1, column),
                         (row, column - 1), (row, column + 1)):
            next_row, next_column = neighbor
            if (0 <= next_row < len(rows) and 0 <= next_column < len(rows[0])
                    and rows[next_row][next_column] != "#" and neighbor not in visited):
                visited.add(neighbor)
                pending.append((neighbor, cost + 1))
    return None


class SearchOracleTests(unittest.TestCase):
    def test_all_wall_layouts_on_a_three_by_four_grid(self):
        # The open layout has several equally short paths. Other masks create
        # forced detours and disconnected goals with the same fixed endpoints.
        for interior in product(".#", repeat=10):
            cells = "S" + "".join(interior) + "E"
            rows = [cells[index:index + 4] for index in range(0, len(cells), 4)]
            with self.subTest(rows=rows):
                expected = shortest_cost_by_breadth_first_search(rows)
                result = find_path(parse_map("\n".join(rows)))
                if expected is None:
                    self.assertIsNone(result)
                    continue
                self.assertIsNotNone(result)
                path, cost = result
                self.assertEqual(cost, expected)
                self.assertEqual(len(path) - 1, cost)
                self.assertEqual(path[0], (0, 0))
                self.assertEqual(path[-1], (2, 3))
                for row, column in path:
                    self.assertTrue(0 <= row < 3 and 0 <= column < 4)
                    self.assertNotEqual(rows[row][column], "#")
                for (row, column), (next_row, next_column) in zip(path, path[1:]):
                    self.assertEqual(abs(next_row - row) + abs(next_column - column), 1)
