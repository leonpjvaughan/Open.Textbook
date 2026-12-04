# Follow-ups

Agreed work not yet done. Each item: what, why, and what done means.

## `effort: force` actuators

**What.** `effort: force`/`torque` is accepted by the schema, and `check` counts only
`position` actuators towards mobility, but `Problem._add_drivers` adds a prescribed driver row
for every actuator. A force actuator therefore behaves as a position actuator held at zero.

**Done means.** A force actuator contributes no driver row and applies its effort in the
equilibrium and dynamics force vectors; a test shows the effort a force actuator needs to hold
a pose equals the reaction a position actuator reports there.

## Four corners, and a load through the tyre

**What.** The chassis as a full body with its own compliance, and a load arriving through the
contact patch rather than at the wheel centre. A four-corner model compiles but costs 167 s to
derive ([`dynamics.md`](dynamics.md) §7).

**Done means.** A four-corner example that CI can afford to load, or a measured reason it
cannot, with the interactive path on a compiled kernel.

## A sanity check on the toe curve

**What.** The steering arm was lengthened until bump steer looked believable (±0.6°).

**Done means.** An engineer's review of the toe curve, recorded in the example's geometry.
