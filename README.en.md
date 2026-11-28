# Modelling Methods Notes

[![CI](https://github.com/DLCNatsuki/modelling-methods-notes/actions/workflows/ci.yml/badge.svg)](https://github.com/DLCNatsuki/modelling-methods-notes/actions/workflows/ci.yml)

Twelve small methods that keep coming up in quantitative work. Each note follows the
same shape: **when to use → how to do it → pitfalls → example**.

> Built for the awkward middle ground: few samples, several indicators, and a
> conclusion that has to land on a threshold or a distance.

中文版见 [README.md](README.md)。

## Index

| # | Method | Problem it solves | Use when |
|---|---|---|---|
| [00](methods/00-index.md) | Decision tree | don't know where to start | always |
| [01](methods/01-structural-missing-as-feature.md) | Structural missingness as a feature | missingness means "not applicable", not "lost" | missingness correlates with class |
| [02](methods/02-small-sample-nonparametric.md) | Nonparametric tests + effect size + correction | unbalanced groups, unequal variances, small n | n < 200, 3+ groups |
| [03](methods/03-loo-vs-split.md) | Leave-one-out instead of a single split | one split is too noisy | n < 200 |
| [04](methods/04-curve-model-selection.md) | Curve families + AIC | "how fast does it decay?" | monotone decay, 5–10 points |
| [05](methods/05-bootstrap-root-uncertainty.md) | Bootstrap propagated to the root | target is a crossing point | repeated measurements available |
| [06](methods/06-entropy-weighting.md) | Entropy weighting | composite score without hand-picked weights | indicators aligned in direction |
| [07](methods/07-multiplicative-index.md) | Multiplicative index + unit criterion | need a valid/invalid boundary | factors roughly independent |
| [08](methods/08-elasticity-not-partial-effect.md) | Elasticity instead of partial effects | coefficients are not comparable | continuous, differentiable factors |
| [09](methods/09-survival-analysis.md) | Survival analysis | the event may never happen (right censoring) | duration + event flag |
| [10](methods/10-group-level-bias.md) | Unit-of-analysis bias | data is group-level, conclusion is individual | only group-level records |
| [11](methods/11-sensitivity-shortcut.md) | Disclose the sensitivity shortcut | you can perturb fits, not data | no replicate-level data |
| [12](methods/12-reproducible-pipeline.md) | Reproducible pipeline + number audit | hundreds of numbers to trace | any project |

## Quick start

```bash
pip install -r requirements.txt
python code/decay_model_selection.py
python code/bootstrap_root_ci.py
python code/entropy_weights.py
python code/loo_small_sample.py
python code/number_audit.py --help
```

All scripts run on **synthetic data** and have no external dependencies beyond
`requirements.txt`.

## The one-sentence version

> With small samples, do not hide uncertainty: report effect sizes, use leave-one-out,
> push uncertainty through to the final quantity, compare elasticities rather than
> coefficients, and state explicitly when the recording unit differs from the unit of
> interpretation. Then make every number traceable to one line of code.

## Layout

```
methods/   12 notes (when / how / pitfalls / example) + decision index
code/      5 runnable demos on synthetic data
```

## License

Docs: CC BY 4.0. Code: MIT.
