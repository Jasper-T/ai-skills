# Data, evaluation and gates

Choose data splits and evaluation methods from the task's inputs, outputs and failure costs. Identify leakage across splits, mismatch between metrics and business outcomes, and critical failure slices. For multiple modalities, also check alignment and performance when a modality is missing. Verify unfamiliar domain methods against primary sources rather than transplanting example metrics.

Define representative operating conditions and annotation units, ambiguous-label handling and quality review. Select separation by entity, source, session or time according to the intended generalization; keep related or duplicate samples from inflating held-out results. Choose metrics and operating thresholds that expose costly errors. Report end-to-end latency percentiles and throughput when relevant, with hardware, input size, batch size and concurrency; model-only timing does not establish system latency.

Record dataset/version, split, sample size, model/version, preprocessing, thresholds and environment so comparisons are reproducible. Tune on validation data and keep a held-out test set; expose uncertainty and weak coverage. Keep thresholds and acceptance targets explicitly proposed until agreed.

Distinguish gate outcomes:

- Unverified: data, environment or another prerequisite prevents measurement. Identify what is missing, the experiment needed and which decisions remain conditional; lack of verification is not a failed experiment.
- Passed: measured evidence meets agreed criteria with adequate coverage for the intended decision.
- Failed: measured evidence misses an agreed criterion. Recommend bounded rework with a retest, reduced scope or stopping, with the evidence that supports that choice. Do not advance on an unchanged failed baseline.

Unresolved adoption constraints such as licensing may block implementation even when technical metrics pass. Keep private datasets, identifiable examples and secrets out of a public methods repository; plan authorized access and retention when using personal data.

For concrete visual examples of slices and metrics, read [face and uniform compliance](example-uniform-case.md) only when relevant.
