---
type: concept
title: "编码电极"
date: 2026-04-24
updated: 2026-04-24
tags: [electrode-design, sensor, signal-encoding]
source_count: 1
confidence: low
domain_volatility: medium
last_reviewed: 2026-04-24
aliases: ["Coded Electrode", "编码电极设计"]
---

# 编码电极（Coded Electrode）

## Definition

编码电极（Coded Electrode）是一种通过特定电极图案设计实现信号编码的技术。在 TENG 传感器中，通过设计不同宽度和排列的电极，配合液态金属滴的移动，产生独特的电压信号序列，从而识别运动方向或位置。

## Key Points

- **编码原理**：利用电极宽度和间距的二进制编码（如 0111, 1001, 1100, 1110）
- **方向识别**：4 个编码电极可实现 16 方向检测
- **优势**：无需额外电路即可实现方向编码，简化系统设计
- **设计约束**：电极宽度（1 mm）和间距（0.5 mm）影响信号质量

## My Position

- 编码电极设计是 TENG 传感器实现多功能检测的创新方法
- 相比传统多电极方案，编码电极减少了引线数量和信号处理复杂度

## Contradictions

- None identified

## Sources

- [[3d-acceleration-sensor-teng]]

## Evolution Log

- 2026-04-24 (1 source): 初始概念创建，用于 16 方向加速度检测
