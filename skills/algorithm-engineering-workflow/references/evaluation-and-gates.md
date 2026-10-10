# Data, evaluation and gates

Define representative operating slices before optimizing: camera/site, lighting, occlusion, distance, pose, clothing variation and unknown subjects where applicable. Specify annotation units, ambiguous-label handling and quality review. Split by person, session, camera or time as needed to prevent correlated frames or subject overlap from inflating performance.

Choose metrics tied to failure cost. For detection report precision/recall with matching rules; for identification measure false acceptance and false rejection at a stated threshold and include unknown identities; for temporal events measure event-level precision/recall and duplicate rate. Report end-to-end latency percentiles and throughput with hardware, resolution, batch size and concurrency. Do not substitute model-only timing for system latency.

Record dataset/version, split, sample size, model/version, preprocessing, thresholds and environment so comparisons are reproducible. Tune on validation data and keep a held-out test set; expose uncertainty and weak coverage. Keep thresholds and acceptance targets explicitly proposed until agreed.

Gate decisions must connect to evidence: continue if agreed criteria pass; rework if a bounded change can address the failure; stop or reduce scope if data, licensing, compute or measured accuracy prevents feasibility. If experiments cannot run, list exact missing prerequisites and preserve a conditional recommendation.

For personal imagery, plan authorized data access, minimization, retention and deletion with the project owner. Keep datasets, identifiable examples and secrets out of a public methods repository.
