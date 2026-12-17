"""Audit all one-choice-per-layer requests for a strictly increasing solution."""

from bisect import bisect_right
from dataclasses import dataclass
from typing import Iterable, Sequence

Options = Sequence[Sequence[Sequence[int]]]


@dataclass(frozen=True)
class Audit:
    """A worst request prefix, the greedy values, and optional first failure."""

    requests: tuple[int, ...]
    values: tuple[int, ...]
    failed_at: int | None

    @property
    def feasible(self) -> bool:
        """Whether every full request program has a solution."""
        return self.failed_at is None


def make_layers(data: Iterable[Iterable[Iterable[int]]]) -> Options:
    """Sort and deduplicate each choice, refusing layers with no choices.

    An empty candidate list for an individual choice is legitimate. A layer
    without any choices is not: it would make the universal claim vacuous.
    """
    layers = tuple(tuple(tuple(sorted(set(row))) for row in layer) for layer in data)
    if any(not layer for layer in layers):
        raise ValueError("every layer must supply at least one choice")
    return layers


def _next(row: Sequence[int], last: int | None) -> int | None:
    index = 0 if last is None else bisect_right(row, last)
    return None if index == len(row) else row[index]


def greedy(layers: Options, requests: Sequence[int]) -> tuple[int, ...] | None:
    """Find the componentwise least solution of an explicit request prefix.

    Candidate rows must be sorted with no duplicates (use `make_layers`).
    Return None precisely when the prefix has no increasing solution.
    """
    if len(requests) > len(layers):
        raise ValueError("request is longer than the input")
    if any(not 0 <= index < len(layer) for layer, index in zip(layers, requests)):
        raise ValueError("choice index outside its layer")
    values: list[int] = []
    last: int | None = None
    for layer, index in zip(layers, requests):
        last = _next(layer[index], last)
        if last is None:
            return None
        values.append(last)
    return tuple(values)


def audit(layers: Options) -> Audit:
    """Find a deterministic worst request program, or its first failure.

    Candidate rows must be sorted with no duplicates (use `make_layers`).
    The first choice wins ties. Per layer, compare each choice's least
    feasible value extension; the maximum is the next worst threshold.
    """
    if any(not layer for layer in layers):
        raise ValueError("every layer must supply at least one choice")
    requests: list[int] = []
    values: list[int] = []
    last: int | None = None
    for i, layer in enumerate(layers):
        maximum: int | None = None
        choice = 0
        for j, row in enumerate(layer):
            x = _next(row, last)
            if x is None:
                return Audit(tuple(requests + [j]), tuple(values), i)
            if maximum is None or x > maximum:
                maximum = x
                choice = j
        assert maximum is not None
        requests.append(choice)
        values.append(maximum)
        last = maximum
    return Audit(tuple(requests), tuple(values), None)
