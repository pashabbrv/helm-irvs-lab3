import json
import secrets
import subprocess
import sys


def main():
    if len(sys.argv) != 2:
        print("Usage: python k8s/create-secret.py NAMESPACE", file=sys.stderr)
        return 2

    namespace = sys.argv[1]
    manifest = {
        "apiVersion": "v1",
        "kind": "Secret",
        "metadata": {
            "name": "pavelbobrov-lab2-secret",
            "namespace": namespace,
            "labels": {"app.kubernetes.io/instance": "pavelbobrov-lab2"},
        },
        "type": "Opaque",
        "stringData": {
            "REDIS_PASSWORD": secrets.token_hex(24),
        },
    }
    result = subprocess.run(
        ["kubectl", "-n", namespace, "create", "-f", "-"],
        input=json.dumps(manifest),
        text=True,
    )
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
