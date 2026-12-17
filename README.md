# Ordered option programs

Every layer presents one or more possible requests. Each request has a sorted
list of permitted integer values. After seeing which request was made, can
you always select a value strictly greater than the previous one?

```python
>>> from ordered_option_programs import audit, make_layers
>>> layers = make_layers([[[1, 4], [2]], [[2, 3], [2]]])
>>> result = audit(layers)
>>> result.feasible
False
>>> result.requests
(1, 1)
>>> result.values
(2,)
>>> result.failed_at
1

```

For a fixed request sequence, selecting the least successor at each step
dominates any other feasible path componentwise. To certify all programs at
once, take the largest of those least successors across the choices in
each layer. Least successors are monotone in the previous threshold, so the
largest threshold is attained by a single request prefix and bounds the
threshold for every other prefix. If a choice then has no successor, the
recorded prefix plus that choice is a concrete impossibility certificate.
An empty sequence of layers passes; an individual empty choice fails
whenever its layer is reached.

Candidate rows are normalized by `make_layers`. After preprocessing,
`audit` uses one binary search per visited row, an additive sum of
(O(\log(\text{row length}+1))) searches rather than a product over layer
choices. Arbitrary Python integers, including negative values, are exact.
`greedy` replays a supplied request or failure witness. No dependencies.

Run `python3 -m unittest` and `python3 -m doctest README.md`.
MIT license.
