# Would `generator.py` benefit from Bezier geometry?

**Verdict: yes for path geometry, no for timing, and a *single* smooth Bezier would make it worse.**
The generator's binding constraint is the paper's straightness rule (S > 0.9925), and its cause is
geometric efficiency, not noise. A per-submovement Bezier chain with control points *calibrated to a
target* S fixes that; a global cubic fitted through the whole movement removes the submovement
corners the classifier keys on and would push the generator toward the min-jerk bots that are flagged
at 90 %.

Reproduce every number: `python3 scripts/bezier_calibration.py` → `bezier_calibration.json`.

## 1. The binding constraint, in one line

For a shallow bow over a chord of length `d` with lateral deviation `h`, path length ≈ `d + 8h²/3d`,
so

    S = 1 / (1 + (8/3)(h/d)²)

Passing the rule therefore *requires* deviation, not smoothness:

| target S | required h/d | path-length excess |
|---|---|---|
| 0.9925 (the rule's line) | **0.053** | 0.8 % |
| 0.950 | 0.140 | 5.3 % |
| 0.900 | 0.204 | 11.1 % |
| 0.850 | 0.257 | 17.6 % |
| 0.827 (paper's human median, feature space) | 0.280 | 20.9 % |
| 0.655 (raw Balabit corpus median, n = 6,269) | 0.444 | 52.6 % |

The closed form is a shallow-slope approximation. Against densely sampled parabolas, d + 8h²/(3d)
*over-states* the arc length (by 0.06 % at h/d = 0.10 and 1.6 % at h/d = 0.25), so for a given bow it
under-states S, and inverted it *under-states* the bow a target S needs. Treat the table as a lower
bound on the required deviation, not as a precise instrument. Numerically inverting the exact
parabola arc length gives 0.053 at the rule's line (+0.8 %), 0.144 at S = 0.95 (+2.7 %), 0.214 at
0.90 (+4.8 %), 0.276 at 0.85 (+7.4 %), 0.304 at 0.827 (+8.6 %) and 0.531 at 0.655 (+19.6 %).

## 2. Where the generator actually stands

| source | median S | implied h/d | margin over the rule minimum | rule flags |
|---|---|---|---|---|
| Balabit humans, raw corpus | 0.655 | 0.444 | 8.4× | 3.7 % of movements |
| Balabit humans, paper's feature space | 0.827 | 0.280 | 5.3× | 0.22 % (held-out) |
| `e_smooth.py` model, delivered | 0.982 | 0.084 | 1.58× | 6/55 |
| **this generator, delivered** | **0.976** | **0.095** | **1.79×** | **1/25** |
| this generator, *planned* (n = 200) | 0.984 | 0.078 | 1.47× | **18.5 % would breach if delivered as planned** |

Two things follow.

1. **The generator is 3–5× too geometrically efficient.** Human movement carries 21–53 % of path
   length as lateral deviation; ours carries 2.5 %. The rule is not catching noise — it is catching a
   path that is nearly a straight line, which is what a machine drawing a straight line looks like.
2. **It is currently passing by luck of the delivery pipeline.** 18.5 % of planned movements sit on
   the wrong side of 0.9925; they arrive under it because the compositor plus Chrome's dispatch
   smooth the trace (the browser sees ~36 of ~90 injected samples, so high-frequency content is
   aliased away). Measured on the delivered stream, 1/25 breach. Any change to injection rate,
   compositor, or host can move that number — the margin is not designed, it is drawn from
   `gauss(0, 0.045)`, which exceeds the required h/d in a minority of draws.

## 3. What Bezier buys

**Geometry — yes, materially.** The current model's lateral shape is a one-parameter bow (amplitude
drawn from a Gaussian) plus tremor. A cubic Bezier segment gives four control parameters, and — the
part that matters — an *analytic* handle on path-length excess: pull the control points off the chord
by a known amount and you know S. That turns the rule from a boundary the generator grazes into a
design parameter:

- draw the **target S** from the human distribution (median ≈ 0.85–0.90, i.e. h/d 0.20–0.26) instead
  of drawing a bow amplitude;
- size the Bezier's control-point offset from that target via the table in §1;
- the margin becomes 4–5× the rule minimum by construction, and the 18.5 % planned-breach tail is
  gone.

**Shape realism — yes, but only as a chain.** Human pointers produce asymmetric curvature, a
direction-dependent bow (handedness), and curvature *variance* within one movement. A cubic has the
degrees of freedom to reproduce those; the current sinusoid does not.

**Timing — no.** A Bezier is a space curve. The two-component velocity profile, the inter-event Δt
distribution and the coalesced-sample structure come from the time law and the injection rate, not
from the geometry. If a Bezier is applied and left to be traversed uniformly, the velocity profile
*regresses*. It must be arc-length reparameterized and then driven by the existing asymmetric
impulse-plus-submovement time law.

## 4. The trap: one smooth curve is the wrong answer

`measurement/kinematics.py` separates the synthetic min-jerk class (single smooth minimum-jerk
minimum) at **17,222 / 19,136 held-out movements flagged (90 %)** with AUC 0.9985. A single cubic
through the whole movement is *smoother* than that: C² continuous, minimal curvature variance,
monotone curvature profile. Substituting one Bezier per movement would very likely move the
classifier flag rate from 2/25 toward the min-jerk regime, i.e. buy the straightness rule at the cost
of the learned detector.

Real hands are not one curve. They are a **chain**: a ballistic primary segment plus 1–3 corrective
submovements, joined with velocity dips and C⁰ corners (the direction of motion does not stay
continuous across a correction). So:

- one Bezier **per submovement**, not per movement;
- **C⁰ at the joins** (a corner), C¹ only inside a segment;
- the overshoot-then-corrective structure measured earlier (corrections cancelling ~97 % of the
  overshoot) is retained as the segment chain's endpoints;
- tremor and OU drift kept as an additive residual, since they carry the 8–12 Hz band (18.8 % of the
  4–30 Hz residual energy).

## 5. Falsifiable prediction

Implementing the calibrated Bezier chain (per-submovement cubics, C⁰ joins, control-point offset sized
from a target S drawn at random from the human distribution, same time law, same tremor/OU), then
re-running `scripts/emit_baselines.py --labels bezier --rate 125` and
`scripts/bench_kinematics.py --labels bezier` should give:

1. delivered median S between **0.85 and 0.92** (down from 0.976);
2. rule flags **0/25** (from 1/25), and crucially a *designed* margin, not a lucky draw;
3. classifier flags **≈ 2/25, unchanged** — the chain preserves the submovement structure the
   classifier reads;
4. if instead a **single global cubic** is used, classifier flags rise (predicted ≥ 10/25, toward
   min-jerk's 90 %) while the rule goes quiet — that divergence is what distinguishes "geometry
   improved" from "trace smoothed".

Until that run exists, the Bezier variant is `not run`; §1–§2 are measured, §3–§5 are the analysis
and the prediction they imply.

## 6. What else is worth doing, in order

1. **Bezier chain, calibrated** — the only remaining lever on the local detectors (§5).
2. **Accept what the scoreboard is.** The top liarjs tier is gated by a human-presence oracle
   (`driver-unverified`, un-clearable from the CLI by construction). Per the
   `external-benchmark-targeting` skill, passing that gate with synthetic input is evasion-kit work;
   the publishable complement — false-positive cost on impaired motor control, the axis the package
   cannot see (no L1b/L3/L4 rules ship at all), inter-rater disagreement — is the stronger artifact
   and is already half-built here.
3. **Host provisioning is the other real ceiling** and it is not reachable without mutating this
   workstation (83 CJK families, speech voices, Linux heap ceiling, Mesa's compressed-texture
   extensions). The measured result — 46 points on a genuinely honest browser — is the finding; a
   disposable VM is the only way to also produce a ceiling *number*.
4. **Stamp derived artifacts** with the hash of their inputs (traces + generator); a stale writer
   already overwrote `bench_kinematics.json` once in this session.
