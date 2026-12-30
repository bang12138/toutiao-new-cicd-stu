#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
TEST_MYSQL_PASSWORD=$(openssl rand -hex 24)
TEST_ROOT_PASSWORD=$(openssl rand -hex 24)
export TEST_MYSQL_PASSWORD TEST_ROOT_PASSWORD
project="bp-ci-$$"
dc() {
  docker compose -p "$project" -f compose.test.yaml "$@"
}
trap 'dc down --rmi local' EXIT
mkdir -p toutiao-backend/reports
dc build pytest
dc run --rm -T --user "$(id -u):$(id -g)" -e PYTEST_ADDOPTS="-p no:cacheprovider" pytest
