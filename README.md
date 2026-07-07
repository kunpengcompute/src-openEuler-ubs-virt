# ubs-virt

该仓库提供 `ubs-virt` 的 openEuler DEB 打包配置。

## 打包范围

当前一个源码包产出以下二进制包：

| 包名 | 内容 |
| --- | --- |
| `ubs-virt` | meta 包，依赖所有运行组件 |
| `virt-awaresched` | `vas_daemon`、`vasctl`、`vas-daemon.service` |
| `ubs-optimizer` | `ubs-opt`、`ubs-opt-guard`、`ubs-opt-tuner`、`config.json` |

`ubs-virt-enpu/vcann-rt` 当前不在 DEB 打包范围内。
`ubs-virt-ovs` 的打包脚本暂时保留在 `debian/` 目录中，但当前不生成对应 deb 包，也不会被 `ubs-virt` meta 包依赖。

## 构建

准备上游源码目录后执行：

```bash
./build-deb.sh ubs-virt 1.0.0 /path/to/ubs-virt
```

脚本会生成 `ubs-virt_1.0.0.orig.tar.gz`，拷贝本仓库的 `debian/` 目录，并执行 `dpkg-buildpackage -rfakeroot -us -uc`。

在 openEuler 容器里，构建依赖通过 `dnf` 安装，`dpkg` 无法识别 RPM 数据库中的依赖状态，因此脚本会自动给 `dpkg-buildpackage` 增加 `-d` 跳过 `dpkg-checkbuilddeps`。

## 自检

```bash
bash scripts/check-debian-packaging.sh
```
