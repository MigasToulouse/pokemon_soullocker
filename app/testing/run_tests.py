"""Runs the four types of test at the same time and makes their reports, in app/testing/reports:

    reports/index.html                  summary: every type, the coverage of all of them together and the findings
    reports/<type>/report.html          each test of that type, with what failed
    reports/<type>/coverage/index.html  the lines of the program that type goes through, and the ones it doesn't
    reports/coverage/index.html         the same, with every type together

They're part of the project, as evidence of the tests: commit them with the code they tested. The folders of the
computer are replaced in them by [project], [copy] and [home], so they don't show the name of its user.

Use: uv run --group test python app/testing/run_tests.py [type ...]       (without types, all of them)"""
import datetime
import getpass
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ElementTree
from concurrent.futures import ThreadPoolExecutor

TESTS = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(os.path.dirname(TESTS))
REPORTS = os.path.join(TESTS, "reports")
GOAL = 100              # coverage wanted, in %
TYPES = {
    "unit_testing": "Every function works in normal conditions",
    "integration_testing": "The player's workflow, from init_run to end_run",
    "errorhandling_testing": "Wrong answers and broken or missing files: the program recovers, or stops saying why",
    "security_testing": "The program only changes its own files, and can't be made to reach the rest of the computer",
}
# What only integration_testing runs: whole flows, put together from the functions that unit_testing calls one by one
ENTRY_POINTS = {"app/__main__.py": {"run", "script"}, "app/cli.py": {"main"},
                **{f"app/dev_commands/{name}.py": {"run"} for name in ("init", "install_dependencies", "build_docsite",
                                                                     "clean_project")},
                **{f"app/modes/{name}.py": {"run"} for name in ("init_run", "box", "gym_start", "gym_finish",
                                                                 "encounters", "switch_run", "end_run")}}


def run_type(name):
    """Runs one type with its own reports. Returns its results."""
    folder = os.path.join(REPORTS, name)
    shutil.rmtree(folder, ignore_errors=True)
    os.makedirs(folder)
    command = [sys.executable, "-m", "pytest", os.path.join(TESTS, name), "-q", "-p", "no:cacheprovider", "-rfEX",
               "--cov", f"--cov-report=html:{os.path.join(folder, 'coverage')}",
               f"--cov-report=json:{os.path.join(folder, 'coverage.json')}",
               f"--junitxml={os.path.join(folder, 'results.xml')}", "-o", f"junit_suite_name={name}",
               f"--html={os.path.join(folder, 'report.html')}", "--self-contained-html"]
    env = {**os.environ, "COVERAGE_FILE": os.path.join(folder, ".coverage"), "SOULLOCKER_TEST_TYPE": name,
           "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8"}
    start = time.time()
    result = subprocess.run(command, cwd=PROJECT, env=env, capture_output=True, text=True, encoding="utf-8",
                            errors="replace")
    with open(os.path.join(folder, "output.txt"), "w", encoding="utf-8") as f:
        f.write(result.stdout + result.stderr)
    return {"name": name, "code": result.returncode, "seconds": time.time() - start, **results(folder)}


def results(folder):
    """What pytest and coverage saved: counts, findings and coverage."""
    found = {"tests": 0, "failed": 0, "errors": 0, "skipped": 0, "findings": [], "failures": [], "coverage": None,
             "functions": 0, "not_called": []}
    try:
        suite = ElementTree.parse(os.path.join(folder, "results.xml")).getroot().find("testsuite")  # noqa: S314 (written by pytest)
    except (OSError, ElementTree.ParseError):
        return found
    for case in suite.iter("testcase"):
        test = f"{case.get('classname', '').split('.')[-1]}::{case.get('name')}"
        found["tests"] += 1
        skipped, failure = case.find("skipped"), case.find("failure")
        if skipped is not None and skipped.get("type") == "pytest.xfail":
            found["findings"].append((test, skipped.get("message", "").replace("reason: ", "", 1)))
        elif skipped is not None:
            found["skipped"] += 1
        elif failure is not None or case.find("error") is not None:
            found["failed" if failure is not None else "errors"] += 1
            problem = failure if failure is not None else case.find("error")
            found["failures"].append((test, problem.get("message", "")))
    try:
        with open(os.path.join(folder, "coverage.json"), encoding="utf-8") as f:
            report = json.load(f)
        found["coverage"] = report["totals"]["percent_covered"]
        for file, info in report["files"].items():
            for function, lines in info["functions"].items():
                if function and lines["summary"]["num_statements"]:      # "" is the module's own lines
                    found["functions"] += 1
                    if not lines["summary"]["covered_lines"]:
                        found["not_called"].append((file.replace(os.sep, "/"), function))
    except (OSError, ValueError, KeyError):
        pass
    return found


def functions(r):
    """Called / all the functions of the program, as text."""
    return f"{r['functions'] - len(r['not_called'])}/{r['functions']}" if r["functions"] else "-"


def missed_by_unit(done):
    """The functions that unit_testing should call and doesn't: all but the entry points."""
    return [(file, name) for r in done if r["name"] == "unit_testing" for file, name in r["not_called"]
            if name not in ENTRY_POINTS.get(file, ())]


def combined_coverage(names):
    """The coverage of these types together: ({file: (%, missing lines)}, total %), and its report."""
    data = [os.path.join(REPORTS, name, ".coverage") for name in names]
    data = [path for path in data if os.path.exists(path)]
    if not data:
        return {}, None
    target = os.path.join(REPORTS, ".coverage")
    coverage = [sys.executable, "-m", "coverage"]
    quiet = {"cwd": PROJECT, "capture_output": True}
    subprocess.run(coverage + ["combine", "--keep", f"--data-file={target}"] + data, **quiet)
    subprocess.run(coverage + ["html", f"--data-file={target}", "-d", os.path.join(REPORTS, "coverage"),
                               "--title=Coverage of every type of test"], **quiet)
    json_file = os.path.join(REPORTS, "coverage.json")
    subprocess.run(coverage + ["json", f"--data-file={target}", "-o", json_file], **quiet)
    try:
        with open(json_file, encoding="utf-8") as f:
            report = json.load(f)
    except (OSError, ValueError):
        return {}, None
    files = {name.replace(os.sep, "/"): (info["summary"]["percent_covered"], info["missing_lines"])
             for name, info in report["files"].items()}
    return files, report["totals"]["percent_covered"]


# ---------- the summary ----------
STYLE = """
body { font-family: system-ui, sans-serif; margin: 2em auto; max-width: 1100px; color: #1d2a22; padding: 0 1em; }
h1 { color: #225a37; } h2 { color: #225a37; margin-top: 1.6em; }
table { border-collapse: collapse; width: 100%; margin: .6em 0; }
th, td { border: 1px solid #d5e2d9; padding: .45em .7em; text-align: left; vertical-align: top; }
th { background: #225a37; color: white; } tr:nth-child(even) td { background: #f4f8f5; }
.ok { color: #1a7f37; font-weight: bold; } .bad { color: #c62828; font-weight: bold; }
.low { color: #b26a00; font-weight: bold; } .note { color: #5a6b60; } code { font-size: .95em; }
.bar { background: #e5ece7; height: .7em; width: 9em; display: inline-block; border-radius: 4px; }
td code { word-break: break-all; }
.bar span { background: #2e8b57; height: 100%; display: block; border-radius: 4px; }
"""


def percent(value):
    if value is None:
        return '<span class="note">-</span>'
    kind = "ok" if value >= GOAL else "low"
    return (f'<span class="bar"><span style="width:{value:.0f}%"></span></span> '
            f'<span class="{kind}">{value:.1f}%</span>')


def summary(done, files, total):
    escape = html.escape
    rows = []
    for r in done:
        state = "ok" if r["code"] == 0 else "bad"
        passed = r["tests"] - r["failed"] - r["errors"] - r["skipped"] - len(r["findings"])
        rows.append(
            f'<tr><td><b>{escape(r["name"])}</b><br><span class="note">{escape(TYPES[r["name"]])}</span></td>'
            f'<td class="{state}">{"Passed" if state == "ok" else "Failed"}</td><td>{r["tests"]}</td><td>{passed}</td>'
            f'<td class="{"bad" if r["failed"] + r["errors"] else ""}">{r["failed"] + r["errors"]}</td>'
            f'<td>{len(r["findings"])}</td><td>{r["seconds"]:.0f} s</td><td>{functions(r)}</td>'
            f'<td>{percent(r["coverage"])}</td>'
            f'<td><a href="{r["name"]}/report.html">tests</a> · <a href="{r["name"]}/coverage/index.html">coverage</a>'
            "</td></tr>")
    tests = sum(r["tests"] for r in done)
    failed = [(r["name"], test, message) for r in done for test, message in r["failures"]]
    findings = [(r["name"], test, reason) for r in done for test, reason in r["findings"]]
    lacking = sorted(((name, value, missing) for name, (value, missing) in files.items() if value < GOAL),
                     key=lambda item: item[1])

    def table(headers, body):
        return ("<table><tr>" + "".join(f"<th>{h}</th>" for h in headers) + "</tr>" + "".join(body) + "</table>")

    parts = [
        f"<h1>Tests of Pokémon Soullocker</h1><p class='note'>{datetime.datetime.now():%Y-%m-%d %H:%M}, Python "
        f"{sys.version.split()[0]}, {tests} tests. Coverage goal: {GOAL}%.</p>",
        "<h2>By type</h2>",
        table(["Type", "Result", "Tests", "Passed", "Failed", "Findings", "Time", "Functions called", "Coverage",
               "Reports"], rows),
        f"<p><b>Coverage of every type together:</b> {percent(total)} · "
        f"<a href='coverage/index.html'>report</a></p>",
        "<p class='note'>Unit testing calls every function, except the entry points, which only run the others "
        "together: " + ", ".join(f"<code>{escape(file)}</code> ({', '.join(sorted(names))})"
                                 for file, names in ENTRY_POINTS.items()) + ". Integration testing runs them.</p>",
    ]
    missed = missed_by_unit(done)
    if missed:
        parts += ["<h2 class='low'>Functions unit testing doesn't call</h2>", table(["File", "Function"], [
            f"<tr><td><code>{escape(file)}</code></td><td><code>{escape(name)}</code></td></tr>"
            for file, name in missed])]
    if failed:
        parts += ["<h2 class='bad'>Failed</h2>", table(["Type", "Test", "Why"], [
            f"<tr><td>{escape(t)}</td><td><code>{escape(n)}</code></td><td>{escape(m[:300])}</td></tr>"
            for t, n, m in failed])]
    parts += ["<h2>Findings</h2><p class='note'>Problems of the program that a test has found and that aren't fixed "
              "yet. The test is expected to fail: when it passes, the problem was fixed, and the test is marked as an "
              "error so that the finding is removed.</p>",
              table(["Type", "Test", "Problem"], [
                  f"<tr><td>{escape(t)}</td><td><code>{escape(n)}</code></td><td>{escape(m)}</td></tr>"
                  for t, n, m in findings]) if findings else "<p class='ok'>None.</p>"]
    if lacking:
        parts += [f"<h2>Below {GOAL}%</h2><p class='note'>The files of the program that the tests don't go through "
                  "completely, with every type together, from the lowest.</p>",
                  table(["File", "Coverage", "Lines not tested"], [
                      f"<tr><td><code>{escape(name)}</code></td><td>{percent(value)}</td>"
                      f"<td>{escape(', '.join(map(str, missing[:25])))}{' ...' if len(missing) > 25 else ''}</td></tr>"
                      for name, value, missing in lacking])]
    with open(os.path.join(REPORTS, "index.html"), "w", encoding="utf-8") as f:
        f.write(f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><title>Tests of Pokémon Soullocker"
                f"</title><style>{STYLE}</style></head><body>{''.join(parts)}</body></html>")


def save_summary(done, files, total):
    """The summary as data, for the page of the website (doc/doc_site/hooks.py)."""
    data = {
        "date": f"{datetime.datetime.now():%Y-%m-%d %H:%M}", "python": sys.version.split()[0], "goal": GOAL,
        "types": [{"name": r["name"], "about": TYPES[r["name"]], "passed": r["code"] == 0, "tests": r["tests"],
                   "failed": r["failed"] + r["errors"], "findings": len(r["findings"]), "seconds": round(r["seconds"]),
                   "functions": functions(r), "coverage": r["coverage"]} for r in done],
        "coverage": total,
        "findings": [{"type": r["name"], "test": test, "problem": reason}
                     for r in done for test, reason in r["findings"]],
        "failed": [{"type": r["name"], "test": test, "why": message[:300]}
                   for r in done for test, message in r["failures"]],
        "below_goal": [{"file": name, "coverage": value, "lines": missing}
                       for name, (value, missing) in sorted(files.items()) if value < GOAL],
    }
    with open(os.path.join(REPORTS, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def without_folders(text):
    """The text with the folders of this computer replaced: they include the name of its user. Paths can be written
    with one, two or four backslashes, depending on how many times the report escaped them."""
    def forms(path):
        return [path.replace("\\", "\\" * n) for n in (4, 2, 1)] + [path.replace("\\", "/")]

    copy = r"soullocker_tests_[a-z0-9_]+(?:\\{1,4}|/)project"
    for path, name in ((PROJECT, "[project]"), (tempfile.gettempdir(), "[temp]"), (os.path.expanduser("~"), "[home]")):
        for form in forms(os.path.realpath(path)) + forms(path):
            text = re.sub(re.escape(form) + r"(?:\\{1,4}|/)" + copy, "[copy]", text, flags=re.IGNORECASE)
            text = re.sub(re.escape(form), name, text, flags=re.IGNORECASE)
    text = re.sub(copy, "[copy]", text)
    # any other folder of a user, also when pytest has shortened it (the name cut, with ... after it)
    text = re.sub(r"(?i)\b([a-z]:(?:\\{1,4}|/)Users(?:\\{1,4}|/))(?!\[)[^\\/\s'\"&<>]+", r"\1[user]", text)
    user = getpass.getuser()
    return re.sub(re.escape(user), "[user]", text, flags=re.IGNORECASE) if len(user) > 2 else text


def clean(folder):
    """Leaves the reports ready to be committed: without the folders of this computer, and without the .gitignore
    that coverage writes in its reports to keep them out of git."""
    for path, _, names in os.walk(folder):
        for name in names:
            file = os.path.join(path, name)
            if name == ".gitignore":
                os.remove(file)
            elif name.endswith((".html", ".xml", ".txt", ".json", ".js")):
                with open(file, encoding="utf-8", errors="surrogateescape") as f:
                    text = f.read()
                cleaned = without_folders(text)
                if cleaned != text:
                    with open(file, "w", encoding="utf-8", errors="surrogateescape", newline="") as f:
                        f.write(cleaned)


def main(chosen):
    unknown = [name for name in chosen if name not in TYPES]
    if unknown:
        sys.exit(f"Unknown type: {', '.join(unknown)}. They are: {', '.join(TYPES)}")
    names = chosen or list(TYPES)
    os.makedirs(REPORTS, exist_ok=True)
    print(f"Running {', '.join(names)}...", flush=True)
    with ThreadPoolExecutor(len(names)) as pool:
        done = list(pool.map(run_type, names))
    files, total = combined_coverage(names)
    summary(done, files, total)
    save_summary(done, files, total)
    clean(REPORTS)
    for r in done:
        result = "passed" if r["code"] == 0 else "FAILED"
        coverage = f"{r['coverage']:.1f}%" if r["coverage"] is not None else "-"
        print(f"  {r['name']:<24}{result:<8}{r['tests']:>5} tests  {len(r['findings']):>3} findings  "
              f"functions {functions(r):>7}  coverage {coverage:>6}  {r['seconds']:.0f} s")
    print(f"  {'all together':<24}{'':<8}{'':>5}{'':>21}{'':>19}coverage {total or 0:>5.1f}%")
    missed = missed_by_unit(done)
    if missed:
        print("\nFunctions unit_testing doesn't call: " + ", ".join(f"{file}:{name}" for file, name in missed))
    print(f"\nSummary: {os.path.relpath(os.path.join(REPORTS, 'index.html'), PROJECT)}")
    return 1 if any(r["code"] for r in done) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
