# Line Tracker

**Track source-code lines across file versions.**

[![Build](https://github.com/aydsman/comp3110-line-tracker/actions/workflows/build.yml/badge.svg?branch=main)](https://github.com/aydsman/comp3110-line-tracker/actions/workflows/build.yml)
[![Release](https://img.shields.io/github/v/release/aydsman/comp3110-line-tracker)](https://github.com/aydsman/comp3110-line-tracker/releases/latest)

A language-independent line mapping tool with a JavaFX desktop app and a command-line interface. Compare two UTF-8 files, inspect their corresponding original lines, and export the results as text or JSON.

Built for **COMP 3110** by Ayden, Aadi, Ali, and Mujtaba. **v1.0.0 is released and QA-approved.**

[Download](#download) · [Build from source](#build-from-source) · [CLI examples](#cli-examples) · [Evaluation](#evaluation) · [Documentation](#documentation)

## Features

- **Two matching modes.** Baseline finds ordered, normalized equal lines. Advanced also recovers edited lines, moved lines, and exact splits across two to four consecutive lines.
- **Interactive comparisons.** View original text with line numbers, select a mapping to highlight every corresponding fragment, and inspect unmatched lines.
- **Shared text and JSON exports.** The desktop and CLI use the same comparison pipeline and formatters. Exports preserve existing files.
- **Portable application bundles.** Native archives include Java 17, JavaFX, launchers, and runnable examples.
- **Reproducible evaluation.** Source provenance, reference mappings, configuration, checksums, and per-case results accompany the evaluation tools.

## Download

Choose the package for your operating system and CPU, extract the entire archive, and keep its folders together.

| Platform | Download | Open the desktop app |
| --- | --- | --- |
| Windows x86_64 | [ZIP](https://github.com/aydsman/comp3110-line-tracker/releases/download/v1.0.0/line-tracker-windows-x86_64-8b82cd2b69da.zip) | `line-tracker-gui.cmd` |
| Linux x86_64 | [tar.gz](https://github.com/aydsman/comp3110-line-tracker/releases/download/v1.0.0/line-tracker-linux-x86_64-8b82cd2b69da.tar.gz) | `./line-tracker-gui` |
| macOS ARM64 | [tar.gz](https://github.com/aydsman/comp3110-line-tracker/releases/download/v1.0.0/line-tracker-macos-arm64-8b82cd2b69da.tar.gz) | `./line-tracker-gui` |

The bundles include their own Java runtime. Linux desktop use requires a graphical session and GTK 3. The macOS package is unsigned.

Checksums and release details are on the [v1.0.0 release page](https://github.com/aydsman/comp3110-line-tracker/releases/tag/v1.0.0). Each package's `build-info.json` records its source revision, runtime, and dependency hashes.

### First comparison

1. Choose the package's `examples/insert-delete/old.txt` and `new.txt` files.
2. Select **Baseline** and click **Compare**.
3. Select `1 → 2` to highlight the corresponding `alpha` lines.
4. Choose **Text** or **JSON**, then export to a new filename.

For a split example, compare the files in `examples/split-wrap` using **Advanced** mode. Old line 1 maps to new lines 1 and 2, and selecting that group highlights both fragments.

## Build from source

Use **Temurin JDK 17.0.21+9** to match CI, with `JAVA_HOME` pointing to the JDK. The Maven wrapper supplies the pinned Maven distribution and verifies its checksum. The first build needs internet access to download dependencies.

```sh
git clone --branch main https://github.com/aydsman/comp3110-line-tracker.git
cd comp3110-line-tracker
```

**Windows PowerShell**

```powershell
.\mvnw.cmd clean verify
.\mvnw.cmd javafx:run
```

**macOS / Linux**

```sh
./mvnw clean verify
./mvnw javafx:run
```

`clean verify` checks formatting, runs unit tests, builds `target/line-tracker.jar`, and tests the packaged CLI. Python 3.12+ is used for evaluation and native packaging. See the [getting-started guide](docs/GETTING_STARTED.md) for development setup and CI downloads.

## CLI examples

After building from source, run the included insertion/deletion example.

```sh
java -jar target/line-tracker.jar map datasets/development/insert-delete/old.txt datasets/development/insert-delete/new.txt
```

```text
1-2
3-3
```

Each pair links an original old line number to an original new line number. This example also reports unmatched old line `[2]` and unmatched new lines `[1, 4]` on standard error.

```sh
# Recover edits, moves, and exact splits
java -jar target/line-tracker.jar map old.txt new.txt --advanced

# Inspect grouped results as JSON
java -jar target/line-tracker.jar map old.txt new.txt --advanced --format json

# Save a new UTF-8 export
java -jar target/line-tracker.jar map old.txt new.txt --advanced --format json --output mappings.json
```

In the extracted bundles, use `./line-tracker map ...` or `.\line-tracker.cmd map ...`. Options follow the two input paths. Text output expands a split into individual pairs, while JSON retains its group, match kind, score, unmatched lines, and configuration.

| Exit code | Meaning |
| --- | --- |
| `0` | Successful comparison or help |
| `1` | Comparison, input, or export error |
| `2` | Invalid command usage |

See the [CLI and export reference](docs/EXPORT_FORMAT.md) for all options.

## How matching works

1. **Normalize comparison copies.** Lowercase text and collapse Unicode whitespace while retaining original source and one-based line positions.
2. **Find baseline anchors.** Use a longest common subsequence of normalized equal lines.
3. **Rank remaining candidates.** Use SimHash shortlisting, Levenshtein content similarity, and cosine similarity of neighboring tokens.
4. **Resolve mappings.** Accept exact moves, reconstruct eligible splits, then select edited-line matches deterministically. Validate complete, exclusive line ownership.

The desktop compares immutable snapshots on a background task. Both interfaces consume the same validated result. The public core lives in `edu.comp3110.linetracker`.

```java
LineMatcher matcher = new AdvancedMatcher();
MappingResult result = new MappingPipeline(matcher)
    .compare(oldPath, newPath, MatchConfig.DEFAULT);
String pairs = TextMappingFormatter.format(result);
String json = JsonMappingFormatter.format(result);
```

The pipeline also accepts loaded `SourceFile` snapshots. See the [architecture](docs/ARCHITECTURE.md) and [algorithm explanation](docs/ALGORITHM_EXPLANATION.md) for models and matching decisions.

## Evaluation

The new dataset contains **25 distinct real source-file pairs**, divided into 20 development cases and five reserved test cases. Seven synthetic fixtures are tracked separately. The existing Eclipse benchmark contains 28 comparisons with sparse XML reference labels.

| Evaluation set | Baseline pair F1 | Advanced pair F1 |
| --- | ---: | ---: |
| Reserved new dataset · 5 cases | 82.01% | 94.87% |
| Existing Eclipse benchmark · 28 comparisons, 8-million-cell profile | 32.89% | 87.63% |

These are results from the QA-approved v1.0.0 candidate. The sets use different reference coverage and should be interpreted within their own evaluation protocols. Advanced matching recovered **5 of 15** real development split groups and the synthetic split example. The reserved partition has no annotated splits.

The [final QA evidence](docs/qa/nov27/README.md) records the tested revision, hashes, settings, per-case results, and sign-off. Use the [evaluation guide](docs/EVALUATION.md) to reproduce a run. A fresh existing-benchmark run requires the private `EvaluationDataset.zip` archive.

## Limitations

- Normalization can hide case and whitespace changes inside strings or comments. Unmatched lines can include missed correspondences.
- Candidate pruning and greedy conflict resolution can miss valid mappings. A moved classification describes a recovered exact match outside the baseline anchors.
- Split detection requires exact normalized reconstruction across two to four consecutive nonblank fragments. General many-to-one merging is outside the current model.
- LCS uses quadratic time and memory. The default **4-million-cell** guard rejects oversized inputs, including two existing-benchmark comparisons. The explicit **8-million-cell** profile completes that benchmark.

```sh
java -jar target/line-tracker.jar map old.txt new.txt --advanced --max-lcs-cells 8000000
```

The repository includes a [verified historical bug example](docs/BUG_TRACING_EXAMPLE.md). Course acceptance of that example and the required tracing scope remain subject to the professor's instructions.

## Team

| Member | Role | Contribution |
| --- | --- | --- |
| Ayden | Backend | Initial foundation, baseline matching, candidate scoring, conflict resolution, split detection, and algorithm explanation |
| Aadi | Frontend | JavaFX file selection, comparison shell, background matching, and mapping highlights |
| Ali | Integration | Shared pipeline, CLI and exports, completed desktop connections, runtime packaging, and release integration |
| Mujtaba | QA & evaluation | Dataset provenance and annotations, validation, accuracy evaluation, regression checks, and final QA evidence |

Implementation and review assisted by Codex are identified in the PRs and review records. Git history preserves the component authors' contributions.

## Documentation

| Guide | Contents |
| --- | --- |
| [Getting started](docs/GETTING_STARTED.md) | Source setup, local commands, and CI downloads |
| [Architecture](docs/ARCHITECTURE.md) | Shared models, interfaces, and validation |
| [CLI and exports](docs/EXPORT_FORMAT.md) | Command options and text/JSON formats |
| [Packaging](docs/PACKAGING.md) | Native builds, checksums, runtime notices, and package checks |
| [Datasets](docs/DATASET.md) · [Evaluation](docs/EVALUATION.md) | Annotation conventions and evaluation procedure |
| [Final QA](docs/QA_TASK4.md) | Release verification and sign-off |
| [Demo](docs/DEMO.md) · [Project report](docs/PROJECT_REPORT.md) | Walkthrough and project write-up |
| [Team plan](docs/PLAN.md) · [Decisions](docs/DECISIONS.md) | Ownership, milestones, and course questions |
| [Release handoff](docs/ALI_TASK_4.md) | Integration and acceptance history |

## Contributing

Start task branches from `development` and open a PR back into `development`. Reviewed releases move to `main` through a separate PR. Each contribution needs passing checks and a teammate's review. See [CONTRIBUTING.md](CONTRIBUTING.md) and the [Trello board](https://trello.com/b/6kk3pY0g/line-tracker).

CI verifies the build on **Windows, Linux, and macOS**, including native CLI and JavaFX workflow checks. The aggregate `test` check requires every platform to pass. CI artifacts are retained for 14 days.
