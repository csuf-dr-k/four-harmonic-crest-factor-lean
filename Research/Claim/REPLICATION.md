# Four-harmonic crest-factor proof replication

The minimum absolute peak is exactly $m_\star/\sqrt{8}\approx0.7209316134$. The minimum conventional crest factor is $2m_\star/\sqrt{8}\approx1.441863227$. Here $m_\star$ is the last coordinate of the unique real solution to `CFM.Four.Contact.equations q = 0` in `CFM.Four.Contact.InBox`. The waveform has RMS exactly $1/2$ (decimal $0.5$) for all phase choices.

Run `bash verify.sh` from the repository root. The verifier uses the pinned Lean and Mathlib and checks `CFM.Four.caseA`, including its transitive axioms. `Research/Claim/Main.lean` contains both exact certificates. Optional regeneration can be run from the repository root with Python 3, SymPy 1.13.3, and a C++17 compiler for the optional witness search.

```bash
python3 Research/Claim/generators/contraction_certificate.py --emit > /tmp/cfm4-isolation.lean
python3 Research/Claim/generators/phase_cover.py \
  Research/Claim/certificate-inputs/phase-cover.txt --emit > /tmp/cfm4-cover.lean
```

The first output is the generated rational contraction block, between its markers in `Main.lean`. The second output is the generated phase-cover block. The phase-cover script validates all witness margins with exact fractions. The optional C++ witness search uses floating-point scoring and writes the preorder input stream. On the verification machine the following commands regenerated the shipped stream.

```bash
c++ -std=c++17 -O3 Research/Claim/generators/phase_cover_search.cpp -o /tmp/cfm4-phase-cover
/tmp/cfm4-phase-cover 0.005 48 192 /tmp/cfm4-frontier.txt /tmp/cfm4-phase-cover.txt
test ! -s /tmp/cfm4-frontier.txt
cmp /tmp/cfm4-phase-cover.txt Research/Claim/certificate-inputs/phase-cover.txt
```

The shipped exact stream is the input for regeneration across platforms. Floating-point search order can vary with the compiler. Lean verifies each rational leaf and the local strictness argument in the embedded source.
