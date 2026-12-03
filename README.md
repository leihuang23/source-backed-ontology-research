# Source-backed ontology learning and evolution
Research and design decision · 3 December 2026

## Executive recommendation

Build an evidence-first review and release pipeline around the existing authoring UI. Preserve immutable saved drafts, pinned baselines, stale-target detection and publication deduplication. Replace the generation-to-publication contract with typed candidates, verified source locations, explicit graph operations, independent gates and human approval bound to one effective candidate. Adopt a narrow OWL 2 DL authoring subset, separate contextual policy records, and opt-in SKOS vocabulary modules. Run a bounded JVM profile/reasoning job and independent Python SHACL/SPARQL jobs before publication.

The material risks in the supplied static inspection are silent source omission, no claim-to-span verification, updates generated without their existing graph, simulated semantic checks, competency grading by the answering model, delta-only evaluation and acceptance without semantic results. Predicate-wide replacement also risks losing unrelated languages and synonyms. These are observations supplied on 2 December 2026. Runtime behavior and unseen integration details remain unverified.

**First release.** One domain, one source authority owner, English Markdown/TXT and machine-readable PDF, named classes and simple subclass axioms, declarations, language-tagged labels and definitions, typed scoped policy records, one pinned reference module and a curated set of competency assertions. Support corrections, evidence withdrawal, additions and deprecation. Stage splits and merges behind explicit migrations and dual approval. OCR and complex tables may enter a manual verification queue until their coverage and quality are evaluated. Users approve evidence and modeling separately. A syntax pass, satisfiable graph and successful release add no source support beyond the evidence obtained and reviewed.

**Planning assumptions.** Assume one team, two reviewers with overlapping domain and modeling expertise, tens of documents per batch, one host initially, sources predominantly English and a JVM that can receive a dedicated 1–2 GiB heap for early experiments. These are planning inputs, not capacity estimates. Pinning, review bindings, explicit coverage and fail-closed releases apply at every scale. Chunk size, graph partitioning, timeouts, hardware, model, throughput, quantitative thresholds and reviewer capacity depend on measured workload and risk.

## Standards and research evidence

Sources accessed 3 December 2026. The standards define representations and semantics. The methods and tools provide operational precedents. The extraction papers motivate experiments whose results depend on this corpus and task.

| Source | Consequence for the design |
|---|---|
| W3C [RDF 1.1 Concepts](https://www.w3.org/TR/rdf11-concepts/), [Turtle](https://www.w3.org/TR/turtle/) and [RDF Schema 1.1](https://www.w3.org/TR/rdf-schema/), Recommendations, 25 Feb 2014 | Turtle serializes RDF graphs. Prefix choice, order and blank-node labels can change without changing graph meaning. RDFS domain and range infer types. Store closed-world record requirements separately. |
| W3C [OWL 2 Structural Specification](https://www.w3.org/TR/owl2-syntax/), [Direct Semantics](https://www.w3.org/TR/owl2-direct-semantics/) and [Profiles](https://www.w3.org/TR/owl2-profiles/), second-edition Recommendations, 11 Dec 2012 | Ontology and version IRIs support release identity, with imports forming a transitive closure. Consistency asks whether a model exists. A named class may be unsatisfiable in an otherwise consistent ontology. EL, QL and RL trade expressivity for different reasoning workloads. Open-world absence leaves a claim unknown. |
| W3C [SPARQL 1.1 Query Language](https://www.w3.org/TR/sparql11-query/), Recommendation, 21 Mar 2013, and [SHACL](https://www.w3.org/TR/shacl/), Recommendation, 20 Jul 2017 | Execute competency assertions on declared datasets. SHACL uses shapes, targets and focus nodes. Require independent target coverage and report entailment regime. An empty target set can leave a suite vacuously conformant. |
| W3C [SKOS Reference](https://www.w3.org/TR/skos-reference/), Recommendation, 18 Aug 2009, and [PROV-O](https://www.w3.org/TR/prov-o/), Recommendation, 30 Apr 2013 | SKOS concepts and mapping predicates suit glossary and cross-scheme alignment. SKOS hierarchy has different semantics from OWL subclassing. PROV-O supplies entities, activities and agents. Application-specific span selectors and support judgments still need a contract. |
| W3C [RDF Dataset Canonicalization 1.0](https://www.w3.org/TR/2024/REC-rdf-canon-20240521/), Recommendation, 21 May 2024 | Use RDFC-1.0 for graph-level fingerprints when required. It addresses blank-node isomorphism, with explicit complexity safeguards. Retain file digests and axiom-level changes independently. Canonical RDF equality does not establish equivalent OWL entailments. |
| Grüninger and Fox, [Methodology for the Design and Evaluation of Ontologies](https://eil.mie.utoronto.ca/wp-content/uploads/enterprise-modelling/papers/gruninger-ijcai95.pdf), 1995, and Suárez-Figueroa et al., [The NeOn Methodology framework](https://doi.org/10.3233/AO-150145), 2015 | Derive competency questions from intended use and make them executable with axioms and appropriate datasets. Reuse and modularization are explicit design activities. Neither method measures automatic extraction faithfulness. |
| OBO Foundry [Versioning principle](https://obofoundry.org/principles/fp-004-versioning.html), policy, and Jackson et al., [ROBOT: A Tool for Automating Ontology Workflows](https://doi.org/10.1186/s12859-019-3002-3), 2019 | Adopt immutable versioned releases and automatable profile, reasoning and report checks. Biomedical release practice transfers as process. Its domain conventions and performance do not establish policy-domain quality. |
| Babaei Giglou et al., [LLMs4OL](https://arxiv.org/abs/2307.16648), ISWC 2023, and [OntoGPT/SPIRES](https://monarch-initiative.github.io/ontogpt/), project documentation | The former evaluates term typing, taxonomy discovery and non-taxonomic relations. The latter demonstrates structured, ontology-grounded text extraction. Neither tests this combination of changing authority, exception scope, review workload and safe publication. |

### Consequential choices

| Choice | Decision and trade-off |
|---|---|
| Direct model-to-Turtle | Keep as a benchmark and experimental sandbox. It minimizes model calls and allows broad expressivity. Syntax repair and triple diffs provide weak evidence about missing material, source support or update compatibility. |
| Structured extraction and deterministic RDF construction | Production default. It preserves attribution and bounds allowed constructs. Requires a typed compiler, explicit abstention, and testing whether constrained expressivity drops useful proposals. |
| Retrieval-assisted extraction | Add a second alignment pass over evidence-bearing candidates. Retrieve reviewed term context and disclose retrieval misses. Use all pinned dependencies at validation. Retrieval can reduce duplicates and can also anchor the model to the wrong concepts. Measure it separately. |
| OWL profile | Validate the full import closure as OWL 2 DL using OWLAPI/ROBOT. Keep the local authoring vocabulary deliberately smaller. Start with HermiT so disjointness and full DL semantics remain available across supported modules. Consider ELK only if the closure passes OWL 2 EL and performance warrants migration. Use neither QL rewriting nor RL materialization as the DL consistency gate. |
| Storage and workers | Start with one bounded worker and durable local SQLite metadata plus immutable content-addressed files. Keep a transactional publication pointer and outbox. Move to shared transactional storage and durable leased workers when concurrent writers, restart recovery, I/O or throughput warrant it. |

### Tool procurement and verification

| Path | Evidence and deployment implications |
|---|---|
| PDF and OCR | [pdfplumber](https://github.com/jsvine/pdfplumber) (MIT) offers coordinates and table extraction and targets born-digital PDFs. [Tesseract](https://github.com/tesseract-ocr/tesseract) (Apache-2.0) has versioned releases and local OCR. Pin renderer, OCR language data and config as well as executables. Treat scan quality and merged-cell recovery as corpus-specific. [PyMuPDF](https://pymupdf.readthedocs.io/en/latest/about.html) offers similar local capabilities with AGPL/commercial licensing to review. |
| OWL profile and reasoning | [ROBOT changelog](https://github.com/ontodev/robot/blob/master/CHANGELOG.md) lists 1.9.11 on 1 Oct 2026. [ROBOT](https://github.com/ontodev/robot) is BSD-3-Clause, with [OWLAPI](https://github.com/owlcs/owlapi) Apache-2.0/LGPL dual license and [HermiT](https://github.com/owlcs/hermit-reasoner) LGPL in the dependency chain. [Reason](https://robot.obolibrary.org/reason.html) and [validate-profile](https://robot.obolibrary.org/validate-profile.html) document checks. Pin the JAR and transitive coordinates/SBOM, run isolated, and supply an offline closure. HermiT has older standalone release lineage. Qualify its bundled version and Java compatibility. [ELK releases](https://github.com/liveontologies/elk-reasoner/releases) document EL development. ELK is Apache-2.0. Measure heap and timeout tails before committing capacity. |
| RDF and shapes | [RDFLib releases](https://github.com/RDFLib/rdflib/releases) (BSD-3-Clause) and [pySHACL releases](https://github.com/RDFLib/pySHACL/releases) (Apache-2.0) provide a lightweight Python path for RDF, SPARQL and SHACL. The lab pins 7.1.4/0.30.1 to a reproducibility target, not a production dependency decision. Explicitly disable retrieval and engine import fetching. Treat RDFS/OWL RL expansion as an explicitly versioned data projection. |
| Java alternatives | [Jena releases](https://jena.apache.org/download/) and [Jena SHACL](https://jena.apache.org/documentation/shacl/index.html) document a maintained Apache-2.0 JVM option with SHACL and SPARQL. [RDF4J](https://rdf4j.org/documentation/programming/shacl/) (Eclipse Distribution License) offers transactional ShaclSail validation. Either may reduce integration work for a JVM-first team. Neither replaces a full OWL DL reasoner. Review inference and shape feature coverage before switching. |

Verify release artifacts, checksums, license notices, supported runtimes, parser hardening and vulnerabilities before production approval. Vendor documentation describes capabilities. It supplies no local benchmark for PDF accuracy, SHACL throughput or HermiT memory.

## Target lifecycle and contracts

```mermaid
flowchart TD
  A["Source versions and authority"] --> B["Normalize and track coverage"]
  B --> C["Extract claims and align terms"]
  C --> D["Review evidence and graph changes"]
  D --> E["Build effective candidate"]
  E --> F["Run independent gates"]
  F -->|Failures| D
  F -->|Pass| G["Bind approval and publish"]
  G --> H["Deliver release events"]
  A -->|Revision or withdrawal| I["Identify affected claims and tests"]
  I --> D
```

### Ingest, cover and reconcile

Hash original bytes on upload, enforce MIME/type and size limits, scan and sandbox conversion using read-only inputs, and record source version, storage reference, ACL and retention policy. Build a new version when users edit converted text. Store unedited conversion and a derivation map. Keep stable section anchors and location selectors per version. TXT/Markdown use half-open character offsets against a defined normalized text blob. PDF includes page, bounding box and coordinates relative to a declared page frame. Tables preserve row and column coordinates, headers, units, merged cells and footnotes. Reserve a media selector for timestamps. Unsupported formats remain incomplete.

Manifest every eligible block. Split at section/paragraph boundaries and preserve table headers, referenced definitions and nearby exceptions. Overlap within long blocks and deduplicate candidates by evidence selectors and semantic identity. Schedule every block with an explicit status, including conversion failures, OCR uncertainty and unresolved cross-references. Track both processed eligible blocks and eligible characters/pages, with excluded content and reasons visible. Neither denominator measures extraction recall. A reconciliation pass resolves section and document context, including cross-reference closure across allowed sources and questions such as whether negation, exception, effective date, jurisdiction or actor change scope. Carry unresolved issues to review.

Model source authority separately from version recency. A reviewed authority record declares issuer, precedence, jurisdiction, applicability window and scoped supersession links. Keep conflicting claims when authority cannot resolve them. Handle future effective dates and different jurisdictions explicitly. Treat text and reference files as untrusted input. Give the extractor no tools or release permissions, enforce a small output schema, disallow arbitrary IRIs and remote import fetches, isolate parser jobs and retain suspicious spans for reviewers. A schema and prompt cannot guarantee resistance to injection.

### Proposed data contracts

| Record | Required fields |
|---|---|
| SourceVersion | Source ID, version ID, original SHA-256, MIME, original blob, normalized SHA-256, tool/config/language-data versions, extraction artifact, source ACL, authority record, effective interval, supersession selectors, retention state |
| Span | Source version, normalized digest, section/page/table/cell or media selector, half-open offset and coordinate scheme, exact excerpt hash and protected excerpt, normalization map, optional OCR confidence |
| Claim | Stable ID and revision, typed proposition or axiom AST, polarity and modality, date/jurisdiction/applicability/exception fields, explicit/inferred/suggestion classification, support and counterevidence span refs, dependency IDs, proposed and reviewed IRI alignments, model/run IDs, uncertainty, review status |
| ChangeSet | Exact baseline release/digest, ordered typed operations, intended scope and affected IDs, rationale, evidence revisions, base dependency/import lock, compiler version, author and immutable saved candidate hash |
| GateResult | Gate/version, full input fingerprint, dependency hashes, status, diagnostics, measured focus/denominator or test IDs, engine/version, regime, duration, output digest |
| Approval and Release | Reviewer role/identity and decision, candidate/input/gate digests, timestamp, authorization policy version, release ID/version IRI, graph bytes and digest, parent, dependency lock, compatible contracts, migration and outbox event IDs |

Example proposed record, abbreviated. The evaluation fixture computes its actual offsets and checksums.
```json
{
  "claimId": "review-restricted-permit",
  "revision": 2,
  "kind": "explicit",
  "proposition": {
    "subject": "https://example.invalid/permit#RestrictedPermit",
    "modality": "obligation",
    "reviewer": "Committee",
    "effectiveFrom": "2027-03-01",
    "exceptions": ["TrainingPermit"]
  },
  "supports": [{
    "sourceVersion": "schedule-v2",
    "selector": {"start": 0, "end": 83, "unit": "unicode-codepoint"},
    "quote": "From 2027-03-01, controlled permits need committee review, except training permits."
  }],
  "alignment": {"label": "Controlled Permit", "decision": "reuse-existing-iri"},
  "status": "needs-domain-review"
}
```

Verify selector resolution and excerpt integrity mechanically. Require a reviewer to confirm each supported release claim and its scope. Record logical inference separately with premises, import versions and reasoner regime. A suggestion can become a design choice with a modeling rationale, recorded as such. Missing support, weak scope or ambiguous alignment leads to abstention. Fit calibration on independently adjudicated examples by category/language and monitor reliability, Brier score and risk-versus-coverage. With too little data, use categorical uncertainty and manual review. Send only failing candidate IDs and evidence windows back for at most two repair attempts. Save previous versions, rejection reasons and retest every affected gate after repair.

Retrieve by identifiers, labels, definitions, aliases and multilingual similarity, then expand bounded neighborhoods across restrictions, disjointness, parents, children and import boundaries. Publish the retrieval manifest and omitted neighborhoods. Reuse an IRI when identity and meaning are preserved. Add labels for synonyms or translations with language tags and per-language preference. Use a reviewed directional mapping for differing concepts, SKOS close/exact matches according to their semantics, and `owl:equivalentClass` only for justified bidirectional class entailment. Reserve `owl:sameAs` for identical individuals. Mint a new IRI when definitions or extensions differ and preserve ambiguity for reviewers.

The schema is the vocabulary and axioms that let software express the domain. Instance extraction separately creates records such as permit P-42 and its review. A contextual rule can be represented as a typed policy individual or a record in its own named graph, consumed by reviewed application logic and query tests. Conditional obligations and dates stay out of global subclass or universal restrictions. Representative instances exercise schema behavior, including absent input and negative cases.

### Verification and release policy

All gates consume the saved effective candidate constructed by the same pure change compiler used at publication. Gates that need imports consume the hash-pinned closure with reviewed module boundaries, no network fallback, explicit version and license metadata and cycle-safe resolution. Changes to the shape suite, instance fixtures, CQ suite, toolchain, authority snapshot or base invalidate affected results. Keep delta-specific validations distinct.

| Gate | Inputs and engine | Output, limit and release consequence |
|---|---|---|
| Syntax and change integrity | Effective Turtle with N3 and independent RDF parse in the worker. Typed changes against the saved baseline. | Parser diagnostics, rejected unsupported operations and invalid references. All failures block. A successful parse says nothing about truth. |
| Closure and profile | Import manifest and transitive graph closure, OWLAPI/ROBOT validate-profile, domain vocabulary rules | Missing imports are incomplete. Incompatible profile and constructs are unsupported or fail. Block all. Check preserved global DL restrictions, class/property usage, deprecation declarations and controlled identifiers. |
| Source faithfulness | Span bytes and authoritative source versions, dependency ledger, coverage and reviewer verdicts | Detect invalid references mechanically. Unsupported claims and unresolved material conflicts block. Reviewers confirm faithful scope, assumptions and source applicability. Advisory model critique stays outside pass/fail authority. |
| DL consistency and coherence | Effective ontology plus pinned imports, HermiT. Run a separate consistency job with a representative ABox. | Report inconsistent ontology and all unsatisfiable named classes separately from engine problems. Exclude owl:Nothing itself from unexpected classes. Both defects block. Passing does not establish completeness or claim support. |
| Ontology shapes | Reviewed schema shape graph over asserted schema data graph, with imports included only when this policy requires them. Default entailment none. | Enforce declarations and annotations, for example one preferred English label. Record report triples, targeted shapes and focus counts. Empty required targets are incomplete. |
| Instance shapes | Reviewed data shapes over representative fixture data with a declared schema projection. Default entailment none, with explicit types or separately pinned entailment if required. | SHACL report plus target coverage and positive/negative fixtures. Violations in expected-good inputs or missed expected violations block. Record subclass-aware target semantics even with pre-inference disabled. |
| Competency requirements | Versioned ASK/SELECT with independent expected booleans or normalized result sets, executed locally by RDFLib. Declared asserted graph or materialized projection. | Schema queries prove selected capabilities. Queries expecting facts use appropriate instance fixtures. Negative ASK on asserted data verifies fixture absence only. For logical entailment or non-entailment use a reasoner assertion. Grade externally and test additions and retractions. |
| Compatibility | Published dependency contracts and consumers, graph/axiom diff plus known-entailment, shape and API regressions | Report IRI changes, mappings, old identifier reads, migration readiness and expected lost entailments. Unresolved breaking changes block. |

Each result has one state. `pass` satisfies a requirement. `fail` violates one. `error` means an engine or input-processing problem. `timeout` is a deadline exit. `skipped` records an intentional non-execution. `unsupported` records missing semantic or format capability. `incomplete` records insufficient inputs, closure, evidence or coverage. Every required gate must pass. Only explicitly optional checks may be skipped with a reason. Known negative fixtures have their own expected outcomes and do not lower a gate's production standard. A release manifest binds the graph bytes and reviewed dataset fingerprint to a saved draft, policy, dependency lock, check results and named approval. Opening or editing a draft cannot update its approval.

### Change and maintenance protocol

Compile typed changes deterministically. Each removal names an owned full axiom fingerprint or exact triple/term tuple against the pinned baseline and has an expected precondition. Keep an application-level axiom ID and immutable structural AST for anonymous restrictions and graph patterns. Compare lists and restrictions structurally, using parser-scoped blank node allocation on import. Use canonicalization only within its resource bounds. Review entailment changes on enumerated competency and compatibility cases in addition to asserted deltas.

| Operation | Preconditions and effect |
|---|---|
| Add | Add an owned declaration, axiom, label or scoped rule with reviewed evidence. Deduplicate by semantic key and retain all valid support links. |
| Correct or resolve conflict | Atomically replace explicit old value or axiom with new typed object and link reasons, support and reviewed source authority. Concurrent disagreement pauses acceptance. |
| Remove | Verify exact old axiom against baseline and show why remaining support is insufficient. Report any retained entailments through alternate premises. |
| Rename or deprecate | Keep IRI for label-only change. Replace the exact term in its language bucket and retain valid alternative labels and unrelated definitions. Deprecation preserves identifier, marks it deprecated and may add successor guidance. |
| Split or merge | Allocate successor identities as reviewed, preserve predecessor provenance and publish guards and explicit data migration. Neither split descendants nor merged concepts automatically receive equivalent-class axioms. |
| Upgrade reference | Review locked artifact revisions and full closure changes. Recompute affected imports, alignments, inferences, shapes and downstream contracts. |

Use reverse indexes from source versions and authority decisions to claims, from claims/axioms to derived conclusions and from those to tests and consumers. Re-evaluate changed or expired evidence and support alternatives. An omitted clause is a review signal. An explicit withdrawal or scoped supersession changes evidentiary eligibility at the applicable date. Preserve support from unrelated valid sources. For deletion required by policy or law, remove restricted originals, derived blobs, span text, embeddings, caches and backups according to approved retention rules. Keep minimum permitted disposition metadata and non-sensitive identifiers where authorized, including replacing or removing hashes if sensitive. Reissue affected release artifacts if required and record rebuild limitations. Escalate irreproducible historical releases to the owner. Source access restrictions propagate to review screens, logs, exports, retrieval and derived products where required by policy.

Review states progress from extracted to unverified, reviewed-supported, rejected or abstained, and approved-for-release. Previously approved claims can become disputed, superseded or withdrawn. Domain reviewers own source applicability and scope. Ontology maintainers own axiom semantics and identity. Release owners verify scope and test receipts. Restriction changes, mappings with inference impact, removals, splits and merges require both domain and ontology approval. Manual Turtle edits pass through semantic diff and typed change proposal. Disallowed edits remain drafts.

Use recoverable jobs keyed by source hashes, config and model version. Persist per-stage state, record attempts and use bounded exponential backoff for transient failures. An exhausted or missing model yields incomplete status and a visible queue. Serialize publication per target. In one DB transaction verify current base revision and checked digests, insert the immutable release, update the head and record an outbox entry keyed by release ID. Stage verified blobs durably before the transaction. Retry idempotently, reconcile staged orphan artifacts after a grace period and verify the pointer after restart. Compare stale proposals before rebasing, rerun affected gates and renew approvals. Keep a history of version IRIs, declared compatibility and consumer-specific migration state. Roll back by a recorded promotion of an earlier validated release after checking current authority, erasure and consumer constraints. Rebuild graphs from approved IR and lockfiles. Preserve raw model output where permitted since rerunning a model is not reproducible rebuilding.

Start with a filesystem plus SQLite when one writable host and a local disk can support the workload. Require durable writes, backups, restore drills and outbox replay. Move to durable queues with leases, shared transactions and leased workers when independent processes, multi-host redundancy or operational deadlines require them. Ontology release succeeds independently of indexing and embedding. Consumer workers use idempotent release-ID updates, verify the target pointer and retain lag/failure status. Consumers requiring synchronized access read an explicit ready pointer. Replay the outbox or rebuild from the pinned release to recover.

Track coverage by format, manual extraction overrides, source faithfulness in sampled adjudications, calibration drift, conflicts by age and authority, blocked gates by reason, queue age, late publication and consumer lag. Source owner handles evidence issues, model steward owns drift and provider changes, ontology maintainer owns gates and reviewer lead owns backlog. Rerun regression suites on source/policy changes, new imports, compiler/engine/model updates and monitored drift. Track reviewed throughput before setting any service objective.

## Worked maintenance example

1. The initial synthetic manual places “A Restricted Permit is a Permit” in the middle of a long source. The chunk ledger schedules that span. The candidate becomes a declaration and a subclass axiom. The schedule adds a separate review claim with an effective date of 1 January 2027 and a training exception. The advice disagrees. The domain owner records the schedule as authoritative for the relevant scope and retains the dissent.
2. Review rejects a test candidate saying RestrictedPermit is Prohibited even though it cites the real sentence. In the full model this also makes the class unsatisfiable if Permit and Prohibited are disjoint. Parsing and source review answer different questions. For the first release, the team approves the scoped claim and unchanged taxonomy after all required gates.
3. The revised manual renames the concept Controlled Permit. The reviewer keeps the IRI and changes the English label. The revised schedule changes the effective date of the relevant rule to 1 March 2027 and preserves training permits as an exception. In production, the authority decision must explicitly establish the transition interval and whether the earlier schedule still governs earlier cases. The advisory withdrawal targets the advice and has its own effective date.
4. The dependency index identifies the taxonomy, rule and advice for review. The synthetic fixture removes an invalid candidate and approves the corrected payload. It rejects an edited payload with the old approval and rejects a second proposal on the stale baseline. A simulated interruption after staging leaves the old pointer usable. Retrying the valid payload publishes and verifies the new version. Rollback restores the old pointer in the fixture. Production rollback also checks authority, erasure and consumers.
5. A separate synthetic split retires Access Pass in favor of Residential Pass and Contractor Pass. Review both new class memberships and publish the migration together with a deprecated predecessor. Historical instances need independent classification or manual review.

## Staged integration and readiness

| Stage and functional component | Delivery and acceptance | Rollback and unknowns |
|---|---|---|
| 0 · Source conversion and context | Stamp original and normalized digests, coverage manifests and correct format status. Fixture demonstrates head/tail loss. Validate spans against real PDFs and fail on unsupported types. | Keep old conversion view during migration. Actual helper output, OCR coordinates and legacy formats need inspection. |
| 1 · Review and generation | Parallel candidate records and evidence spans, nonpublishing shadow runs from typed extraction. Show unresolved OCR, conflicts, evidence withdrawals and every covered unit. Migrate existing drafts as legacy unverified and request review. | Hide new drafting route while preserving captured evidence and immutable existing drafts. UI event/API details are unknown. |
| 2 · Compiler and independent gates | Replace additive publication with typed operations and one compiler. Run closure, profile, reasoner, shape, CQ, source and compatibility gates against pinned effective graphs. Reject missing/failing gates, stale targets and unsafe annotation replacement. | Disable publishing if new gate path fails. Keep the previous validated ontology available. Baseline/Turtle editor mapping and historical release artifacts need inspection. |
| 3 · Release and truth maintenance | Stage immutable artifacts, transact pointers and outbox, migrate old manifests with digest and version reconciliation. Test crash at each boundary, concurrent CAS, authorization, retained-language annotations and consumer replay. | Repoint through approved promotion and replay the outbox. Preserve saved-only and dedup behavior. Existing persistence durability and data invariants need inspection. |
| 4 · Pilot and expansion | Independent adjudication across document families, import modules and change types. Verify reliability, reviewer effort, p95 runtime/cost, operational recovery and authorization before expanding. | Freeze model/format changes and restore the previous verified config or release. |

| Readiness | Status |
|---|---|
| Coverage/negative evidence fixture, bounded timeout, saved-candidate binding, stale baseline, staged interruption and rollback | Demonstrated in the standalone simulation. The evidence oracle is a fixture and publication performs single-process file operations. |
| Real local RDF, SHACL, SPARQL, profile and reasoning execution | See evaluation README and raw gate output. Production deployment still requires full CI qualification and engine conformance cases. |
| Production ingestion authority, typed compiler, full release gates, dependency/ACL controls, crash durability and human workflow | Designed, unimplemented. |
| Model comparisons, calibrated thresholds, held-out representative performance and observed reviewer workload | Blocked on approved model runs, a larger corpus and independent experts. |
| OCR automation for difficult pages, multilingual coverage, transparent split/merge migration automation, distributed workers | Deferred pending demonstrated workload and risk. |

### Pilot acceptance

Hard constraints proposed for the pilot are complete in-scope processing or explicit held items, zero unreviewed source-bearing release claims, verified hashes and import closure, no failed mandatory gate, no unapproved breaking change and successful restore/replay drills. These are release requirements, not measured extraction quality. For extraction quality, set category and risk-specific precision/recall limits with the owner after independently annotated calibration data. Measure uncertainty intervals over document families and runs. Prefer abstention and review queue control when high-impact categories are sparse. Reserve a blinded held-out family split and a versioned acceptance suite before evaluating model improvements. Tune neither cutoffs nor prompts on that held-out set.

Companion files include the executable fixture suite, raw gate report, opt-in model driver and independent scoring script. No private material was used and no model provider received the synthetic corpus during this research.
