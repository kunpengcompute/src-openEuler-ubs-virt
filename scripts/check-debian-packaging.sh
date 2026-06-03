#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

fail() {
    echo "[FAIL] $*" >&2
    exit 1
}

require_file() {
    local path="$1"
    [[ -f "${ROOT_DIR}/${path}" ]] || fail "missing ${path}"
}

require_executable() {
    local path="$1"
    require_file "${path}"
    [[ -x "${ROOT_DIR}/${path}" ]] || fail "${path} is not executable"
}

require_contains() {
    local path="$1"
    local pattern="$2"
    grep -Eq "${pattern}" "${ROOT_DIR}/${path}" || fail "${path} does not contain pattern: ${pattern}"
}

require_not_contains() {
    local path="$1"
    local pattern="$2"
    if grep -Eq "${pattern}" "${ROOT_DIR}/${path}"; then
        fail "${path} unexpectedly contains pattern: ${pattern}"
    fi
}

require_executable build-deb.sh
require_file debian/control
require_file debian/rules
require_file debian/changelog
require_file debian/copyright

for package in virt-awaresched ubs-optimizer; do
    require_contains debian/control "^Package: ${package}$"
    require_file "debian/${package}.install"
done

require_file debian/ubs-virt-ovs.install

require_contains debian/control "^Package: ubs-virt$"
require_contains debian/control "virt-awaresched"
require_contains debian/control "ubs-optimizer"
require_not_contains debian/control "^Package: ubs-virt-ovs$"
require_not_contains debian/control "ubs-virt-ovs \\(= \\$\\{binary:Version\\}\\)"
require_not_contains debian/control "vcann-rt"
require_not_contains debian/control "ubs-virt-enpu-vcann"

require_contains debian/rules "build_virt_awaresched"
require_contains debian/rules "build_ubs_optimizer"
require_not_contains debian/rules "build_ubs_virt_ovs"
require_not_contains debian/rules "cmake --install .*ubs-virt-ovs"
require_not_contains debian/rules "vcann"

require_file debian/virt-awaresched.postinst
require_file debian/virt-awaresched.prerm
require_file debian/virt-awaresched.postrm
require_file debian/ubs-optimizer.preinst
require_file debian/ubs-optimizer.prerm
require_file debian/ubs-virt-ovs.postinst
require_file debian/ubs-virt-ovs.prerm
require_file debian/ubs-virt-ovs.postrm

require_contains debian/virt-awaresched.install "/usr/local/vas/bin/vas_daemon"
require_contains debian/virt-awaresched.install "/usr/local/bin/vasctl"
require_contains debian/virt-awaresched.install "vas-daemon.service"
require_contains debian/ubs-optimizer.install "/usr/local/sbin/ubs-opt"
require_contains debian/ubs-optimizer.install "/usr/local/sbin/ubs-opt-guard"
require_contains debian/ubs-optimizer.install "/usr/local/sbin/ubs-opt-tuner"
require_contains debian/ubs-virt-ovs.install "/usr/bin/ubs-virt-ovs"
require_contains debian/ubs-virt-ovs.install "ubs-virt-ovs.service"

echo "[PASS] Debian packaging metadata looks complete."
