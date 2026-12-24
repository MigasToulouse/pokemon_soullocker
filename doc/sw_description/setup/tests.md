# Tests

Only for changing the program's code. The tests use the program by themselves and check that it does what it should. They're in `app/testing/`, run with [pytest](https://docs.pytest.org/), and there are four types.

| Type | Folder | What it checks |
|---|---|---|
| Unit | `unit_testing` | Every function works in normal conditions, called on its own |
| Integration | `integration_testing` | The player's workflow with the program, from `init_run` to `end_run` |
| Error handling | `errorhandling_testing` | Wrong answers and broken, missing or locked files: the program recovers, or stops saying why if it can't go on |
| Security | `security_testing` | The program only changes its own files, and nothing typed or downloaded can make it reach the rest of the computer |

## Run them

With [uv installed](uv.md), from the project folder:

| To | Do |
|---|---|
| Run every type and make the reports | `uv run --group test python app/testing/run_tests.py` |
| Only some types | `uv run --group test python app/testing/run_tests.py unit_testing security_testing` |
| Only the tests with a word in their name, without reports | `uv run --group test pytest -k tribute` |

The four types run at the same time, in about 35 seconds. Each line says how many tests passed, the findings, the functions called and the coverage. Run them after every change, before the commit, as well as the check of the [code style](code-style.md).

## The reports

They're made in `app/testing/reports`, and they're part of the project, as evidence of the tests: commit them with the code they tested. Each run makes them again. The folders of your computer are replaced in them by `[project]`, `[copy]` and `[home]`, so they don't show your user name.

| File | What it has |
|---|---|
| `index.html` | The summary: each type, the functions it calls, the coverage of all of them together, the findings and the files below 100% |
| `<type>/report.html` | Each test of that type, with its case (the first paragraph of its docstring), and the details of what failed |
| `<type>/coverage/index.html` | The lines of the program that type goes through, and the ones it doesn't |
| `coverage/index.html` | The same, with every type together |
| `summary.json` | The summary as data: the website makes its page of [test results](../test_results.md) from it. Build the website again after the tests, so it shows the last run. |

**The coverage goal is 100%:** every line of the program, with every type together. The summary lists the files that are below it, with the lines that no test reaches.

**Unit testing calls every function,** except the entry points: the `run()` of each mode and dev command, `cli.main` and `__main__.run` and `script`. They only put the other functions together, so integration testing runs them, as the player does. They are listed in `ENTRY_POINTS`, in `run_tests.py`, and the summary lists any other function that unit testing doesn't call. Each type alone covers part of the lines: unit testing doesn't go through the errors, which error handling tests, nor the checks of security testing.

## Findings

A **finding** is a problem of the program that a test has found and that isn't fixed yet. The test is written as it should be, and marked as expected to fail, with the reason:

```python
@pytest.mark.xfail(strict=True, reason="Finding: ...")
```

So the tests still pass, and the summary lists the findings. When the program is fixed, the test passes and `strict` makes it count as a failure: that's the moment to remove the mark.

## How they work

- **A copy of the program:** `conftest.py` copies `app/`, without the tests, to a temporary folder, deleted at the end, so your runs are never touched.
- **No internet:** a small made-up image takes the place of every download. A test can change what an address gives, or make it fail.
- **No questions:** a test gives the answers the player would type. A question it didn't expect is an error.
- **A pretend computer,** for the code that starts other programs: Python, uv, pip, PowerShell and MkDocs answer as the real ones do, from what the computer has (`.venv` or not, a uv of another version, no internet, a PowerShell blocked by a company...), and change it as they would. Each test says first what the computer has.
- **Real cases only:** a test sets up something that can happen, and checks what the program does then. It never changes the program to reach a line. A line that no real case reaches is a sign of dead code.
- **A guard,** for the security tests: while the program runs, Python tells it about every file written, renamed or deleted and every program started (PEP 578). The tests check that they're all in the folders the program may change.

## What they don't check

- **The real downloads:** if a website changes or stops working, the tests still pass.
- **If the images look good:** look at them after changing the design.
- **The launchers,** and the real installations: those are tried by hand. The tests use the pretend computer.

## Add a test

Write a function called `test_...` in the file of its type, or a new `test_<name>.py`. Every file name must be different from the ones in the other folders. When you fix a bug, add a test that fails without the fix.

pytest, pytest-cov and pytest-html are in the group `test` of the [packages](packages.md). The program never installs them or offers them.
