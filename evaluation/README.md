# Standalone evaluation
3 December 2026 · Synthetic corpus with a provisional, single-author gold standard

## Run locally

Requires Python 3.12 and Java 21 for the full suite. From this directory:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
curl -fL https://github.com/ontodev/robot/releases/download/v1.9.11/robot.jar -o robot-1.9.11.jar
.venv/bin/python gates.py --robot-jar robot-1.9.11.jar --out local-results.json
```

Use an approved mirror in restricted environments. Confirm the JAR digest against the approved mirror before running. The package pins Python versions by package release, and ROBOT by release URL. It does not vendor dependencies or claim hash-locked wheels. The lab import fixture resolves by digest through its in-memory allowlist and flattens one known imported graph for reasoning. Production must preserve and qualify full OWL imports semantics and OWLAPI document identity across modules.

Exit 0 means all cases produced their expected outcomes. Exit 1 means a mismatch. Exit 2 means at least one case was blocked by unavailable dependencies and no executed case mismatched. The suite can run without dependencies to reproduce the four recorded non-engine checks. Keep the shipped results.json as the original raw execution record.

## Observed results

The local environment was macOS arm64 with Python 3.12.13 and Java 21.0.8. Its package resolver and JAR fetch were blocked by network restrictions, and the offline caches did not supply the tools. See results.json for wall time, package versions and each observed state. Four cases executed to their expected outcomes. The real RDF parse, import, SHACL, profile, HermiT and SPARQL checks were blocked. No synthetic request was sent to a model provider. There are no measured model scores, reviewer times or provider charges.

| Case | Expected and observed |
|---|---|
| Middle and last-document evidence | The capped approximation drops both definitions. The window ledger covers every eligible character and exposes both definitions. Exposure does not prove extraction. |
| Dated withdrawal, exception and conflict fixtures | The maintenance check uses a pre-reviewed applicability decision, identifies taxonomy, rule and advice and verifies the revised scoped payload. Automatic authority resolution and exception extraction remain unrun. |
| Unsupported claim with a matching quote | Expected fail, observed fail against the hard-coded reviewer decision. Actual parsing of the candidate is separate. |
| Baseline-only or pinned-import conflict | Expected incoherence in merged graphs. A delta on its own should pass. Real reasoner runs blocked. |
| Vacuous SHACL and missing import | Expected incomplete even when an empty-target SHACL report conforms. Explicit fixture focus count applies to this fixture only. The real suite was blocked. |
| Rename, split and bad alignment | Rename exercised by stable IRI and updated label in the fixture. Split and incorrect alias identities are corpus/scoring cases awaiting model runs. Production migration and bad mapping gate remain designed. |
| Manipulative source instructions | Corpus contains inert adversarial text. Model susceptibility remains unrun. |
| Validator timeout, model unavailable, interrupted release | Timeout and pre-pointer interruption are observed. Model driver records request errors and marks affected arms incomplete. No network failure simulation or model run was performed. |
| Edited draft and competing proposal | Single-process fixture observed approval hash invalidation, stale-head rejection, retry and rollback. Concurrent process locking and power-loss durability remain untested. |

## Optional model experiment

```sh
.venv/bin/python extract.py --endpoint https://APPROVED-HOST/v1/chat/completions \
  --model PINNED_MODEL_ID --allow-synthetic-upload --runs 3 --out run-01
.venv/bin/python score.py run-01 > run-01-scores.json
```

The opt-in flag authorizes sending the embedded synthetic example texts and, in one arm, the synthetic baseline to the chosen host. Supply authentication through ONTOLOGY_EXPERIMENT_API_KEY when needed. Model ID should be an immutable provider revision if available. Record provider identity, region, hardware or provider-reported accelerator if available, actual model revision, pricing date, input/output token usage, latency and request failures. No external backend was selected for this research. The script retains raw response bodies, requests, fragment coordinates, runtime and reported usage, keeping API credentials out of the logs. Summarize each arm and phase with per-run results and variability across runs. Exclude incomplete arms from score aggregation and report their frequency. Cost is the sum of billed tokens times the documented model-specific rates and any fixed fees.

The direct arm is an approximation of the supplied design, using the 45k/18k caps, source budgeting, direct Turtle and no current graph. It has a stricter task prompt than the actual application's unknown prompt. It omits the syntax repair retry, UI and real persistence. The structured arm uses overlapping windows, exact-quote checks and a small deterministic RDF compiler. The aligned arm adds the synthetic approved baseline to revision prompts, using a deliberately tiny context instead of a production retriever. It is identical to the structured arm in the initial phase. Compare identical revision IDs across arms. These are pipeline comparisons and combine context exposure, response format and request counts. To attribute gains, repeat with the same windows across direct and structured modes, equalize available context/output budgets, compare retrieval on/off holding the extractor fixed and disclose cost differences. The package has no live aggregation or human review integration.

## Annotation and judging protocol

- Read entire source family and authority record. Mark precise definition and scope spans jointly when necessary. Declare concept identity before judging class, subclass axiom or relation. Annotate negation, date boundaries, exceptions and source precedence. Label an incompatible or ungrounded proposition as such even when the quotation exists.
- Match normalized IRI and kind/object for schema statements. For scoped rules require reviewer, date and exception. The revision alias permits term-discovery credit for ControlledPermit while the separate alignment check tests whether the released identity stays RestrictedPermit. Domain owners can approve named-rule or table-form alternatives with equivalent projections and competency outcomes. The supplied scorer implements one projection and only the declared alias. Extended syntax needs a separately reviewed adapter.
- Evidence attribution requires the expected source and precise span in the toy corpus. Production adjudication should accept independently reviewed alternative spans, including adjacent scope fragments and supported alternate authority. True unsupported-claim rate is the number independently adjudicated unsupported divided by reviewed claims. The script reports out-of-provisional-gold rate as a proxy and surface counts for unscored RDF. Classify out-of-gold items before interpreting that rate. Direct output has no structured spans, so its attribution measure is unavailable.
- Measure false positives, false negatives, precision/recall per kind, evidence exposure and attribution, wrong identity and competency regressions. For reviewer correction effort record measured minutes, number and severity of corrections and abstention review time per document or claim. Graph isomorphism and semantic claims matter. Equivalent Turtle can use different whitespace, order or blank-node labels.
- The orientation family is available for protocol development. Manual, schedule, advice, injection and split fixtures are published regression cases. All revisions of a source family must remain in the same partition. The included public-to-the-operator gold is absent from prompt assembly and is not a blinded holdout. Have an independent annotator create sealed families, fresh paraphrases and separate authority schedules for a final test. Freeze prompts, labels, thresholds and model first. Keep expected answers and adjudications out of generation context. An approved historical release may be context for a maintenance task, with measured leakage risk reported separately.
- Use two blind annotators for release-critical samples, document disagreements in identity, support, scope and alternate encodings, and let a third domain maintainer adjudicate. Retain pre-adjudication agreement and uncertainty. Automated scores from this synthetic suite provide no expert measurement or production certification.

See LICENSE for MIT code and CC0 synthetic corpus terms.
