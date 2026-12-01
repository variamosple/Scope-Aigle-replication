"""Reproducible structural demonstration for a constructed civil Scope example.

This is a new standalone checker, not VariaMos, Z3, or an industrial validation.
It checks bounded operationalizations of manuscript R1-R8. R8 is restricted
to canonical glossary identifiers; semantic truth and stakeholder agreement
remain outside this checker. No hardware, flight, or navigation is modelled.
"""
from copy import deepcopy
from pathlib import Path
import hashlib
import json
import sys


def inspect(model):
    findings = []
    groups = ["stakeholders", "needs", "products", "goals", "softgoals",
              "use_cases", "misuse_cases", "constraints", "exclusions"]
    ids = {g: {x["id"] for x in model[g]} for g in groups}
    all_ids = set().union(*ids.values())
    if sum(len(model[g]) for g in groups) != len(all_ids):
        findings.append({"rule": "SCHEMA", "id": "model", "issue": "Duplicate identifier"})
    fields = {"stakeholders", "needs", "goals", "products", "use_cases", "concerns",
              "constraints", "misuse_cases", "mitigations", "motivations"}
    for g in groups:
        for item in model[g]:
            for field in fields & item.keys():
                for ref in item[field]:
                    if ref not in all_ids:
                        findings.append({"rule": "SCHEMA", "id": item["id"],
                                         "issue": f"Dangling {field} reference {ref}"})
    def issue(rule, item, detail):
        findings.append({"rule": rule, "id": item["id"], "issue": detail})
    def linked(item, field, group):
        return bool(set(item.get(field, [])) & ids[group])
    represented = set()
    for g in ["needs", "products", "goals", "use_cases", "exclusions"]:
        for x in model[g]:
            represented.update(x.get("stakeholders", []))
    for x in model["stakeholders"]:
        if x["id"] not in represented:
            issue("R1", x, "No explicit representation in an expectation or other Scope artefact")
    for x in model["products"]:
        if not (linked(x, "needs", "needs") and
                (linked(x, "goals", "goals") or linked(x, "use_cases", "use_cases"))):
            issue("R2", x, "Missing need and/or goal or use-case justification")
    realized = set()
    for g in ["products", "use_cases", "constraints"]:
        for x in model[g]:
            realized.update(x.get("goals", []))
    for x in model["goals"]:
        if x["id"] not in realized:
            issue("R3", x, "No downstream product, use case, or requirement link")
    for x in model["softgoals"]:
        if not (linked(x, "constraints", "constraints") or
                linked(x, "misuse_cases", "misuse_cases") or
                linked(x, "mitigations", "use_cases")):
            issue("R4", x, "No quality constraint, misuse case, or mitigation link")
    justified_products = {x["id"] for x in model["products"] if linked(x, "needs", "needs")}
    for x in model["use_cases"]:
        if not (linked(x, "goals", "goals") or linked(x, "needs", "needs") or
                (set(x.get("products", [])) & justified_products)):
            issue("R5", x, "No goal, expectation, or product-need rationale")
    for x in model["misuse_cases"]:
        has_concern = bool(set(x.get("concerns", [])) &
                           (ids["softgoals"] | ids["constraints"]))
        has_mitigation = bool(set(x.get("mitigations", [])) &
                              (ids["use_cases"] | ids["constraints"]))
        if not (has_concern and has_mitigation):
            issue("R6", x, "Missing quality/security concern or mitigation/derived requirement")
    for x in model["exclusions"]:
        if not x.get("rationale", "").strip() or (
                x.get("motivation_required", False) and not x.get("motivations")):
            issue("R7", x, "Missing rationale or required motivating reference")
    excluded = {x["capability"]: x["id"] for x in model["exclusions"] if x.get("capability")}
    for x in model["use_cases"]:
        if x.get("capability") in excluded:
            issue("B1", x, "Proposed in-scope capability conflicts with explicit exclusion " + excluded[x["capability"]])
    terms = {}
    for x in model["glossary"]:
        canonical = x["term"].casefold().strip()
        if canonical in terms and terms[canonical] != x["concept"]:
            issue("R8", {"id": x["term"]}, "Same canonical term refers to different concepts")
        terms[canonical] = x["concept"]
    return findings


def demonstrate(model):
    runs = [{"case": "baseline", "expected_rules": [], "findings": inspect(model)}]
    mutations = [
        ("R1", "stakeholders", {"id": "ST-NEW", "label": "Unrepresented stakeholder"}),
        ("R2", "products", {"id": "P-NEW", "label": "Unjustified product", "needs": [], "goals": []}),
        ("R3", "goals", {"id": "G-NEW", "label": "Unrealized goal"}),
        ("R4", "softgoals", {"id": "SG-NEW", "label": "Unoperationalized quality concern"}),
        ("R5", "use_cases", {"id": "UC-NEW", "label": "Unjustified capability"}),
        ("R6", "misuse_cases", {"id": "M-NEW", "label": "Unmitigated disclosure", "concerns": ["SG-PRIV"], "mitigations": []}),
        ("R7", "exclusions", {"id": "X-NEW", "label": "Unexplained exclusion", "rationale": ""}),
        ("R8", "glossary", {"term": "mission report", "concept": "RAW-IMAGERY"})
    ]
    for rule, group, item in mutations:
        altered = deepcopy(model)
        altered[group].append(item)
        findings = inspect(altered)
        runs.append({"case": "seeded_" + rule, "expected_rules": [rule], "findings": findings})
    for run in runs:
        run["expectation_met"] = sorted(x["rule"] for x in run["findings"]) == run["expected_rules"]
    boundary = deepcopy(model)
    boundary["use_cases"].append({"id": "UC-FLIGHT", "label": "Change flight-control behavior",
                                  "capability": "flight-control", "goals": ["G-TRACE"],
                                  "products": ["P-MAP"]})
    boundary_findings = inspect(boundary)
    runs.append({"case": "seeded_boundary_conflict", "expected_rules": ["B1"],
                 "findings": boundary_findings,
                 "expectation_met": [x["rule"] for x in boundary_findings] == ["B1"]})
    sem = deepcopy(model)
    sem["products"].append({"id": "P-UNVERIFIED", "label": "Unverified cloud-analysis edition",
                            "needs": ["N-MAP"], "goals": ["G-MAP"],
                            "provenance": "constructed draft suggestion; no stakeholder evidence",
                            "review_status": "pending"})
    limit = {"case": "complete_links_do_not_establish_semantic_validity",
             "findings": inspect(sem),
             "acceptance": "withheld",
             "reason": "Complete links do not show that the proposed edition is requested, feasible, or agreed. Domain review is still required."}
    return {"design": "Constructed analytical demonstration with eight individually seeded R1-R8 defects and an additional boundary-conflict probe B1.",
            "not_claimed": ["VariaMos execution", "industrial deployment", "AI-model performance", "statistical effectiveness", "semantic correctness"],
            "baseline_counts": {key: len(model[key]) for key in model if isinstance(model[key], list)},
            "runs": runs, "limitation_counterexample": limit}


def scenario_runs(model):
    """The records are analyst-authored decisions within the demonstration."""
    outcomes = []
    m = deepcopy(model)
    m["use_cases"].append({"id": "UC-FLIGHT", "label": "Change flight-control behavior",
                           "capability": "flight-control", "goals": ["G-TRACE"], "products": ["P-MAP"]})
    outcomes.append({"id": "S1", "question": "Does UC-FLIGHT belong to the software family?",
                     "input_ids": ["UC-FLIGHT", "P-FLIGHT", "X-FLIGHT", "P-MAP"],
                     "before_findings": inspect(m), "decision": "excluded", "decision_target": ["UC-FLIGHT", "P-FLIGHT"],
                     "rationale": "X-FLIGHT assigns flight control to the external system; the demo software family manages records and reports.",
                     "revision": "Remove the proposed UC-FLIGHT from in-scope capabilities; retain P-FLIGHT as an excluded product and X-FLIGHT with its rationale.",
                     "after_findings": inspect(model), "support": "explicit structural and authored rationale support"})
    outcomes.append({"id": "S2", "question": "Which distinct software editions does the portfolio represent?",
                     "input_ids": ["P-MAP", "P-INSP", "N-MAP", "N-INSP", "G-MAP", "G-INSP"],
                     "before_findings": inspect(model), "decision": "in_scope", "decision_target": ["P-MAP", "P-INSP"],
                     "rationale": "The editions share metadata, import, and access functions, while report templates and observation schemas vary with the recorded analyst needs.",
                     "revision": "Retain both entries in the constructed portfolio; no cost or priority ranking is inferred.",
                     "after_findings": inspect(model), "support": "explicit traceable comparison; economic optimality unevaluated"})
    m = deepcopy(model)
    m["products"].append({"id": "P-CLOUD", "label": "Cloud-analysis edition", "needs": [], "goals": []})
    outcomes.append({"id": "S3", "question": "Is the proposed cloud-analysis edition justified?",
                     "input_ids": ["P-CLOUD"], "before_findings": inspect(m), "decision": "deferred", "decision_target": "P-CLOUD",
                     "rationale": "No supplied need and no goal or use-case rationale justify this additional edition.",
                     "revision": "Keep P-CLOUD in the decision log, outside the current catalogue, pending source-backed need and rationale.",
                     "after_findings": inspect(model), "support": "explicit R2 finding; utility and feasibility unknown"})
    m = deepcopy(model)
    m["use_cases"].append({"id": "UC-SOCIAL", "label": "Publish a public social feed"})
    outcomes.append({"id": "S4", "question": "Is UC-SOCIAL supported by the current scope?",
                     "input_ids": ["UC-SOCIAL"], "before_findings": inspect(m), "decision": "deferred", "decision_target": "UC-SOCIAL",
                     "rationale": "The proposal has no goal, expectation or product-need link.",
                     "revision": "Remove UC-SOCIAL from the accepted illustrative model and retain the unresolved proposal in the decision log.",
                     "after_findings": inspect(model), "support": "explicit R5 finding; missing links are a review trigger, not proof of uselessness"})
    m = deepcopy(model)
    m["misuse_cases"][0]["mitigations"] = []
    outcomes.append({"id": "S5", "question": "Does M-DISCLOSE have an explicit scope-level mitigation?",
                     "input_ids": ["M-DISCLOSE", "SG-PRIV", "UC-ACCESS", "Q-ACCESS"],
                     "before_findings": inspect(m), "decision": "in_scope", "decision_target": ["UC-ACCESS", "Q-ACCESS"],
                     "rationale": "Confidentiality is represented by SG-PRIV; the Scope model records an authorization capability and derived denial requirement.",
                     "revision": "Restore links from M-DISCLOSE to UC-ACCESS and Q-ACCESS.",
                     "after_findings": inspect(model), "support": "explicit R6 finding and repair; implemented security effectiveness unevaluated"})
    m = deepcopy(model)
    m["products"].append({"id": "P-UNVERIFIED", "label": "Unverified cloud-analysis edition",
                           "needs": ["N-MAP"], "goals": ["G-MAP"], "review_status": "pending",
                           "provenance": "Manually seeded stand-in for a possible AI suggestion"})
    outcomes.append({"id": "S6", "question": "May a structurally linked but unsupported suggestion be accepted?",
                     "input_ids": ["P-UNVERIFIED", "N-MAP", "G-MAP"], "before_findings": inspect(m),
                     "decision": "deferred", "decision_target": "P-UNVERIFIED",
                     "rationale": "The links are structurally complete, but no source supports the proposed cloud edition and no stakeholder has approved it.",
                     "revision": "Withhold acceptance and retain the candidate as pending; do not infer semantic support from complete links.",
                     "after_findings": inspect(model), "support": "partial: review-gate illustration only; no VariaMos LLM run"})
    for outcome in outcomes:
        outcome["support_level"] = "partial" if outcome["id"] == "S6" else "explicit_traceable_support"
        outcome["rating_scope"] = "Author rating within a constructed analytical example; not an independent stakeholder assessment"
    return {"status": "Analyst-authored demonstration decisions; not observations of actual stakeholders",
            "rating_rubric": ["absence_of_support", "partial", "explicit_traceable_support"],
            "priority_policy": "No numerical benefit, costs, priorities or acceptance thresholds are asserted",
            "decision_authority": "Illustrative analyst; actual domain-owner approval outstanding",
            "portfolio_decisions": model["portfolio_decisions"],
            "scenarios": outcomes}


if __name__ == "__main__":
    source = Path(__file__).with_name("scope_fixture.json")
    model = json.loads(source.read_text())
    results = demonstrate(model)
    results["input_sha256"] = hashlib.sha256(source.read_bytes()).hexdigest()
    results["checker_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    results["python"] = sys.version.split()[0]
    output = Path(__file__).with_name("scope_results.json")
    output.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n")
    Path(__file__).with_name("scenario_results.json").write_text(
        json.dumps(scenario_runs(model), ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(results, ensure_ascii=False, indent=2))
