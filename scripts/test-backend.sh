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
# Rootless Docker maps container UID 0 to the host user owning reports/.
security_options=$(docker info --format '{{json .SecurityOptions}}')
if [[ "$security_options" == *"name=rootless"* ]]; then
    test_user="0:0"
else
    test_user="$(id -u):$(id -g)"
fi

trap 'dc down --rmi local' EXIT
mkdir -p toutiao-backend/reports
dc build pytest
dc run --rm -T --user "$test_user" -e PYTEST_ADDOPTS="-p no:cacheprovider" pytest
