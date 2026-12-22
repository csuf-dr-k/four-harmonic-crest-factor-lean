"""Validate the phase cover with exact rational arithmetic and emit Lean chunks."""

import argparse
from fractions import Fraction as F
from pathlib import Path

BOUND = F("2.039103")
LOCAL = tuple(
    map(
        F,
        (
            "-0.09237926",
            "-0.08237926",
            "-0.25931830",
            "-0.24931830",
            "0.17762326",
            "0.18762326",
        ),
    )
)
UNIT = (F(-1), F(1)) * 3


def chart(l, r):
    return (1 - l * r) / (1 + l * r), (l + r) / (1 + l * r)


def time_mode(z, flip, sign):
    c, s = chart(z, z)
    s2, c2 = 2 * c * s, c * c - s * s
    s3, c3 = c * s2 + s * c2, c * c2 - s * s2
    s4, c4 = 2 * c2 * s2, c2 * c2 - s2 * s2
    return sign * s, [
        (-sign * s2, -sign * c2),
        (-sign * c3, sign * s3),
        (flip * sign * s4, flip * sign * c4),
    ]


def mode_lower(a, b, lo, hi):
    assert 1 + lo * hi > 0
    return min(a * c + b * s for c, s in (chart(lo, lo), chart(lo, hi), chart(hi, hi)))


def children(box, axis):
    i = 2 * axis
    mid = (box[i] + box[i + 1]) / 2
    return box[: i + 1] + (mid,) + box[i + 2 :], box[:i] + (mid,) + box[i + 1 :]


def parse(rows, times, flip, box, axis):
    idx, sign = next(rows)
    if idx == -1:
        assert flip == -1 and all(
            LOCAL[j] <= box[j] <= box[j + 1] <= LOCAL[j + 1] for j in (0, 2, 4)
        )
        return ("Tree.localLeaf", 1)
    if idx >= 0:
        z = times[idx]
        value, modes = time_mode(z, flip, sign)
        lower = value + sum(
            mode_lower(*mode, *box[j : j + 2]) for j, mode in zip((0, 2, 4), modes)
        )
        assert lower > BOUND, (z, sign, box, lower - BOUND)
        return (f"(Tree.witness {rat(z)} {flag(sign == -1)})", 1)
    assert idx == -2
    low, high = children(box, axis)
    a = parse(rows, times, flip, low, (axis + 1) % 3)
    b = parse(rows, times, flip, high, (axis + 1) % 3)
    return ((a, b), a[1] + b[1])


def flag(b):
    return str(b).lower()


def rat(q):
    return (
        f"({q.numerator} / {q.denominator})"
        if q.denominator != 1
        else f"({q.numerator})"
    )


def boxlit(box):
    return " (⟨" + ", ".join(map(rat, box)) + "⟩ : Box) "


def format_tree(tree, indent):
    node = tree[0]
    pad = " " * indent
    if isinstance(node, str):
        return pad + node
    return (
        pad
        + "(Tree.split\n"
        + format_tree(node[0], indent + 2)
        + "\n"
        + format_tree(node[1], indent + 2)
        + ")"
    )


def emit(tree, flip, box, axis, budget, name):
    b = boxlit(box)
    if tree[1] <= budget:
        print(f"private def {name}Tree : Tree :=\n" + format_tree(tree, 2))
        print(
            f"""private theorem {name} : Exterior {flip} {b} :=
  check_sound {flip} {b} {axis} {name}Tree (by decide +kernel)
"""
        )
        return
    low, high = children(box, axis)
    emit(tree[0][0], flip, low, (axis + 1) % 3, budget, name + "L")
    emit(tree[0][1], flip, high, (axis + 1) % 3, budget, name + "R")
    print(
        f"""private theorem {name} : Exterior {flip} {b} := by
  have hl : left {b} {axis} = {boxlit(low)} := by decide +kernel
  have hr : right {b} {axis} = {boxlit(high)} := by decide +kernel
  exact exterior_split {flip} {b} {axis} (hl.symm ▸ {name}L) (hr.symm ▸ {name}R)
"""
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("--grid", type=int, default=192)
    parser.add_argument("--budget", type=int, default=72)
    parser.add_argument("--emit", action="store_true")
    args = parser.parse_args()
    g = args.grid
    times = list(map(F, ("0.14577093", "0.68287861", "4.67896281", "-1.08727513")))
    times += [F(k, g) for k in range(-g, g + 1)]
    times += [F(g, k) for k in range(1 - g, g) if k]
    rows = iter(
        tuple(map(int, line.split())) for line in args.input.read_text().splitlines()
    )
    if args.emit:
        print("namespace CFM.Four.PhaseCover\n\nset_option Elab.async false\n")
    for flip, name in [(-1, "negativeCover"), (1, "positiveCover")]:
        tree = parse(rows, times, flip, UNIT, 0)
        if args.emit:
            emit(tree, flag(flip == -1), UNIT, 0, args.budget, name)
        else:
            print(f"{flip:+}: {tree[1]} leaves checked with exact fractions")
    assert next(rows, None) is None
    if args.emit:
        print("end CFM.Four.PhaseCover")


if __name__ == "__main__":
    main()
