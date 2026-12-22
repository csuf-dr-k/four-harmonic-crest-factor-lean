# Adapted from CFM.Three (Apache-2.0) by Keaton Coletti and Pawel Kalczynski.
"""Exact rational pilot for a centered polynomial contraction certificate."""

import argparse

import sympy as sp

CENTER = (
    "-0.984845436586",
    "0.173434327733",
    "-0.477737588521",
    "-0.878502587654",
    "-0.935450305054",
    "-0.353458239081",
    "0.145770932393",
    "0.682878606323",
    "4.678962806879",
    "-1.087275132008",
    "2.039102530502",
)
SCALE = (
    "0.00002",
    "0.00002",
    "0.00002",
    "0.00003",
    "0.00003",
    "0.00003",
    "0.00003",
    "0.00004",
    "0.00008",
    "0.00004",
    "0.00002",
)
BOX = (
    ("-0.98486", "-0.98483"),
    ("0.17342", "0.17345"),
    ("-0.47775", "-0.47772"),
    ("-0.87852", "-0.87848"),
    ("-0.93547", "-0.93543"),
    ("-0.35348", "-0.35344"),
    ("0.14575", "0.14579"),
    ("0.68285", "0.68291"),
    ("4.67890", "4.67903"),
    ("-1.08730", "-1.08725"),
    ("2.03909", "2.03912"),
)
Y = sp.symbols("y0:11")


def polynomials():
    c2, s2, c3, s3, c4, s4, z1, z2, z3, z4, m = [
        sp.Rational(c) + sp.Rational(r) * y for c, r, y in zip(CENTER, SCALE, Y)
    ]
    equations = [c2**2 + s2**2 - 1, c3**2 + s3**2 - 1, c4**2 + s4**2 - 1]
    for z, sign in zip((z1, z2, z3, z4), (-1, 1, 1, -1)):
        d, u, v = 1 + z**2, 1 - z**2, 2 * z
        c_2, s_2 = u**2 - v**2, 2 * u * v
        c_3, s_3 = u**3 - 3 * u * v**2, 3 * u**2 * v - v**3
        c_4, s_4 = c_2**2 - s_2**2, 2 * c_2 * s_2
        q = (
            v * d**3
            + (c2 * s_2 + s2 * c_2) * d**2
            + (c3 * s_3 + s3 * c_3) * d
            + c4 * s_4
            + s4 * c_4
        )
        r = (
            u * d**3
            + 2 * (c2 * c_2 - s2 * s_2) * d**2
            + 3 * (c3 * c_3 - s3 * s_3) * d
            + 4 * (c4 * c_4 - s4 * s_4)
        )
        equations.extend((q - sign * m * d**4, r))
    return [sp.Poly(expr, *Y) for expr in equations]


def rational(q):
    n, d = map(int, sp.fraction(q))
    return str(n) if d == 1 else f"({n} / {d})"


def vector(xs):
    return "![" + ", ".join(xs) + "]"


def matrix(mat):
    return (
        "![\n  "
        + ",\n  ".join(
            vector(rational(mat[i, j]) for j in range(mat.cols))
            for i in range(mat.rows)
        )
        + "]"
    )


def emit(linear, inverse, remainder, only_first=False):
    """Print Lean data and exact identities, optionally for one elaboration pilot."""
    print("private def center : Vec :=")
    print("  " + vector(CENTER))
    print("private def scale : Vec :=")
    print("  " + vector(SCALE))
    print("private def point (x : Vec) : Vec := fun i => center i + scale i * x i")
    print("private def linear : Mat := " + matrix(linear))
    print("private def inverse : Mat := " + matrix(inverse))
    print("private def remainder : Fin 11 → Poly :=")
    rows = []
    for i, poly in enumerate(remainder):
        terms = []
        if not only_first or i == 7:
            for monomial, coef in poly.terms():
                factors = [
                    str(j) for j, power in enumerate(monomial) for _ in range(power)
                ]
                terms.append(f"({rational(coef)}, [{', '.join(factors)}])")
        rows.append("[" + ",\n    ".join(terms) + "]")
    print("  ![" + ",\n  ".join(rows) + "]")
    indices = (7,) if only_first else range(len(Y))
    for i in indices:
        print(
            f"""
private theorem expansion_{i} (x : Vec) :
    equations (point x) {i} = matApply linear x {i} + eval x (remainder {i}) := by
  norm_num [equations, point, center, scale, matApply, linear, remainder, eval,
    monomial, Fin.sum_univ_succ, Matrix.cons_val, Q, R, D, U, V, C₂, S₂, C₃, S₃, C₄, S₄]
  ring"""
        )
    if only_first:
        return
    print(
        """
private theorem expansion (x : Vec) :
    equations (point x) = matApply linear x + (fun i => eval x (remainder i)) := by
  funext i
  fin_cases i"""
    )
    for i in indices:
        print(f"  · exact expansion_{i} x")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--emit", action="store_true")
    parser.add_argument("--pilot-row", action="store_true")
    args = parser.parse_args()
    polys = polynomials()
    linear = sp.Matrix([[poly.coeff_monomial(y) for y in Y] for poly in polys])
    inverse = linear.inv()
    remainder = [
        p - sp.Poly(sum(p.coeff_monomial(y) * y for y in Y), *Y) for p in polys
    ]
    update = [
        sum((-inverse[i, j] * remainder[j] for j in range(len(Y))), sp.Poly(0, *Y))
        for i in range(len(Y))
    ]
    rows = [
        sum(abs(coef) * sum(monomial) for monomial, coef in p.terms()) for p in update
    ]
    residual = max(abs(p.coeff_monomial(1)) for p in update)
    if args.emit or args.pilot_row:
        emit(linear, inverse, remainder, only_first=args.pilot_row)
        return
    print("preconditioned monomials per row:", [len(p.terms()) for p in update])
    print("contraction bounds (decimal display):", [float(v) for v in rows])
    print("center residual bound (decimal display):", float(residual))
    radius = sp.Rational(1, 1000000)
    for c, s, (l, u) in zip(CENTER, SCALE, BOX):
        c, s, l, u = map(sp.Rational, (c, s, l, u))
        assert c - s <= l < c - radius * s < c + radius * s < u <= c + s
    separate = inverse.applyfunc(abs) * sp.Matrix(
        [sum(abs(c) * sum(m) for m, c in p.terms()) for p in remainder]
    )
    print("separate weight bound (decimal display):", float(max(separate)))
    assert max(separate) < sp.Rational(3, 4)
    assert max(rows) < sp.Rational(3, 4)
    assert residual < radius / 4
    assert inverse * linear == sp.eye(len(Y))
    print("monomials per row:", [len(p.terms()) for p in polys])
    print("Exact assertions passed. Lean verification pending.")


if __name__ == "__main__":
    main()
