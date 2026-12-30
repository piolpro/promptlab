import difflib
import json
import re
import urllib.request


def render_template(template, variables):
    def replace(match):
        key = match.group(1).strip()
        if key not in variables:
            raise KeyError("missing template variable: " + key)
        return str(variables[key])
    return re.sub(r"\{\{\s*([A-Za-z0-9_.-]+)\s*\}\}", replace, template)


def load_cases(path):
    cases = []
    with open(path, encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            if line.strip():
                case = json.loads(line)
                case.setdefault("id", "case-{}".format(line_number))
                cases.append(case)
    return cases


def check_output(case, output):
    if "exact" in case:
        ok = output.strip() == str(case["exact"]).strip()
        return {"passed": ok, "kind": "exact"}
    if "contains" in case:
        needles = case["contains"] if isinstance(case["contains"], list) else [case["contains"]]
        return {"passed": all(str(x) in output for x in needles), "kind": "contains"}
    if "regex" in case:
        return {"passed": re.search(case["regex"], output, re.S) is not None, "kind": "regex"}
    if "snapshot" in case:
        return {"passed": output == case["snapshot"], "kind": "snapshot"}
    return {"passed": True, "kind": "capture"}


def unified_diff(expected, actual):
    return "\n".join(difflib.unified_diff(expected.splitlines(), actual.splitlines(), fromfile="expected", tofile="actual", lineterm=""))


def chat_completion(base_url, model, prompt, timeout=120):
    payload = json.dumps({"model": model, "messages": [{"role":"user", "content": prompt}], "temperature": 0, "stream": False}).encode("utf-8")
    request = urllib.request.Request(base_url.rstrip("/") + "/chat/completions", data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        data = json.loads(response.read().decode("utf-8"))
    return data["choices"][0]["message"].get("content", "")


def run_cases(cases, base_url=None, model=None):
    results = []
    for case in cases:
        prompt = render_template(case.get("template", case.get("prompt", "")), case.get("vars", {}))
        output = case.get("response")
        if output is None:
            if not base_url or not model:
                raise ValueError("case {} has no response and no server was supplied".format(case["id"]))
            output = chat_completion(base_url, model, prompt)
        outcome = check_output(case, output)
        results.append({"id": case["id"], "prompt": prompt, "output": output, "passed": outcome["passed"], "kind": outcome["kind"]})
    passed = sum(1 for x in results if x["passed"])
    return {"total": len(results), "passed": passed, "failed": len(results) - passed, "results": results}


def diff_reports(before, after):
    before_map = {x["id"]: x for x in before.get("results", [])}
    after_map = {x["id"]: x for x in after.get("results", [])}
    changes = []
    for case_id in sorted(before_map.keys() | after_map.keys()):
        if case_id not in before_map or case_id not in after_map:
            changes.append({"id": case_id, "kind": "added" if case_id in after_map else "removed"})
            continue
        old = before_map[case_id].get("output", "")
        new = after_map[case_id].get("output", "")
        if old != new:
            changes.append({"id": case_id, "diff": unified_diff(old, new)})
    return {"changed": len(changes), "changes": changes}
