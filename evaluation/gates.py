"""Run external semantic engines when installed, plus standard-library lifecycle fixtures."""
import argparse
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import time

from corpus import BASE, IMPORT, INITIAL, PREFIXES, QUERY, REVISED, SHAPES, SOURCES, digest, direct_context, windows

FOCUS = "https://example.invalid/permit#RestrictedPermit"
PROPERTY = "https://example.invalid/permit#review"
NEW_SCOPE = {"subject": FOCUS, "effective": "2027-03-01", "except": "TrainingPermit", "authority": "schedule"}
OLD_SCOPE = {**NEW_SCOPE, "effective": "2027-01-01"}

def resolve_imports(graph, catalog, loaded=None):
    from rdflib import Graph, OWL
    loaded = set() if loaded is None else loaded
    for _, _, iri in list(graph.triples((None, OWL.imports, None))):
        if iri in loaded:
            continue
        raw, checksum = catalog[str(iri)]
        if digest(raw) != checksum:
            raise ValueError("import digest mismatch")
        loaded.add(iri)
        dependency = Graph().parse(data=raw, format="turtle")
        resolve_imports(dependency, catalog, loaded)
        graph += dependency
    return graph

def publish(root, expected, candidate, approved, interrupt=False):
    """Single-process CAS fixture. Real interprocess locking and power-loss tests remain open."""
    pointer = root / "current"
    version = digest(candidate)
    if pointer.read_text() != expected:
        raise ValueError("stale baseline")
    if version != approved:
        raise ValueError("approval invalidated")
    (root / version).write_text(candidate)
    if interrupt:
        raise InterruptedError("after staging, before pointer")
    pending = root / "current.new"
    pending.write_text(version)
    os.replace(pending, pointer)
    return version

def lifecycle(root):
    original = json.dumps({"graph": BASE, "scope": OLD_SCOPE}, sort_keys=True)
    original_id = digest(original)
    (root / original_id).write_text(original)
    (root / "current").write_text(original_id)
    deps = {"taxonomy": {"manual-v1"}, "rule": {"schedule-v1"}, "advice": {"advice-v1"}, "unrelated": {"annex-0"}}
    changed = {"manual-v1", "schedule-v1", "advice-v1"}
    affected = sorted(key for key, supports in deps.items() if supports & changed)
    assert affected == ["advice", "rule", "taxonomy"]
    graph = BASE.replace('"Restricted Permit"@en', '"Controlled Permit"@en')
    candidate = json.dumps({"graph": graph, "scope": NEW_SCOPE}, sort_keys=True)
    version = digest(candidate)
    assert NEW_SCOPE["except"] in SOURCES["schedule-v2"].replace("training permits", "TrainingPermit")
    for name, operation, error in [
        ("edited", lambda: publish(root, original_id, candidate + " ", version), ValueError),
        ("interrupted", lambda: publish(root, original_id, candidate, version, True), InterruptedError),
    ]:
        try:
            operation()
        except error:
            assert (root / "current").read_text() == original_id, name
        else:
            raise AssertionError(name)
    assert publish(root, original_id, candidate, version) == version
    try:
        publish(root, original_id, candidate, version)
    except ValueError as exc:
        assert str(exc) == "stale baseline"
    else:
        raise AssertionError("concurrent proposal must rebase")
    assert json.loads((root / version).read_text())["scope"] == NEW_SCOPE
    assert publish(root, version, original, original_id) == original_id
    return {"affected": affected, "rejected_edit": True, "interrupted_then_retried": True,
            "stale_rejected": True, "rollback_verified": True, "published": version}

def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--robot-jar", type=Path)
    cli.add_argument("--out", type=Path, default=Path("results.json"))
    args = cli.parse_args()
    results = {}
    started = time.perf_counter()

    def run(name, expected, test):
        clock = time.perf_counter()
        try:
            status, detail = test()
        except ModuleNotFoundError as exc:
            status, detail = "blocked", str(exc)
        except subprocess.TimeoutExpired as exc:
            status, detail = "timeout", {"deadline_seconds": round(exc.timeout, 3)}
        except Exception as exc:
            status, detail = "error", repr(exc)
        results[name] = {"expected": expected, "actual": status, "detail": detail,
                         "seconds": round(time.perf_counter() - clock, 4)}

    def coverage():
        text = direct_context(INITIAL)
        scans = list(windows(INITIAL))
        covered = {}
        for key, start, end, _ in scans:
            assert start <= covered.get(key, 0)
            covered[key] = max(covered.get(key, 0), end)
        assert all(covered[key] == len(SOURCES[key]) for key in INITIAL)
        assert "A Restricted Permit is a Permit." not in text
        assert any("A Restricted Permit is a Permit." in chunk for _, _, _, chunk in scans)
        assert "A Transit Pass is a Visitor Pass." not in text
        assert any(key == "last-v1" and "A Transit Pass is a Visitor Pass." in chunk for key, _, _, chunk in scans)
        return "pass", {"initial_documents": len(INITIAL), "revised_documents": len(REVISED),
                        "source_characters": sum(covered.values()), "direct_context_characters": len(text),
                        "scheduled_windows": len(scans), "all_characters_scheduled": True}

    def evidence():
        exact = "A Restricted Permit is a Permit."
        source = SOURCES["manual-v1"]
        start = source.index(exact)
        assert source[start:start + len(exact)] == exact
        proposed = ("RestrictedPermit", "subClassOf", "Prohibited")
        reviewed = ("RestrictedPermit", "subClassOf", "Permit")
        # Fixture review decision. Byte equality alone cannot prove support.
        return ("pass" if proposed == reviewed else "fail"), {"same_quote": exact, "proposed": proposed}

    def parse(raw):
        from rdflib import Graph
        from rdflib.plugins.parsers.notation3 import BadSyntax
        try:
            graph = Graph().parse(data=raw, format="turtle")
        except BadSyntax as exc:
            return "fail", str(exc)
        return "pass", len(graph)

    def check_import(available):
        from rdflib import Graph
        raw = BASE + "<https://example.invalid/permit> owl:imports <https://example.invalid/reference> ."
        graph = Graph().parse(data=raw, format="turtle")
        catalog = {"https://example.invalid/reference": (IMPORT, digest(IMPORT))} if available else {}
        try:
            return "pass", len(resolve_imports(graph, catalog))
        except KeyError as exc:
            return "incomplete", str(exc)

    def shapes(data):
        from rdflib import Graph, Namespace, RDF
        from pyshacl import validate
        graph = Graph().parse(data=BASE + data, format="turtle")
        focus_count = len(set(graph.subjects(RDF.type, Namespace("https://example.invalid/permit#").RestrictedPermit)))
        conforms, _, report = validate(graph, shacl_graph=Graph().parse(data=SHAPES, format="turtle"),
                                       inference="none", do_owl_imports=False)
        return ("incomplete" if focus_count == 0 else "pass" if conforms else "fail",
                {"conforms": conforms, "explicit_fixture_focus_count": focus_count, "report": report})

    def query(raw):
        from rdflib import Graph
        answer = Graph().parse(data=raw, format="turtle").query(QUERY).askAnswer
        return ("pass" if answer is True else "fail"), {"answer": answer, "query": QUERY}

    def reason(raw, import_conflict=False):
        if not args.robot_jar or not args.robot_jar.is_file():
            return "blocked", "Supply the pinned ROBOT JAR with --robot-jar"
        if import_conflict:
            from rdflib import Graph, URIRef, OWL
            graph = Graph().parse(data=raw, format="turtle")
            graph = resolve_imports(graph, {"https://example.invalid/reference": (IMPORT, digest(IMPORT))})
            graph.remove((None, OWL.imports, None))
            graph.remove((URIRef("https://example.invalid/reference"), None, None))
            raw = graph.serialize(format="turtle")
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "candidate.ttl"
            source.write_text(raw)
            result = subprocess.run(["java", "-Xmx1024m", "-jar", str(args.robot_jar.resolve()),
                                     "reason", "--reasoner", "hermit", "--input", str(source),
                                     "--output", str(Path(tmp) / "out.owl")],
                                    capture_output=True, text=True, timeout=60)
            log = result.stdout + result.stderr
            semantic_failure = any(marker in log.lower() for marker in ("incoherent", "inconsistent", "unsatisfiable"))
            status = "pass" if result.returncode == 0 else "fail" if semantic_failure else "error"
            return status, {"exit": result.returncode, "log": log.replace(tmp, "<fixture-tmp>")}

    def profile():
        if not args.robot_jar or not args.robot_jar.is_file():
            return "blocked", "Supply the pinned ROBOT JAR with --robot-jar"
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "candidate.ttl"
            source.write_text(BASE)
            report = Path(tmp) / "profile.txt"
            process = subprocess.run(["java", "-Xmx1024m", "-jar", str(args.robot_jar.resolve()),
                                      "validate-profile", "--profile", "DL", "--input", str(source),
                                      "--output", str(report)],
                                     capture_output=True, text=True, timeout=60)
            return ("pass" if process.returncode == 0 else "error"), {
                "exit": process.returncode,
                "log": (process.stdout + process.stderr).replace(tmp, "<fixture-tmp>"),
                "report": report.read_text().replace(tmp, "<fixture-tmp>") if report.is_file() else None,
            }

    def timeout():
        subprocess.run([sys.executable, "-c", "import time; time.sleep(1)"], timeout=0.03, check=True)
        return "error", "expected timeout"

    run("coverage", "pass", coverage)
    run("unsupported_axiom_with_valid_quote", "fail", evidence)
    run("turtle_valid", "pass", lambda: parse(BASE))
    run("turtle_invalid", "fail", lambda: parse(PREFIXES + "ex:bad ["))
    run("pinned_import", "pass", lambda: check_import(True))
    run("missing_import", "incomplete", lambda: check_import(False))
    run("shacl_real_violation", "fail", lambda: shapes("ex:p a ex:RestrictedPermit ."))
    run("shacl_real_pass", "pass", lambda: shapes("ex:p a ex:RestrictedPermit ; ex:review ex:c ."))
    run("shacl_vacuous", "incomplete", lambda: shapes(""))
    run("competency_effective", "pass", lambda: query(BASE))
    run("competency_delta_only", "fail", lambda: query(PREFIXES + 'ex:RestrictedPermit rdfs:label "Controlled Permit" .'))
    conflict = "ex:RestrictedPermit rdfs:subClassOf ex:Prohibited ."
    run("owl2_dl_profile", "pass", profile)
    run("hermit_clean", "pass", lambda: reason(BASE))
    run("hermit_update_only", "pass", lambda: reason(PREFIXES + conflict))
    run("hermit_baseline_conflict", "fail", lambda: reason(BASE + conflict))
    imported = BASE.replace("ex:Permit owl:disjointWith ex:Prohibited .", "")
    imported += "<https://example.invalid/permit> owl:imports <https://example.invalid/reference> .\n" + conflict
    run("hermit_import_conflict", "fail", lambda: reason(imported, True))
    run("validator_timeout", "timeout", timeout)
    with tempfile.TemporaryDirectory() as temp:
        run("maintenance", "pass", lambda: ("pass", lifecycle(Path(temp))))
    packages = {}
    for name in ("rdflib", "pyshacl", "owlrl"):
        try:
            packages[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            packages[name] = None
    payload = {"python": platform.python_version(), "host": platform.platform(), "cpu_count": os.cpu_count(),
               "packages": packages, "results": results, "wall_seconds": round(time.perf_counter() - started, 4)}
    args.out.write_text(json.dumps(payload, indent=2) + "\n")
    print(json.dumps({name: row["actual"] for name, row in results.items()}, indent=2))
    return 1 if any(row["actual"] not in (row["expected"], "blocked") for row in results.values()) else 2 if any(
        row["actual"] == "blocked" for row in results.values()) else 0

if __name__ == "__main__":
    sys.exit(main())
