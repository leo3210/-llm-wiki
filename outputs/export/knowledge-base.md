# Knowledge Base Export

**Generated**: 2026-04-24 18:54:31

## Table of Contents

- **Sources**
  - [All-in-One 3D Acceleration Sensor Based on Coded Liquid-Metal Triboelectric Nanogenerator](#3d-acceleration-sensor-teng)
- **Concepts**
  - [编码电极](#coded-electrode)
  - [液态金属](#liquid-metal)
  - [PTFE 刻蚀](#ptfe-etching)
  - [自供能传感器](#self-powered-sensor)
  - [摩擦纳米发电机](#triboelectric-nanogenerator)
- **Entities**
  - [Beijing Institute of Nanoenergy and Nanosystems](#beijing-institute-of-nanoenergy-and-nanosystems)
  - [Georgia Institute of Technology](#georgia-institute-of-technology)
  - [Southwest Jiaotong University](#southwest-jiaotong-university)
  - [Zhong Lin Wang](#zhong-lin-wang)


---

## SOURCES


### All-in-One 3D Acceleration Sensor Based on Coded Liquid-Metal Triboelectric Nanogenerator

*Date: 2026-04-24 | Tags: sensor, teng, accelerometer, vehicle-safety*


# All-in-One 3D Acceleration Sensor Based on Coded Liquid-Metal TENG

## Summary

本文介绍了一种基于编码液态金属摩擦纳米发电机（TENG）的一体化 3D 加速度传感器，用于车辆约束系统。该器件尺寸为 4.6 cm³，检测范围 0-100 m/s²，灵敏度 0.8 V/g，可实现 16 方向检测。通过 10 万次循环测试验证了长期稳定性。

## Key Points

- 器件体积极小（4.6 cm³），重量仅 3.6345 g
- 检测范围：0-100 m/s²（覆盖车辆碰撞等极端场景）
- 灵敏度：0.8 V/g
- 响应时间：100 m/s² 时仅 7 ms
- 采用编码电极设计，可实现 16 方向检测
- PTFE 薄膜刻蚀 2 分钟可提升输出电压约 3 倍
- 通过 1800 次（水平）和 10 万次（垂直）循环测试，输出稳定

## Pros

- **体积最小**：相比同类自供能 3D 加速度传感器，体积仅 4.6 cm³
- **检测范围最宽**：0-100 m/s²，覆盖车辆碰撞等极端场景
- **响应速度快**：高加速度下响应时间仅 7-36 ms
- **稳定性优异**：10 万次循环测试输出稳定
- **多方向检测**：编码电极设计支持 16 方向识别

## Cons

- **含汞（Hg）**：使用液态金属汞，存在环境和安全顾虑
- **灵敏度较低**：0.8 V/g 低于部分同类研究（如 Ref [8] 的 36.9 V/g）
- **加工精度高**：需要 PTFE 刻蚀、微流体通道等精密加工工艺
- **纳米线形成工艺敏感**：刻蚀时间不足（0.5 min）导致输出电压下降

## Concepts Extracted

- [[triboelectric-nanogenerator]]
- [[liquid-metal]]
- [[coded-electrode]]
- [[self-powered-sensor]]
- [[ptfe-etching]]

## Entities Extracted

- [[zhong-lin-wang]]
- [[beijing-institute-of-nanoenergy-and-nanosystems]]
- [[southwest-jiaotong-university]]
- [[georgia-institute-of-technology]]

## Contradictions

- None identified

## My Notes

- 这是一篇 Supplementary Information，主论文可能包含更详细的器件设计和实验数据
- 可进一步查询主论文获取完整信息
- 该研究与车辆安全系统相关，具有明确的商业应用前景

## Evolution Log

- 2026-04-24: 来源文件哈希变更，内容已重新提取



---

## CONCEPTS


### 编码电极

*Date: 2026-04-24 | Tags: electrode-design, sensor, signal-encoding | Confidence: low*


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



### 液态金属

*Date: 2026-04-24 | Tags: material-science, liquid-metal, functional-material | Confidence: low*


# 液态金属（Liquid Metal）

## Definition

液态金属（Liquid Metal）是指在室温或接近室温条件下呈液态的金属或合金。常见的室温液态金属包括镓基合金（如镓铟合金 Galinstan）和汞（Hg）。在 TENG 和柔性电子领域，液态金属因其流动性、导电性和可变形性而被广泛应用。

## Key Points

- **常见类型**：汞（Hg）、镓铟合金（Galinstan）、镓铟锡合金
- **特性**：高导电性、低粘度、表面张力大、室温流动性
- **应用**：柔性电极、可拉伸电路、TENG 摩擦层、微流体器件
- **环境顾虑**：汞具有毒性，镓基合金相对环保

## My Position

- 液态金属在 TENG 中作为可移动电极或摩擦层具有独特优势，可实现多方向检测
- 汞虽然性能优异，但出于环保考虑，未来应探索镓基合金等替代材料

## Contradictions

- None identified

## Sources

- [[3d-acceleration-sensor-teng]]

## Evolution Log

- 2026-04-24 (1 source): 初始概念创建，液态金属滴用于 TENG 加速度传感器



### PTFE 刻蚀

*Date: 2026-04-24 | Tags: material-processing, surface-treatment, ptfe | Confidence: low*


# PTFE 刻蚀（PTFE Etching）

## Definition

PTFE 刻蚀（PTFE Etching）是一种对聚四氟乙烯（PTFE）表面进行化学或物理处理，形成纳米结构（如纳米线、纳米孔）的表面改性技术。在 TENG 应用中，刻蚀后的 PTFE 表面粗糙度增加，摩擦电荷密度提高，从而显著提升输出电压。

## Key Points

- **刻蚀方法**：反应离子刻蚀（RIE）、氧等离子体处理、化学刻蚀
- **纳米结构形成**：刻蚀时间影响纳米线直径和高度
- **性能提升**：2 分钟刻蚀可提升 TENG 输出电压约 3 倍
- **工艺窗口**：刻蚀时间过短（0.5 min）导致刻蚀不完全，输出电压下降

## My Position

- PTFE 刻蚀是提升 TENG 性能的关键工艺步骤
- 存在最优刻蚀时间，需要实验优化

## Contradictions

- None identified

## Sources

- [[3d-acceleration-sensor-teng]]

## Evolution Log

- 2026-04-24 (1 source): 初始概念创建，用于提升 TENG 输出电压



### 自供能传感器

*Date: 2026-04-24 | Tags: sensor, energy-harvesting, iot | Confidence: low*


# 自供能传感器（Self-powered Sensor）

## Definition

自供能传感器（Self-powered Sensor）是一种无需外部电源供电，通过收集环境中的机械能、热能、光能等能量来维持工作的传感器。TENG 基自供能传感器利用摩擦纳米发电机将机械能转化为电能，为传感器节点供电。

## Key Points

- **能量来源**：机械振动、人体运动、车辆振动、风/水流等
- **优势**：无需电池、维护成本低、环保、适用于远程或植入式应用
- **应用领域**：物联网（IoT）、可穿戴设备、车辆监测、结构健康监测
- **挑战**：输出功率有限、能量管理电路设计复杂、环境适应性

## My Position

- 自供能传感器是 IoT 和边缘计算时代的关键技术方向
- TENG 基传感器在低频机械能收集场景具有独特优势

## Contradictions

- None identified

## Sources

- [[3d-acceleration-sensor-teng]]

## Evolution Log

- 2026-04-24 (1 source): 初始概念创建，3D 加速度传感器应用



### 摩擦纳米发电机

*Date: 2026-04-24 | Tags: energy-harvesting, nanogenerator, sensor | Confidence: low*


# 摩擦纳米发电机（Tribolectric Nanogenerator）

## Definition

摩擦纳米发电机（TENG）是一种基于摩擦起电效应和静电感应耦合的能源收集装置，可将机械能转化为电能。由 Zhong Lin Wang 团队于 2012 年首次提出，广泛应用于自供能传感器、微纳能源收集等领域。

## Key Points

- **工作原理**：两种不同材料的接触分离产生摩擦电荷，通过静电感应驱动电子在外电路中流动
- **四种工作模式**：垂直接触分离模式、水平滑动模式、单电极模式、自由层模式
- **优势**：高输出电压、低频机械能收集效率高、材料选择广泛、结构简单
- **局限性**：输出电流较小、阻抗匹配要求高、长期稳定性受环境影响

## My Position

- TENG 在自供能传感器领域具有独特优势，尤其适合低频、不规则机械运动场景
- 液态金属 TENG 是较新的分支，结合了液态金属的流动性和 TENG 的发电能力

## Contradictions

- None identified

## Sources

- [[3d-acceleration-sensor-teng]]

## Evolution Log

- 2026-04-24 (1 source): 初始概念创建，基于 TENG 的 3D 加速度传感器应用



---

## ENTITIES


### Beijing Institute of Nanoenergy and Nanosystems

*Date: 2026-04-24 | Tags: research-institute, nanotechnology, energy*


# 中国科学院北京纳米能源与系统研究所（Beijing Institute of Nanoenergy and Nanosystems）

## Description

中国科学院北京纳米能源与系统研究所（BINN）成立于 2012 年，由中国科学院和北京市共建，王中林担任外籍主任。研究所专注于纳米能源与纳米系统领域的基础研究和应用开发。

## Key Contributions

- 摩擦纳米发电机（TENG）技术的发源地
- 在 Nano Energy、ACS Nano 等期刊发表大量高影响力论文
- 推动 TENG 技术在物联网、可穿戴设备、生物医学等领域的应用

## Related Concepts

- [[triboelectric-nanogenerator]]
- [[self-powered-sensor]]

## Sources

- [[3d-acceleration-sensor-teng]]



### Georgia Institute of Technology

*Date: 2026-04-24 | Tags: university, usa, engineering*


# 佐治亚理工学院（Georgia Institute of Technology）

## Description

佐治亚理工学院（Georgia Tech）位于美国亚特兰大，是世界顶尖的公立研究型大学，以工程、科学和技术领域教育研究著称。

## Key Contributions

- 王中林教授在此工作期间发明了摩擦纳米发电机（TENG）
- 在纳米技术、材料科学、可再生能源等领域具有全球影响力

## Related Concepts

- [[triboelectric-nanogenerator]]

## Sources

- [[3d-acceleration-sensor-teng]]



### Southwest Jiaotong University

*Date: 2026-04-24 | Tags: university, china, materials-science*


# 西南交通大学（Southwest Jiaotong University）

## Description

西南交通大学（SWJTU）位于四川省成都市，是教育部直属全国重点大学，国家"211 工程"和"双一流"建设高校。学校以工科见长，在材料科学、轨道交通等领域具有优势。

## Key Contributions

- 在摩擦纳米发电机、柔性电子、智能材料等领域有深入研究
- 与中科院纳米能源所等机构合作开展 TENG 应用研究

## Related Concepts

- [[triboelectric-nanogenerator]]
- [[liquid-metal]]

## Sources

- [[3d-acceleration-sensor-teng]]



### Zhong Lin Wang

*Date: 2026-04-24 | Tags: researcher, nanogenerator, materials-science*


# Zhong Lin Wang（王中林）

## Description

王中林（Zhong Lin Wang），中国科学院北京纳米能源与系统研究所外籍主任，佐治亚理工学院 Regents' Professor。国际纳米能源领域先驱，摩擦纳米发电机（TENG）的发明者。

## Key Contributions

- 2012 年首次提出摩擦纳米发电机（TENG）概念
- 在纳米发电机、压电电子学、纳米能源领域发表大量高影响力论文
- 推动 TENG 在自供能传感器、微纳能源收集等领域的应用
- 创办《Nano Energy》期刊并担任主编

## Related Concepts

- [[triboelectric-nanogenerator]]
- [[self-powered-sensor]]

## Sources

- [[3d-acceleration-sensor-teng]]


