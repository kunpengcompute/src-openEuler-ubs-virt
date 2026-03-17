# -*- rpm-spec -*-
Name:        ubs-virt
Version:     1.0.0
Release:     1
Summary:     ubs virt optimizer package
License:     Mulan PSL v2
URL:         https://atomgit.com/openeuler/ubs-virt
Source0:     %{name}-%{version}.tar.gz
Group: System Environment/Base
Vendor: Huawei Technologies Co., Ltd.

%global debug_package %{nil}

BuildRequires: cmake, make, gcc, gcc-c++, bpftool libbpf pkgconfig libbpf-devel clang
Requires:      /bin/sh  clang cmake make libbpf-devel bpftool libbpf

%description
The ubs-virt-optimizer tool can identify bottlenecks in Ascend virtualization scenarios, optimize their deployment, and handle the necessary adjustments.

%prep
echo "=== PREP: Unzip the source code ==="
%setup -q -n %{name}-%{version}

%build
echo "=== BUILD: prepare vmlinux.h ==="
cd %{_builddir}/%{name}-%{version}

USR_VMLINUX_H_PATH=/usr/include/vmlinux.h
VMLINUX_H_PATH=%{_builddir}/%{name}-%{version}/virt-optimizer/ebpf/src/client/bpfs/vmlinux.h

if [ ! -f "$VMLINUX_H_PATH" ]; then
    if [ -f "$USR_VMLINUX_H_PATH" ]; then
        echo "Use /usr/include/vmlinux.h in the system"
        cp "$USR_VMLINUX_H_PATH" "$VMLINUX_H_PATH"
    else
        echo "Generate vmlinux.h from kernel"
        bpftool btf dump file /sys/kernel/btf/vmlinux format c > "$VMLINUX_H_PATH" || { echo "生成 vmlinux.h 失败"; exit 1; }
        echo "vmlinux.h generated successfully"
    fi
else
    echo "The source code directory already contains vmlinux.h"
fi

echo "=== BUILD: cmake build ==="
echo "=== BUILD: cmake configure ==="
cmake -S virt-optimizer/ebpf -B virt-optimizer/build/release -DCMAKE_BUILD_TYPE=Release \
      || { echo "cmake configure failed"; exit 1; }

echo "=== BUILD: cmake build ==="
cmake --build virt-optimizer/build/release --parallel \
      || { echo "cmake build failed"; exit 1; }

%install
echo "=== INSTALL: Copy executable file and configuration ==="
set -x
install -D -m 0755 virt-optimizer/build/release/src/client/ubs-opt %{buildroot}/usr/local/sbin/ubs-opt
install -D -m 0755 virt-optimizer/build/release/src/server/ubs-opt-guard %{buildroot}/usr/local/sbin/ubs-opt-guard
install -D -m 0755 virt-optimizer/build/release/src/optimizer/ubs-opt-tuner %{buildroot}/usr/local/sbin/ubs-opt-tuner
install -D -m 0644 virt-optimizer/ebpf/src/default_config.json %{buildroot}/usr/local/sbin/ubs-optimizer/config.json
mkdir -p %{buildroot}/usr/share/doc/%{name}
echo "ubs-virt meta package - the actual binaries are in ubs-optimizer subpackage." > %{buildroot}/usr/share/doc/%{name}/README
set +x

%package -n ubs-virt-optimizer
Summary: ubs optimizer binary package
Requires: /bin/sh

%description -n ubs-virt-optimizer
The ubs-virt subpackage, the real product.

%files
%doc /usr/share/doc/%{name}/README

%files -n ubs-virt-optimizer
%doc /usr/share/doc/%{name}/README
%attr(755,root,root) /usr/local/sbin/ubs-opt
%attr(755,root,root) /usr/local/sbin/ubs-opt-guard
%attr(755,root,root) /usr/local/sbin/ubs-opt-tuner
%dir %attr(755,root,root) /usr/local/sbin/ubs-optimizer
%attr(644,root,root) /usr/local/sbin/ubs-optimizer/config.json


%changelog
* Mon Mar 17 2026 luojinjie <luojinjie1@h-partners.com> - 1.0.0-1
- Initial release of ubs-virt