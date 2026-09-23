# ubs-virt

## 介绍

Ubs-virt supports virtualization and pooling, live migration policy decision, fast recovery and disaster recovery, and fast communication between VMs and containers, significantly improving virtualization performance.

## 涉及组件

1. virt-awaresched: virt-awaresched提供对虚拟化调度调优的服务，减少vCPU无意义迁移的性能开销，提升虚机的线性度。
2. ubs-virt-optimizer: ubs-virt-optimizer 针对华为昇腾服务器场景，提供NPU直通虚拟机的优化分析与建议

本源码包和 RPM 仅包含 virt-awaresched 与 virt-optimizer。
