# ubs-virt

This repository provides openEuler DEB packaging metadata for `ubs-virt`.

## Package Scope

One source package currently produces the following binary packages:

| Package | Contents |
| --- | --- |
| `ubs-virt` | Meta package depending on all runtime components |
| `virt-awaresched` | `vas_daemon`, `vasctl`, `vas-daemon.service` |
| `ubs-optimizer` | `ubs-opt`, `ubs-opt-guard`, `ubs-opt-tuner`, `config.json` |

`ubs-virt-enpu/vcann-rt` is intentionally out of scope for this DEB packaging.
The `ubs-virt-ovs` packaging scripts are kept under `debian/`, but the package
is not built and is not pulled in by the `ubs-virt` meta package.

## Build

Run the packaging script with an upstream source tree:

```bash
./build-deb.sh ubs-virt 1.0.0 /path/to/ubs-virt
```

The script creates `ubs-virt_1.0.0.orig.tar.gz`, copies this repository's `debian/` directory, and runs `dpkg-buildpackage -rfakeroot -us -uc`.

In an openEuler container, build dependencies are installed by `dnf`. Because `dpkg` cannot see RPM-installed dependencies, the script automatically adds `-d` to `dpkg-buildpackage` when `apt-get` is unavailable.

## Check

```bash
bash scripts/check-debian-packaging.sh
```
