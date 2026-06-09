%global version    1.0.0
%global release_version 4
%global __strip /bin/true
%define debug_package %{nil}

Name:       ubs-virt
Version:    %{version}
Release:    %{release_version}
Summary:    ubs-virt meta package
License:    MulanPSL2
URL:        https://atomgit.com/openeuler/ubs-virt
Source0:    %{name}.tar.gz
Provides:   %{name}

ExclusiveArch: aarch64

BuildRequires: gcc-c++
BuildRequires: gcc
BuildRequires: cmake
BuildRequires: make
BuildRequires: patch
BuildRequires: libvirt-devel
BuildRequires: libboundscheck
BuildRequires: bpftool
BuildRequires: libbpf
BuildRequires: pkgconfig
BuildRequires: libbpf-devel
BuildRequires: clang
BuildRequires: rapidjson-devel

Requires: %{name}-awaresched = %{version}-%{release}
Requires: %{name}-optimizer = %{version}-%{release}

%description
ubs-virt is a meta package. It installs ubs-virt-awaresched and ubs-virt-optimizer.

%define service_name vas-daemon.service
%define project_dir %{_builddir}/%{name}
%define awaresched_dir %{project_dir}/virt-awaresched
%define optimizer_dir %{project_dir}/virt-optimizer

%package awaresched
Summary: ubs-virt awaresched package
Requires: libvirt
Requires: libboundscheck
Requires: libcap
Requires: systemd

%description awaresched
ubs-virt-awaresched provides the virt-awaresched service and command line tools.

%package optimizer
Summary: ubs virt optimizer package
Requires: /bin/sh
Requires: clang
Requires: cmake
Requires: make
Requires: libbpf-devel
Requires: bpftool
Requires: libbpf

%description optimizer
The ubs-virt-optimizer tool can identify bottlenecks in Ascend virtualization scenarios, optimize their deployment, and handle the necessary adjustments.

%prep
%setup -q -T -b 0 -c -n ubs-virt

%build
echo "=== BUILD: virt-awaresched ==="
if cd virt-awaresched; then
    if ! bash build.sh; then
        echo "[ERROR] Failed to build virt-awaresched"
        exit 1
    fi
    cd -
else
    echo "[ERROR] Failed to change directory to virt-awaresched"
    exit 1
fi

echo "=== BUILD: virt-optimizer ==="
cd %{project_dir}

USR_VMLINUX_H_PATH=/usr/include/vmlinux.h
VMLINUX_H_PATH=%{optimizer_dir}/ebpf/src/client/bpfs/vmlinux.h

if [ ! -f "$VMLINUX_H_PATH" ]; then
    if [ -f "$USR_VMLINUX_H_PATH" ]; then
        echo "Use /usr/include/vmlinux.h in the system"
        cp "$USR_VMLINUX_H_PATH" "$VMLINUX_H_PATH"
    else
        echo "Generate vmlinux.h from kernel"
        bpftool btf dump file /sys/kernel/btf/vmlinux format c > "$VMLINUX_H_PATH" || {
            echo "[ERROR] Failed to generate vmlinux.h"
            exit 1
        }
        echo "vmlinux.h generated successfully"
    fi
else
    echo "The source code directory already contains vmlinux.h"
fi

echo "=== BUILD: cmake configure virt-optimizer ==="
cmake -S virt-optimizer/ebpf -B virt-optimizer/build/release -DCMAKE_BUILD_TYPE=Release || {
    echo "[ERROR] cmake configure failed for virt-optimizer"
    exit 1
}

echo "=== BUILD: cmake build virt-optimizer ==="
cmake --build virt-optimizer/build/release --parallel || {
    echo "[ERROR] cmake build failed for virt-optimizer"
    exit 1
}

%install
echo "=== INSTALL: virt-awaresched ==="
mkdir -p %{buildroot}/var/log/vas
mkdir -p %{buildroot}/usr/local/vas/bin
mkdir -p %{buildroot}/usr/local/bin
mkdir -p %{buildroot}/var/run/vas
mkdir -p %{buildroot}/usr/lib/systemd/system

cp %{awaresched_dir}/build/bin/vas_daemon %{buildroot}/usr/local/vas/bin/
cp %{awaresched_dir}/build/bin/vasctl %{buildroot}/usr/local/bin/
cp %{awaresched_dir}/%{service_name} %{buildroot}/usr/lib/systemd/system/

echo "=== INSTALL: virt-optimizer ==="
install -D -m 0755 %{optimizer_dir}/build/release/src/client/ubs-opt %{buildroot}/usr/local/sbin/ubs-opt
install -D -m 0755 %{optimizer_dir}/build/release/src/server/ubs-opt-guard %{buildroot}/usr/local/sbin/ubs-opt-guard
install -D -m 0755 %{optimizer_dir}/build/release/src/optimizer/ubs-opt-tuner %{buildroot}/usr/local/sbin/ubs-opt-tuner
install -D -m 0644 %{optimizer_dir}/ebpf/src/default_config.json %{buildroot}/usr/local/sbin/ubs-optimizer/config.json

%pre awaresched
set -e
if systemctl cat %{service_name} >/dev/null 2>&1 ; then
    systemctl stop %{service_name} || true
    systemctl disable %{service_name} || true
fi

%post awaresched
set -e
systemctl daemon-reload
systemctl enable %{service_name}
if ! systemctl is-active --quiet %{service_name}; then
    systemctl start %{service_name}
fi

%preun awaresched
set -e
if [ "$1" -ne 0 ]; then
    echo "skip preun"
    exit 0
fi

if systemctl cat %{service_name} >/dev/null 2>&1 ; then
    systemctl stop %{service_name} || true
    systemctl disable %{service_name} || true
fi

if systemctl list-units --type=service | grep -q %{service_name}; then
    systemctl reset-failed %{service_name} || true
fi

service_file="/etc/systemd/system/vas-daemon.service"
if [ -f "$service_file" ]; then
    rm -rf $service_file
fi

systemctl daemon-reload

%postun awaresched
if [ "$1" -ne 0 ]; then
    echo "skip postun"
    exit 0
fi

if [ -d /usr/local/vas ]; then
    rm -rf /usr/local/vas
fi

if [ -d /var/run/vas ]; then
    rm -rf /var/run/vas
fi

%files

%files awaresched
%attr(0550, root, root) %dir /usr/local/vas
%attr(0500, root, root) %dir /usr/local/vas/bin
%attr(0750, root, root) %dir /var/log/vas
%attr(0700, root, root) %dir /var/run/vas
%attr(0500, root, root) /usr/local/vas/bin/vas_daemon
%attr(0500, root, root) /usr/local/bin/vasctl
%attr(0644, root, root) /usr/lib/systemd/system/vas-daemon.service

%files optimizer
%attr(0755, root, root) /usr/local/sbin/ubs-opt
%attr(0755, root, root) /usr/local/sbin/ubs-opt-guard
%attr(0755, root, root) /usr/local/sbin/ubs-opt-tuner
%dir %attr(0755, root, root) /usr/local/sbin/ubs-optimizer
%attr(0644, root, root) /usr/local/sbin/ubs-optimizer/config.json

%changelog
* Sat Jun 06 2026 l30067380 <l30067380@users.noreply.gitcode.com> - 1.0.0-4
- Add ubs-virt-optimizer subpackage and make ubs-virt a meta package

* Thu May 28 2026 l30067380 <l30067380@users.noreply.gitcode.com> - 1.0.0-3
- Add ubs-virt-optimizer subpackage and make ubs-virt a meta package

* Fri Apr 24 2026 Zeren Lu <luzeren@h-partners.com> - 1.0.0-2
- Package init

* Fri Apr 24 2026 Zeren Lu <luzeren@h-partners.com> - 1.0.0-1
- Package init