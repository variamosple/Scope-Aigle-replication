# SCOPE: constructed AIGLE demonstration

## Purpose and scope

This package reproduces the bounded structural demonstration accompanying the SCOPE requirements-engineering treatment. Its data describe a **constructed civilian software family** for mission records, environmental reports, and infrastructure-inspection reports. The AIGLE/AMEIDA pedagogical material inspires the example; these records are authored analytical choices, not observations of an industrial deployment or requirements elicited from actual stakeholders. Physical aircraft, flight control, communications infrastructure, and operational approval remain outside the software-family boundary.

## Package contents

| File | Purpose |
| --- | --- |
| `scope_fixture.json` | The input instance: stakeholder needs, candidate products, goals, quality concerns, use/misuse links, constraints, exclusions, glossary, and portfolio decisions. |
| `scope_check.py` | A standalone Python program implementing selected structural predicates and creating the demonstration and scenario records. |
| `scope_results.json` | Recorded baseline, seeded-defect, boundary-conflict, and limitation-counterexample results, with input/checker hashes and Python-version metadata. |
| `scenario_results.json` | Six scenario records, S1–S6, with input identifiers, findings, authored dispositions, rationale, and support ratings. |
| `use_misuse_records.json` | Detailed analytical specifications for five use cases and one misuse case, including triggers, conditions, flows, alternatives, outcomes, and trace links. |

The five technical files preserve the contents previously embedded in version 3 of the manuscript’s LaTeX source. No manuscript compilation is required to run this independent package.

## Run the demonstration

Use Python 3. The program requires only Python’s standard library; **no `pip` installation, account, API key, network service, or external solver is required**. Open a terminal in this directory and run:

```sh
python3 scope_check.py
```

If your `python` command selects Python 3, the equivalent command is:

```sh
python scope_check.py
```

The program prints the structural-results JSON to the terminal and **writes or replaces** `scope_results.json` and `scenario_results.json` beside the script. It leaves the input fixture, checker, detailed use/misuse records, and README unchanged. Keep a copy of the distributed results if you want to compare them after execution. The detailed use/misuse file is documentation: the program neither loads it nor executes its interaction flows.

## Expected verification

Inspect the generated JSON, including each `expectation_met` value. A zero exit code alone is not an assertion that every expected finding matched.

| Record | Expected outcome |
| --- | --- |
| `baseline` | No findings. |
| `seeded_R1` through `seeded_R8` | Each independently altered baseline produces its corresponding rule identifier. |
| `seeded_boundary_conflict` | One B1 finding for a proposed capability conflicting with X-FLIGHT. |
| All ten entries in `runs` | `expectation_met` is `true`. |
| `limitation_counterexample` | No structural findings, with the authored acceptance disposition recorded as `withheld`. |

The six scenario records reproduce S1–S5 ratings of `explicit_traceable_support` and S6’s `partial` rating. The decisions, explanations, and ratings are **predefined in `scenario_runs()`**. They are not decisions inferred from findings or independent stakeholder judgements. S6 deliberately supplies complete links for an unsupported proposal, illustrating the need for source evidence and domain review. Its suggestion is manually seeded; no LLM is invoked.

## Interpretation and limits

The checker demonstrates selected identifier/link predicates for R1–R8 and an auxiliary boundary predicate B1. R8 checks canonical-term ambiguity only; R9’s review policy over time is not evaluated. A finding triggers review, while absence of findings establishes only that these predicates did not detect an inconsistency. The demonstration does not establish semantic correctness, stakeholder agreement, behavioural correctness, security effectiveness, diagnostic accuracy, economic optimality, productivity improvement, or industrial validity.

This package has **no technical integration with VariaMos**. It neither launches VariaMos nor tests its native rules, chatbot, synchronization, or solver infrastructure. Its outcomes concern this standalone checker and its constructed input.

## Snapshot integrity

The following SHA-256 values identify the five distributed files. After a run on another interpreter, `scope_results.json` may differ in its `python` metadata field. Compare parsed results with that field treated separately; the findings and scenario decisions should remain the same. Preserve the input and checker bytes when checking their recorded hashes.

| File | SHA-256 |
| --- | --- |
| `scope_fixture.json` | `a3a539d4294767f5ddc9d0f5d7f72966f7ce7fb0fa44e66c3671121af89c4426` |
| `scope_check.py` | `40a0fcd9ed285e72ebd6fea31cd46a951533a549eab75dce28b43dccb232e67a` |
| `scope_results.json` | `ed37861891761c4b71a7d3520df86fcb418a876238591b4f20e7f5ec0d782dd9` |
| `scenario_results.json` | `6e48d2f05cbbe1f9c7105f4f61ee3f08088ea50e6ade051332a79b62d07225ed` |
| `use_misuse_records.json` | `6b3ce879d4bf4111d4204d776c5d4877bec974f6a15210e6fa82127702ba9009` |
