from itertools import combinations, product
import random
import unittest

from ordered_option_programs import Audit, audit, greedy, make_layers


def exact_for_request(layers, request):
    paths = (
        values
        for values in product(*(layer[j] for layer, j in zip(layers, request)))
        if all(a < b for a, b in zip(values, values[1:]))
    )
    return min(paths, default=None)


class TestOrderedOptionPrograms(unittest.TestCase):
    def check_against_direct(self, layers):
        result = audit(layers)
        exact = {
            req: exact_for_request(layers, req)
            for req in product(*(range(len(layer)) for layer in layers))
        }
        self.assertEqual(result.feasible, all(path is not None for path in exact.values()))
        for req, path in exact.items():
            self.assertEqual(greedy(layers, req), path)
        if result.feasible:
            self.assertEqual(exact[result.requests], result.values)
            for k, val in enumerate(result.values):
                self.assertEqual(val, max(path[k] for path in exact.values()))
        else:
            self.assertIsNone(greedy(layers, result.requests))
            self.assertEqual(greedy(layers, result.requests[:-1]), result.values)
            self.assertEqual(result.failed_at, len(result.requests) - 1)

    def test_all_two_layer_choice_systems(self):
        rows = tuple(x for k in range(4) for x in combinations(range(-1, 2), k))
        for flat in product(rows, repeat=4):
            self.check_against_direct((flat[:2], flat[2:]))

    def test_random_heterogeneous_programs(self):
        rng = random.Random(125739)
        for _ in range(1024):
            layers = make_layers(
                [[rng.choices(range(-5, 7), k=rng.randrange(5))
                  for _ in range(rng.randrange(1, 4))]
                 for _ in range(rng.randrange(6))]
            )
            self.check_against_direct(layers)

    def test_failure_prefix(self):
        layers = make_layers([[[1, 4], [2]], [[2, 3], [2]]])
        self.assertEqual(audit(layers), Audit((1, 1), (2,), 1))

    def test_exact_large_integers(self):
        huge = 2**500
        layers = make_layers([[[-huge, -huge], [-huge + 1]], [[0], [huge]]])
        self.assertEqual(audit(layers), Audit((1, 1), (-huge + 1, huge), None))

    def test_normalize_and_reject_invalid_indices(self):
        self.assertEqual(make_layers([[[10, 5, 10], []]]), (((5, 10), ()),))
        with self.assertRaises(ValueError):
            make_layers([[]])
        with self.assertRaises(ValueError):
            greedy((((),),), (-1,))
        with self.assertRaises(ValueError):
            greedy((), (0,))
        with self.assertRaises(ValueError):
            audit((((),), ()))
        with self.assertRaises(ValueError):
            greedy((((),), ((0,),)), (0, 1))


if __name__ == "__main__":
    unittest.main()
