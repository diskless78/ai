#!/usr/bin/env bash
# Deploy the web chat to k8s-sit. Secrets come from .env and are never written to a file.
#
# Needs REGISTRY_USER and REGISTRY_PASSWORD in .env (a pull-only robot account is enough).
set -euo pipefail

cd "$(dirname "$0")/.."
export KUBECONFIG="${KUBECONFIG:-$HOME/.kube/k8s-platform-sit.yaml}"
NAMESPACE=group-milvus

env_value() {
    local value
    value="$({ grep -E "^$1=" .env || true; } | head -1 | cut -d= -f2-)"
    [[ -n "$value" ]] || { echo "Missing $1 in .env" >&2; return 1; }
    printf '%s' "$value"
}

MILVUS_READER_PASSWORD="$(env_value MILVUS_READER_PASSWORD)"
AI_API_KEY="$(env_value AI_API_KEY)"
APP_PASSWORD="$(env_value APP_PASSWORD)"
REGISTRY_USER="$(env_value REGISTRY_USER)"
REGISTRY_PASSWORD="$(env_value REGISTRY_PASSWORD)"
export MILVUS_READER_PASSWORD AI_API_KEY APP_PASSWORD REGISTRY_USER REGISTRY_PASSWORD

# Build the secrets in Python and pipe them in, so no value appears on a command line
python3 -c '
import base64, json, os
env = os.environ
auth = base64.b64encode(f"{env["REGISTRY_USER"]}:{env["REGISTRY_PASSWORD"]}".encode()).decode()
def secret(name, data, kind="Opaque"):
    return {"apiVersion": "v1", "kind": "Secret", "type": kind,
            "metadata": {"name": name, "namespace": "group-milvus"}, "stringData": data}
print(json.dumps({"apiVersion": "v1", "kind": "List", "items": [
    secret("history-chat", {"MILVUS_PASSWORD": env["MILVUS_READER_PASSWORD"],
                            "AI_API_KEY": env["AI_API_KEY"], "APP_PASSWORD": env["APP_PASSWORD"]}),
    secret("history-chat-pull", {".dockerconfigjson": json.dumps({"auths": {"harbor.centralretail.com.vn": {"auth": auth}}})},
           "kubernetes.io/dockerconfigjson"),
]}))' | kubectl apply --server-side -f -

kubectl apply -f deploy/chat.yaml
kubectl -n "$NAMESPACE" rollout status deploy/history-chat --timeout=10m
