#!/usr/bin/env bash
set -euo pipefail

trap 'echo "[ERROR] line ${LINENO}: ${BASH_COMMAND}" >&2' ERR

usage() {
    echo "Usage: $0 <pkg_name> <pkg_version> [source_dir]"
    echo "Example: $0 ubs-virt 1.0.0 /path/to/ubs-virt"
}

if [[ $# -lt 2 || $# -gt 3 ]]; then
    usage
    exit 1
fi

PKG_NAME="$1"
PKG_VERSION="$2"
SOURCE_DIR="${3:-}"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ORIG_TAR="${SCRIPT_DIR}/${PKG_NAME}_${PKG_VERSION}.orig.tar.gz"
SOURCE_TAR="${SCRIPT_DIR}/${PKG_NAME}-${PKG_VERSION}.tar.gz"
BUILD_DIR="${SCRIPT_DIR}/${PKG_NAME}-${PKG_VERSION}"

if [[ -n "${SOURCE_DIR}" ]]; then
    SOURCE_DIR="$(cd "${SOURCE_DIR}" && pwd)"
    SOURCE_BASE="$(basename "${SOURCE_DIR}")"
    echo "[INFO] Creating source tarball from ${SOURCE_DIR}"
    rm -f "${ORIG_TAR}" "${SOURCE_TAR}"
    tar -C "$(dirname "${SOURCE_DIR}")" \
        --exclude-vcs \
        --exclude="${SOURCE_BASE}/virt-awaresched/build" \
        --exclude="${SOURCE_BASE}/virt-awaresched/cmake-build-*" \
        --exclude="${SOURCE_BASE}/virt-awaresched/rpmbuild" \
        --exclude="${SOURCE_BASE}/virt-awaresched/output" \
        --exclude="${SOURCE_BASE}/virt-optimizer/build" \
        --exclude="${SOURCE_BASE}/virt-optimizer/output" \
        --exclude="${SOURCE_BASE}/virt-optimizer/rpm" \
        --exclude="${SOURCE_BASE}/ubs-virt-ovs/build/rpmbuild" \
        --exclude="${SOURCE_BASE}/ubs-virt-ovs/build/output" \
        --exclude="${SOURCE_BASE}/ubs-virt-ovs/buildUT" \
        --exclude="${SOURCE_BASE}/ubs-virt-ovs/deps" \
        --exclude="${SOURCE_BASE}/ubs-virt-ovs/gcover_report" \
        --transform "s,^${SOURCE_BASE},${PKG_NAME}-${PKG_VERSION}," \
        -czf "${ORIG_TAR}" \
        "${SOURCE_BASE}"
elif [[ -f "${SOURCE_TAR}" ]]; then
    echo "[INFO] Copying ${SOURCE_TAR} to ${ORIG_TAR}"
    cp -f "${SOURCE_TAR}" "${ORIG_TAR}"
elif [[ -f "${ORIG_TAR}" ]]; then
    echo "[INFO] Reusing existing ${ORIG_TAR}"
else
    echo "[ERROR] Missing source tarball ${SOURCE_TAR}; pass source_dir to create one." >&2
    exit 1
fi

rm -rf "${BUILD_DIR}"
mkdir -p "${BUILD_DIR}"

echo "[INFO] Extracting ${ORIG_TAR} into ${BUILD_DIR}"
tar -xzf "${ORIG_TAR}" -C "${BUILD_DIR}" --strip-components=1

if [[ ! -d "${SCRIPT_DIR}/debian" ]]; then
    echo "[ERROR] Missing ${SCRIPT_DIR}/debian" >&2
    exit 1
fi

echo "[INFO] Copying Debian packaging metadata"
cp -a "${SCRIPT_DIR}/debian" "${BUILD_DIR}/"

DPKG_EXTRA_ARGS=()
if command -v apt-get >/dev/null 2>&1; then
    echo "[INFO] Installing build dependencies with apt-get build-dep"
    apt-get build-dep "${BUILD_DIR}" -y || echo "[WARN] apt-get build-dep failed; continuing with current environment"
else
    echo "[WARN] apt-get not found; skipping automatic build dependency installation"
    echo "[WARN] Passing -d to dpkg-buildpackage because RPM-installed dependencies are invisible to dpkg-checkbuilddeps"
    DPKG_EXTRA_ARGS+=("-d")
fi

echo "[INFO] Building DEB packages"
(
    cd "${BUILD_DIR}"
    dpkg-buildpackage -rfakeroot -us -uc "${DPKG_EXTRA_ARGS[@]}"
)

echo "[INFO] Done. Packages are generated under ${SCRIPT_DIR}"
