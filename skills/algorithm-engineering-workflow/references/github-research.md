# GitHub implementation research

For each serious candidate, record repository URL, retrieval date, commit/tag, code and model-weight licenses separately, dependency/runtime constraints, maintenance signals and integration boundaries. Unknown license or unavailable weights is an explicit adoption blocker until resolved.

Trace the behavior needed by the requirement: public entrypoint → preprocessing → model loading/inference → postprocessing → returned outputs. Cite repository-relative paths and symbols at the inspected revision, ideally with permanent source links. Read relevant tests and configuration; check whether demo-only code supports the required deployment path.

Label claims by evidence:

- Declared: README, paper or model card states the capability.
- Inspected: source implements the relevant path; it has not necessarily run successfully.
- Reproduced: a recorded command, environment, input and output demonstrated behavior.
- Domain validated: representative target data supports the claim, with sample size, split and metrics.

Evidence levels are independent of popularity. Successful inference on a demo is not proof of domain accuracy or production reliability. Never promote a claim without the matching evidence.

Compare fit, accuracy evidence, compute cost, deployment support, license constraints and adaptation effort. Record gaps and rejection reasons. If candidate search finds only one viable option, say so rather than inventing alternatives. Do not execute repository-provided installation or download steps without examining their effects and applicable authorization.
