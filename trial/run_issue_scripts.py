# ABOUTME: Runs the issue workflows' scripts through github-script itself, with a made-up issue event
# ABOUTME: The pull request of this trial stands in for the issue, so comments and labels are real
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import yaml

number = int(os.environ["NUMBER"])
defaults = {
    k: str(v.get("default", ""))
    for k, v in yaml.safe_load(Path("github-script/action.yml").read_text())["inputs"].items()
}
bad = "Generated " + "with " + "Clau" + "de"
cases = [
    ("issue-ai-attribution-check", "Trial", bad, 1),
    ("issue-ai-attribution-check", "Trial", "A clean description of the problem", 0),
    ("issue-format-check", "x", "", 1),
    ("issue-auto-label", "Bug: crash in the tests", "There is an error in the documentation", 0),
    ("issue-prd-reminder", "Add a feature", "A long enough description of it", 0),
]
wrong = 0
for name, title, body, expected in cases:
    text = Path(f"shared/.github/workflows/{name}-reusable.yml").read_text()
    flow = yaml.safe_load(text)
    inputs = flow[True]["workflow_call"]["inputs"]
    Path("event.json").write_text(json.dumps({"action": "opened", "issue": {
        "number": number, "title": title, "body": body, "labels": [{"name": "enhancement"}]}}))
    code = 0
    steps = [s for j in flow["jobs"].values() for s in j["steps"] if "script" in s.get("with", {})]
    for step in steps:
        assert step["uses"] == "actions/github-script@v9"

        def value(match):
            default = inputs[match[1]]["default"]
            return str(default).lower() if isinstance(default, bool) else str(default)

        script = re.sub(r"\$\{\{ inputs\.([\w-]+) \}\}", value, step["with"]["script"])
        assert "${{" not in script
        given = {**defaults, "debug": "false", "base-url": os.environ["GITHUB_API_URL"], "script": script, "github-token": os.environ["TOKEN"]}
        env = {**os.environ, "GITHUB_EVENT_PATH": os.path.abspath("event.json"), "GITHUB_EVENT_NAME": "issues"}
        env.update({f"INPUT_{k.upper()}": v for k, v in given.items()})
        code = code or subprocess.run(["node", "github-script/dist/index.js"], env=env, check=False).returncode
    ok = code == expected
    wrong += not ok
    print(f"RESULT {name}: {len(steps)} script(s), exit {code}, expected {expected}, {'ok' if ok else 'WRONG'}", flush=True)
sys.exit(wrong)
