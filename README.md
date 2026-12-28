# Exact Crest-Factor Minimization for Four Equal-Amplitude Harmonics in Lean

| Quantity | Exact value | Decimal approximation |
| --- | --- | ---: |
| Minimum absolute peak | $K_4=m_\star/\sqrt{8}$ | 0.7209316134 |
| Minimum conventional crest factor | $2m_\star/\sqrt{8}$ | 1.441863227 |
| Unscaled contact height | $m_\star$ | 2.0391025305 |
| RMS for every phase choice | $1/2$ | 0.5 |

Case A uses the first four consecutive sine harmonics starting at the fundamental,
with equal amplitudes and no DC term.

The minimum is taken over all real phase quadruples of the first four sine harmonics, each with amplitude $1/\sqrt{8}$. The peak is the maximum magnitude over the closed unit period. The waveform RMS is $1/2$ for every phase choice, so its conventional crest factor is twice the absolute peak. These quantities are dimensionless for the stated amplitude normalization.

The algebraic number $m_\star$ is the final coordinate of the unique tuple
$(c_2,s_2,c_3,s_3,c_4,s_4,z_1,z_2,z_3,z_4,m)$ in the open box below satisfying eleven equations. Set $D=1+z^2$, $U=1-z^2$, $V=2z$, $C_0=1$, and $S_0=0$. For $j=1,2,3,4$, let $C_j=UC_{j-1}-VS_{j-1}$ and $S_j=VC_{j-1}+US_{j-1}$. With $(c_1,s_1)=(1,0)$, define $Q(z)=\sum_{j=1}^4(c_j S_j+s_j C_j)D^{4-j}$ and $R(z)=\sum_{j=1}^4 j(c_j C_j-s_j S_j)D^{4-j}$. The equations are $c_j^2+s_j^2=1$ for $j=2,3,4$, $R(z_i)=0$ for $i=1,2,3,4$, and $(Q(z_i)/D(z_i)^4)_{i=1}^4=(-m,m,m,-m)$.

| Coordinate | Lower endpoint | Upper endpoint |
| --- | ---: | ---: |
| $c_2$ | −0.98486 | −0.98483 |
| $s_2$ | 0.17342 | 0.17345 |
| $c_3$ | −0.47775 | −0.47772 |
| $s_3$ | −0.87852 | −0.87848 |
| $c_4$ | −0.93547 | −0.93543 |
| $s_4$ | −0.35348 | −0.35344 |
| $z_1$ | 0.14575 | 0.14579 |
| $z_2$ | 0.68285 | 0.68291 |
| $z_3$ | 4.67890 | 4.67903 |
| $z_4$ | −1.08730 | −1.08725 |
| $m$ | 2.03909 | 2.03912 |

All endpoints are exact rationals. For phases $(\phi_1,\phi_2,\phi_3,\phi_4)$ in radians, set $(\alpha,\beta,\gamma)=(\phi_2-2\phi_1,\phi_3-3\phi_1,\phi_4-4\phi_1)$. The phases attain the minimum exactly when
$(\cos\alpha,\sin\alpha,\cos\beta,\sin\beta,\cos\gamma,\sin\gamma)
=(\varepsilon c_2,\varepsilon\eta s_2,c_3,\eta s_3,\varepsilon c_4,\varepsilon\eta s_4)$
at the unique boxed root, with $\varepsilon,\eta\in\{-1,1\}$.

Proof first verified in Lean at `2026-12-22T17:28:05+00:00` (UTC). The original proof snapshot is tagged `proof-v1` at commit `7ed3b3e8d4dc5e86f17b7164327f8868308ce3cd`.

## Lean result

```lean
CFM.Four.caseA : ∃ q,
  CFM.Four.Contact.InBox q ∧
    CFM.Four.Contact.equations q = 0 ∧
      (∀ (r : CFM.Four.Contact.Vec), CFM.Four.Contact.InBox r ∧ CFM.Four.Contact.equations r = 0 → r = q) ∧
        CFM.Four.Feasible (q 0) (q 1) (q 2) (q 3) (q 4) (q 5) (q 10) ∧
          CFM.Four.optimalPeak = q 10 / √8 ∧
            (∃ a b c d, CFM.Four.peak a b c d = q 10 / √8) ∧
              ∀ (a b c d : ℝ),
                (∃ t ∈ Set.Icc 0 1, |CFM.Four.unitWave a b c d t| = CFM.Four.peak a b c d) ∧
                  q 10 / √8 ≤ CFM.Four.peak a b c d ∧
                    (CFM.Four.peak a b c d = q 10 / √8 ↔
                        CFM.Four.Orbit q (Real.cos (b - 2 * a)) (Real.sin (b - 2 * a)) (Real.cos (c - 3 * a))
                          (Real.sin (c - 3 * a)) (Real.cos (d - 4 * a)) (Real.sin (d - 4 * a))) ∧
                      CFM.Four.rms a b c d = 1 / 2 ∧ CFM.Four.crestFactor a b c d = 2 * CFM.Four.peak a b c d
```

Transitive axioms: Classical.choice, Quot.sound, propext.

The exact source and dependency pins are listed in `SHA256SUMS` and `lake-manifest.json`.

## Reproduce

On Linux, install Git, Bash, Python 3.11 or later, and [Elan](https://lean-lang.org/install/manual/).
Clone this repository, check out the commit you want to verify, and run `bash verify.sh` from the repository root.
The verifier fetches the pinned dependencies and the official Mathlib cache,
recreates any generated certificates, builds the required libraries, and compares
the elaborated statements and transitive axioms with the recorded results.
The main declaration is in `Research/Claim/Main.lean`.
The dependency report, axiom audit, and `verification-receipt.json` are written under `verification-run/`.

Allow at least 15 GiB for Lean, Mathlib and a fresh package checkout. The first run
requires an internet connection for the pinned downloads.

See the [optional certificate regeneration instructions](Research/Claim/REPLICATION.md).

## Citation and license

Use `CITATION.cff` for attribution. See `LICENSE` for reuse terms.

The source credits lemmas adapted from the [two-harmonic Lean proof](https://github.com/csuf-dr-k/two-harmonic-crest-factor-lean/blob/c08c67e5033821650e32a1687db20511fa218a65/Research/Claim/Main.lean) by Keaton Coletti and Pawel Kalczynski (Apache-2.0).

## Prior numerical results

Ojarand, Min, and Annus reported a numerical crest-factor estimate for four equal-amplitude consecutive harmonics in Table 2. This repository gives the exact global minimum and a Lean-verified description of every minimizing phase vector. [Ojarand, Min, and Annus (2014), Table 2](https://doi.org/10.1088/0967-3334/35/6/1019).

## References

- Periodic signals with minimal power fluctuations. https://doi.org/10.1121/1.401678
- Crest factor optimization of the multisine waveform for bioimpedance spectroscopy. https://doi.org/10.1088/0967-3334/35/6/1019
- Crest-factor minimization using nonlinear Chebyshev approximation methods. https://doi.org/10.1109/19.119778
- Improved crest factor minimization of multisine excitation signals using nonlinear optimization. https://doi.org/10.1016/j.automatica.2022.110654
