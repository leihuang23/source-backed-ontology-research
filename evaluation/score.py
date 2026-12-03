"""Independent provisional scoring of extraction outputs. Does not call any model."""
import argparse
import json
from pathlib import Path

from rdflib import Graph, Namespace, OWL, RDF, RDFS, URIRef
from corpus import GOLD

EX = Namespace("https://example.invalid/permit#")

def local(value):
    raw = str(value)
    return raw[len(str(EX)):] if isinstance(value, URIRef) and raw.startswith(str(EX)) else raw

def translate(value, phase):
    # Independently scored identity normalization. Raw IRI quality is reported separately.
    return "RestrictedPermit" if phase == "revision" and value == "ControlledPermit" else value

def claims(graph):
    for subject in graph.subjects(RDF.type, OWL.Class, unique=True):
        yield "class", local(subject), "Class"
    for subject, parent in graph.subject_objects(RDFS.subClassOf):
        yield "axiom", local(subject), "subClassOf:" + local(parent)
    for subject, rule in graph.subject_objects(EX.reviewRule):
        reviewer, effective, exception = (graph.value(rule, p) for p in (EX.reviewer, EX.effectiveFrom, EX.exceptClass))
        yield "relation", local(subject), f"review:{local(reviewer)}@{effective}!{local(exception)}"

def metrics(expected, observed):
    tp = len(expected & observed)
    return {"tp": tp, "fp": len(observed - expected), "fn": len(expected - observed),
            "precision": tp / len(observed) if observed else None, "recall": tp / len(expected) if expected else None}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    scores = {}
    for ttl in sorted(args.directory.glob("*.ttl")):
        _, phase, arm = ttl.stem.split("-")
        report = json.loads(ttl.with_suffix(".json").read_text())
        graph = Graph().parse(ttl, format="turtle")
        raw = set(claims(graph))
        normalized = {(kind, translate(subject, phase), obj) for kind, subject, obj in raw}
        gold = set(GOLD[phase])
        gold_claims = {item[:3] for item in gold}
        spans = {(kind, translate(subject, phase), obj, source, quote) for kind, subject, obj, source, quote, *_ in report["records"]}
        from corpus import INITIAL, REVISED, SOURCES, direct_context, windows
        ids = INITIAL if phase == "initial" else REVISED
        gold_sources = {(source, quote) for _, _, _, source, quote in gold}
        if arm == "direct":
            context = direct_context(ids)
            exposure = sum(quote in context for _, quote in gold_sources)
        else:
            fragments = list(windows(ids))
            exposure = sum(any(source == key and quote in chunk for key, _, _, chunk in fragments)
                           for source, quote in gold_sources)
        statuses = {kind: metrics({c for c in gold_claims if c[0] == kind},
                                 {c for c in normalized if c[0] == kind}) for kind in ("class", "relation", "axiom")}
        scores[ttl.stem] = {"status": report["run_status"], "by_kind": statuses,
                            "evidence_attribution": metrics(gold, spans) if arm != "direct" else None,
                            "out_of_provisional_gold_rate": len(normalized - gold_claims) / len(normalized) if normalized else None,
                            "unscored_triples": sum(p not in (RDF.type, RDFS.subClassOf, EX.reviewRule, EX.subject,
                                                             EX.reviewer, EX.effectiveFrom, EX.exceptClass) for _, p, _ in graph),
                            "gold_span_exposure": [exposure, len(gold_sources)],
                            "alignment_hits": sorted([list(c) for c in raw if c[1] in ("ControlledPermit", "RestrictedPermit")]),
                            "wrong_or_missing_reviewed_identity": phase == "revision" and
                                ("class", "RestrictedPermit", "Class") not in raw,
                            "reported_errors": len(report["errors"])}
    if not scores:
        parser.error("no extraction outputs to score")
    print(json.dumps(scores, indent=2))

if __name__ == "__main__":
    main()
