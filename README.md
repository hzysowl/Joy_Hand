# Joy Hand · 机械手与乐器演奏实验

## 五指右手与古典吉他 · 复现方案

[方案和验收目标](ORCA_Guitar/README.md) · [整机概念图](ORCA_Guitar/whole-view.png) · [对弦近景](ORCA_Guitar/macro-view.png) · [Base 飞特版分盘索引](ORCA_Guitar/plates.csv)

按 ORCA v2 右手建立静态对弦模型。首个目标为食指、中指交替拨一弦。图中支架与吉他为示意，尚未试制。

## ORCA 双电机拮抗食指　0.2

[40 秒三维演示](ORCA_Dual/demo/Joy-Hand.mp4) · [交互版下载](ORCA_Dual/demo/Joy-Hand.html) · [演示章节与计算假设](ORCA_Dual/demo/README.md)

[设计和装配](ORCA_Dual/README.md) · [总装 STEP](ORCA_Dual/CAD/dual.step) · [打印件](ORCA_Dual/STL) · [采购表](ORCA_Dual/BOM.csv) · [接线与调试](ORCA_Dual/docs/CONTROL.md) · [Pico 固件](ORCA_Dual/firmware/joy_dual.uf2)

沿用 0.1 的 01、02 和两级弹簧。两只 SC09 分别收放一条腱，AS5600 读关节角，独立称重梁读两侧张力。用于一个关节的角度与刚度试验。尚未实物试制。ORCA Hand by ORCA Dexterity, Inc. — CC BY 4.0。[来源和许可](ORCA_PIP/NOTICE.md)

![双电机、双张力传感器与关节角度计装配示意](ORCA_Dual/docs/assembly.png)

## ORCA 食指可变刚度试验　0.1

[装配与采购](ORCA_PIP/README.md) · [打印件](ORCA_PIP/STL) · [离线演示](ORCA_PIP/lab.html) · [刚度测量](ORCA_PIP/experiments/README.md) · [来源与许可](ORCA_PIP/NOTICE.md)

使用 ORCA Base v2 的食指近节和末节改制，独立于下方的双轴拨弦指。先用手动调节的拮抗双腱和分段弹簧检验被动刚度。尚未试制。ORCA Hand by ORCA Dexterity, Inc. — CC BY 4.0。

![单关节台架设计图](ORCA_PIP/figures/bench.png)

## 双自由度拨弦指　Finger2 R1.1

第一台样机要做成一件事。**拨响古典吉他最外侧的一弦，抬离，再安静地回到准备位置。** 同一块固定指腹配硬质指尖。A 舵机负责拨弦，B 舵机抬起整根手指。当前版本为 **Finger2 R1.1，待试制**。

[装配手册 PDF](docs/Joy_Hand_F2.pdf)　·　[采购表 CSV](docs/BOM.csv)　·　[第一件先打印 00](Finger2/STL/00_coupon.stl)　·　[全部 STL](Finger2/STL)　·　[STEP 总装](Finger2/CAD/assembly.step)

![双轴指装配示意，红线拨弦、黄线抬起、紫线回位](docs/figures/iso.png)

## 第一次动手

1. **备件**　选择两只飞特 FEETECH FS90 位置版，排除 FS90R。另备独立支架和废尼龙线。20 项预算合计约 197–531 元，含支架与按用量计的线材，不含工具、运费及整卷差额。价格为估计。
2. **试装**　按毫米 100% 切片，先试 00 检查窗口、安装耳和 M4 轴孔。通过后打印 01–06 各一件。04 用 TPU，其余用硬料。主件最大 142 × 53 mm。
3. **装配**　看手册第 2–5 页。用独立桌夹支架，先装 O、P 两轴，空载上电回中，断电装盘，再接四路腱绳。支架和紧固件需另备。
4. **试拨**　按[控制与使用流程](docs/OPERATE.md)做单轴点动和架空循环。按钮松开会停发 PWM，手臂可能下落。仿弦通过后再靠近吉他。
5. **记录**　按[十二周实验安排](docs/PLAN.md)保存失败样本和实录。乐句独立于设备，换机构后重新标定对应动作。

## 工程导航

| 想做的事 | 从这里进入 |
| --- | --- |
| 看装配、轴向叠放、腱绳与接线 | [8 页手册](docs/Joy_Hand_F2.pdf) · [源稿](docs/manual.html) · [走线图](docs/figures/routing.svg) · [接线图](docs/figures/wiring.svg) |
| 购买、确认规格或试装 | [BOM 与购买状态](docs/BOM.csv) · [尺寸、依据及取舍](docs/DESIGN.md) |
| 按实际舵机改尺寸、重跑验证 | [CadQuery 源码](Finger2/CAD/build.py) · [检查脚本及结果](Finger2/check) · [复现方法](docs/DESIGN.md#复现) |
| 驱动 Pico，记录动作参数 | [MicroPython](Finger2/control) · [标定与试拨](docs/OPERATE.md) · [记录模板](docs/run_log.csv) |
| 训练力度映射和回放八音 | [学习脚本与模拟数据](Finger2/skill) · [乐句文件](Finger2/control/phrase.json) · [离线录音分析页](legacy/single-axis/start.html) |
| 回顾单轴试件 | [第一版模型及说明](legacy/single-axis)　两个版本的打印件不能混装 |

## 动作与验证范围

![正视走线和首弦位置](docs/figures/routing.svg)

标称指端横扫 10.63 mm。抬离时同时上升 6.48 mm、向外移动 3.97 mm，所以先从外侧一弦开始。示例模型的高位横向回程净空为 5.60 mm，刚开始抬离时仅约 0.98 mm。见[轨迹](docs/figures/trajectory.svg)和[计算结果](Finger2/check/validation.json)。

已完成 7 个 STL 的网格检查、STEP 重读、9 个关节姿态下的零件相交检查、404 个指尖轨迹采样、模拟引脚测试和合成 WAV 的离线分析测试。**尚未实物打印、通电或在真琴上验证**。软垫胶接、线结摩擦、轴隙、动态弦振、实测力度和寿命均待验证。

这版只处理单根空弦，控制器没有指尖力与实际角度反馈。可复用的是相对时值、力度意图和实验方法。多指、跨乐器动作以及对音乐的理解都需要后续独立研究。

> 仓库公开。实录、私有标定和待审核数据请放在 `Finger2/local/`，该目录默认被 Git 忽略。下载整个仓库后可在本地打开 HTML 页面。
