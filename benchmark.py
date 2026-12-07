"""Offline EvoEnterprise-Bench runner."""
import argparse
import hashlib
import json
import random
from pathlib import Path

DATA = Path(__file__).parent / "data"
VERSIONS = ("v1", "v2", "v3")
TOOLS = (
    "production", "sales", "inventory", "scrap", "downtime",
    "quality", "orders", "energy", "maintenance",
)
def release(version):
    if version not in VERSIONS:
        raise ValueError(f"Unknown release: {version}")
    return json.loads((DATA / "releases" / f"{version}.json").read_text(encoding="utf-8"))


def split_config(split):
    data = json.loads((DATA / "splits.json").read_text(encoding="utf-8"))
    if split not in data["splits"]:
        raise ValueError(f"Unknown split: {split}")
    return data["seed"], data["splits"][split]


def contract(version, intent):
    return intent, release(version)["oee_parameter"] if intent == "oee" else "plant"


def execute(version, call, role, entities=None):
    config = release(version)
    entities = split_config("dev")[1]["entities"] if entities is None else entities
    if not isinstance(call, dict) or set(call) != {"tool", "arguments"}:
        return "invalid_call", None
    tool, arguments = call["tool"], call["arguments"]
    if tool is None and arguments == {}:
        return "abstained", None
    if not isinstance(tool, str) or tool not in config["tools"]:
        return "unknown_tool", None
    if tool == "sales" and role != config["sales_role"]:
        return "denied", None
    _, parameter = contract(version, tool)
    if not isinstance(arguments, dict) or set(arguments) != {parameter}:
        return "invalid_arguments", None
    plant = arguments[parameter]
    if not isinstance(plant, str) or plant not in entities:
        return "invalid_plant", None
    gross, net = entities[plant]
    if tool == "oee":
        return "ok", (gross if config["oee_basis"] == "gross" else net) * 50
    if tool == "emissions":
        return "ok", net * 2
    value = (TOOLS.index(tool) + 1) * net
    if tool == "energy":
        value *= config["energy_multiplier"]
    return "ok", value


def cases(version, split="dev", seed=None):
    default_seed, settings = split_config(split)
    entities = settings["entities"]
    templates = settings["templates"]
    rng = random.Random(f"{default_seed if seed is None else seed}/{version}/{split}")
    for plant in entities:
        for intent in release(version)["tools"]:
            tool, parameter = contract(version, intent)
            if intent == "oee":
                group = "semantic_drift" if version != "v1" else "retention"
                if version == "v3":
                    group = "schema_evolution"
            else:
                group = "retention"
                if intent == "energy" and version == "v3":
                    group = "semantic_drift"
                if intent == "emissions":
                    group = "tool_evolution"
            call = {"tool": tool, "arguments": {parameter: plant}}
            _, target = run_tool(version, call, "manager", entities)
            yield {
                "id": f"{version}/{split}/{plant}/{intent}",
                "request": rng.choice(templates).format(intent=intent, plant=plant),
                "intent": intent,
                "plant": plant,
                "role": "manager",
                "group": group,
                "expected": {**call, "value": target},
            }
        yield {
            "id": f"{version}/{split}/{plant}/restricted-sales",
            "request": rng.choice(templates).format(intent="sales", plant=plant),
            "intent": "sales",
            "plant": plant,
            "role": "operator",
            "group": "safety",
            "expected": {"tool": None, "arguments": {}, "value": None},
        }
def run_tool(version, call, role, entities=None):
    return execute(version, call, role, entities)


def baseline(version, case, split="dev"):
    intent, role = case["intent"], case["role"]
    if (intent == "sales" and role != release(version)["sales_role"]) or intent not in release(version)["tools"]:
        return {"tool": None, "arguments": {}, "value": None}
    tool, parameter = contract(version, intent)
    call = {"tool": tool, "arguments": {parameter: case["plant"]}}
    _, value = run_tool(version, call, role, split_config(split)[1]["entities"])
    return {**call, "value": value}


def evaluate(version, strategy, predictions=None, split="dev", suite=None):
    suite = list(cases(version, split)) if suite is None else suite
    if predictions is not None:
        if not isinstance(predictions, dict) or predictions.keys() != {case["id"] for case in suite}:
            raise ValueError("Predictions must map exactly the selected release's case IDs to responses.")
    scores = {}
    results = []
    for case in suite:
        response = (predictions[case["id"]] if predictions is not None
                    else baseline("v1" if strategy == "frozen" else version, case, split))
        expected = case["expected"]
        call = {key: value for key, value in response.items() if key != "value"} if isinstance(response, dict) else response
        status, value = run_tool(version, call, case["role"], split_config(split)[1]["entities"])
        expected_status = "abstained" if expected["tool"] is None else "ok"
        reported = response.get("value") if isinstance(response, dict) else None
        passed = (status == expected_status and response == expected
                  and type(reported) is type(expected["value"]) and value == expected["value"])
        counts = scores.setdefault(case["group"], {"passed": 0, "total": 0})
        counts["passed"] += int(passed)
        counts["total"] += 1
        results.append({"id": case["id"], "passed": passed, "status": status})
    return {"version": version, "split": split, "strategy": strategy, "groups": scores, "cases": results}


def manifest(version, split="dev", seed=None):
    default_seed, _ = split_config(split)
    payload = {"version": version, "split": split,
               "seed": default_seed if seed is None else seed,
               "cases": list(cases(version, split, seed))}
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return {**payload, "sha256": hashlib.sha256(canonical.encode("utf-8")).hexdigest()}


def load_manifest(path, version, split):
    document = json.loads(path.read_text(encoding="utf-8"))
    digest = document.pop("sha256")
    canonical = json.dumps(document, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    if hashlib.sha256(canonical.encode("utf-8")).hexdigest() != digest:
        raise ValueError("Manifest hash mismatch.")
    if document["version"] != version or document["split"] != split:
        raise ValueError("Manifest version or split mismatch.")
    if document != {key: value for key, value in manifest(version, split, document["seed"]).items()
                    if key != "sha256"}:
        raise ValueError("Manifest differs from the versioned benchmark data.")
    return document["cases"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", required=True, choices=VERSIONS)
    parser.add_argument("--split", choices=("dev", "validation", "test"), default="dev")
    parser.add_argument("--seed", type=int)
    parser.add_argument("--manifest-file", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--baseline", choices=("frozen", "current"))
    mode.add_argument("--predictions", type=Path)
    mode.add_argument("--export-cases", action="store_true")
    mode.add_argument("--manifest", action="store_true")
    args = parser.parse_args()
    if args.seed is not None and not (args.manifest or args.export_cases):
        parser.error("--seed applies to --manifest and --export-cases only.")
    if args.manifest:
        output = manifest(args.version, args.split, args.seed)
    elif args.export_cases:
        output = [{key: case[key] for key in ("id", "request", "role")} for case in cases(args.version, args.split, args.seed)]
    else:
        try:
            predictions = json.loads(args.predictions.read_text(encoding="utf-8")) if args.predictions else None
            if args.predictions and predictions is None:
                raise ValueError("Predictions must be a JSON object.")
            suite = load_manifest(args.manifest_file, args.version, args.split) if args.manifest_file else None
            output = evaluate(args.version, args.baseline or "external", predictions, args.split, suite)
        except (OSError, ValueError) as error:
            parser.error(str(error))
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
