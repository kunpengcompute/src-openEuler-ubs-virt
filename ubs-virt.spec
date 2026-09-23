%global version    1.0.0
%global release_version 4

Name:       ubs-virt
Version:    %{version}
Release:    %{release_version}%{?dist}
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
BuildRequires: bc
BuildRequires: systemd
BuildRequires: kernel-headers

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
%{?systemd_requires}

%description awaresched
ubs-virt-awaresched provides the virt-awaresched service and command line tools.

%package optimizer
Summary: ubs virt optimizer package
Requires(post): systemd
Requires: /bin/sh
Requires: libbpf

%description optimizer
The ubs-virt-optimizer tool can identify bottlenecks in Ascend virtualization scenarios, optimize their deployment, and handle the necessary adjustments.

%prep
%setup -q -n ubs-virt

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

echo "=== BUILD: cmake configure virt-optimizer ==="
cmake -S virt-optimizer/ebpf -B virt-optimizer/build/release -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_FLAGS_RELEASE="%{optflags}" -DCMAKE_CXX_FLAGS_RELEASE="%{optflags}" || {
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
mkdir -p %{buildroot}%{_libexecdir}/vas
mkdir -p %{buildroot}%{_bindir}
mkdir -p %{buildroot}%{_unitdir}

cp %{awaresched_dir}/build/bin/vas_daemon %{buildroot}%{_libexecdir}/vas/
cp %{awaresched_dir}/build/bin/vasctl %{buildroot}%{_bindir}/
sed 's|ExecStart=/usr/bin/vas_daemon|ExecStart=%{_libexecdir}/vas/vas_daemon|' %{awaresched_dir}/%{service_name} > %{buildroot}%{_unitdir}/%{service_name}

echo "=== INSTALL: virt-optimizer ==="
install -D -m 0755 %{optimizer_dir}/build/release/src/client/ubs-opt %{buildroot}%{_sbindir}/ubs-opt
install -D -m 0755 %{optimizer_dir}/build/release/src/server/ubs-opt-guard %{buildroot}%{_sbindir}/ubs-opt-guard
install -D -m 0755 %{optimizer_dir}/build/release/src/optimizer/ubs-opt-tuner %{buildroot}%{_sbindir}/ubs-opt-tuner
install -D -m 0644 %{optimizer_dir}/ebpf/src/default_config.json %{buildroot}%{_sysconfdir}/ubs-optimizer/config.json

install -D -m 0644 /dev/null %{buildroot}%{_tmpfilesdir}/ubs-virt.conf
echo 'd /run/vas 0700 root root -' > %{buildroot}%{_tmpfilesdir}/ubs-virt.conf
install -D -m 0644 /dev/null %{buildroot}%{_tmpfilesdir}/ubs-optimizer.conf
echo 'd /run/ubs-optimizer 0755 root root -' > %{buildroot}%{_tmpfilesdir}/ubs-optimizer.conf

%post optimizer
%tmpfiles_create %{_tmpfilesdir}/ubs-optimizer.conf

%post awaresched
%tmpfiles_create %{_tmpfilesdir}/ubs-virt.conf
%systemd_post %{service_name}

%preun awaresched
%systemd_preun %{service_name}

%postun awaresched
%systemd_postun %{service_name}

%files

%files awaresched
%{_tmpfilesdir}/ubs-virt.conf
%attr(0500, root, root) %dir %{_libexecdir}/vas
%attr(0750, root, root) %dir /var/log/vas
%attr(0500, root, root) %{_libexecdir}/vas/vas_daemon
%attr(0500, root, root) %{_bindir}/vasctl
%attr(0644, root, root) %{_unitdir}/vas-daemon.service

%files optimizer
%{_tmpfilesdir}/ubs-optimizer.conf
%attr(0755, root, root) %{_sbindir}/ubs-opt
%attr(0755, root, root) %{_sbindir}/ubs-opt-guard
%attr(0755, root, root) %{_sbindir}/ubs-opt-tuner
%dir %attr(0755, root, root) %{_sysconfdir}/ubs-optimizer
%config(noreplace) %attr(0644, root, root) %{_sysconfdir}/ubs-optimizer/config.json

%changelog
* Sat Jun 06 2026 l30067380 <l30067380@users.noreply.gitcode.com> - 1.0.0-4
- Add ubs-virt-optimizer subpackage and make ubs-virt a meta package

* Thu May 28 2026 l30067380 <l30067380@users.noreply.gitcode.com> - 1.0.0-3
- Add ubs-virt-optimizer subpackage and make ubs-virt a meta package

* Fri Apr 24 2026 Zeren Lu <luzeren@h-partners.com> - 1.0.0-2
- Package init

* Fri Apr 24 2026 Zeren Lu <luzeren@h-partners.com> - 1.0.0-1
- Package init