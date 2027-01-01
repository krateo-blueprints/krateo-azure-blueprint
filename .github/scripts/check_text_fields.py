#!/usr/bin/env python3
"""Order the chart with text the upstream chart can't take, and with text it can. Only the first must be refused, and for its text.

    python3 -I .github/scripts/check_text_fields.py operator/krateo-azure-aso     (after helm dependency update)
"""
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

LINES = ["a\nb", "a\rb", "a\u0085b", "a\u2028b", "a\u2029b", "a\u007fb"]
REASONS = ("does not match pattern", "a text field ", "the name of a label ")
KEY = "azure-service-operator/"
BASE = {"azure-service-operator": {"aadPodIdentity": {"enable": True}}}
# Listed in the form, forwarded without being listed, inside a list, and as a name.
FIELDS = [
    "azureClientID", "crdPattern", "crdLabels", "crdLabels[]", "image/tag", "image/repository", "image/repositoryBase", "metrics/address", "metrics/port", "go/memLimit",
    "webhook/certDir", "webhook/port", "serviceAccount/name", "priorityClassName", "podDisruptionBudget/minAvailable", "networkPolicies/sqlCIDR", "replicaCount",
    "podAnnotations{}", "serviceAccount/annotations{}",
]
REFUSED = [
    ("image/repository", "{{ .Values.azureClientCertificate }}"), ("image/repository", '{{ fail "x" }}'), ("metrics/address", "{{ .Release.Name }}:8443"),
    ("go/memLimit", "{a: b}"), ("go/memLimit", '"400MiB'), ("serviceAccount/name", "a: b"), ("priorityClassName", 'a" #'),
]
ACCEPTED = [
    ("crdPattern", ""), ("crdPattern", "*"), ("crdPattern", "resources.azure.com/*;network.azure.com/*"), ("image/repository", "registry.example.com/aso@sha256:12"),
    ("image/repository", "registry.example.com/aso:{{ .Values.image.tag }}"), ("image/repository", "{{.Values.image.repositoryBase}}:v2"), ("image/tag", "v2.21.1"),
    ("metrics/address", "[::]:{{ .Values.metrics.port }}"), ("metrics/address", ":8443"), ("azureClientCertificate", "-----BEGIN-----\nabc\n-----END-----\n"),
    ("podAnnotations", {"note": "two\nlines"}), ("extraEnv", [{"name": "A", "value": "two\nlines: {{ x }}"}]), ("azureTargetNamespaces", ["a", "b"]),
    ("podDisruptionBudget/minAvailable", "50%"), ("replicaCount", 3), ("priorityClassName", "system-cluster-critical"), ("serviceAccount/name", ""),
]


def order(chart, path, value):
    if path.endswith("[]"):
        path, value = path[:-2], [value]
    elif path.endswith("{}"):
        path, value = path[:-2], {value: "1"}
    values = json.loads(json.dumps(BASE))
    at = values
    *parents, last = (KEY + path).split("/")
    for key in parents:
        at = at.setdefault(key, {})
    at[last] = value
    return subprocess.run(["helm", "template", "demo", chart, "-n", "demo", "-f", "-"], input=json.dumps(values), capture_output=True, text=True)


def main(chart):
    refused = [(path, text) for path in FIELDS for text in LINES] + REFUSED
    with ThreadPoolExecutor(4) as pool:
        bad = list(pool.map(lambda x: order(chart, *x), refused))
        good = list(pool.map(lambda x: order(chart, *x), ACCEPTED))
    wrong = [f"{path} = {ascii(value)} must be refused for its text: {got.stderr[:300]}" for (path, value), got in zip(refused, bad)
             if not got.returncode or not any(reason in got.stderr for reason in REASONS)]
    wrong += [f"{path} = {ascii(value)} must work: {got.stderr[:300]}" for (path, value), got in zip(ACCEPTED, good) if got.returncode]
    print("\n".join(wrong + [f"{chart}: {len(refused)} refused and {len(ACCEPTED)} accepted orders, {len(wrong)} wrong"]))
    return bool(wrong)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
