# Attribution and changes / 来源与改动

**ORCA Hand by ORCA Dexterity, Inc. — CC BY 4.0**
Copyright (c) 2026 ORCA Dexterity, Inc.

[Hardware source, pinned revision](https://github.com/orcahand/orcahand_hardware/tree/0ce26465a4f67c8ab3391cf157853ac24b1fb9c1/orca_v2/base/01_Fingers) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [Unmodified upstream license](upstream/LICENSE)

This is an independent Joy Hand PIP test fixture. ORCA Dexterity and DLR have not endorsed it. No patent or trademark rights are implied. Retain this notice and the original license when redistributing the designs.

| Unmodified source under orca_v2/base/01_Fingers | Local copy | Git blob |
| --- | --- | --- |
| step_files/I-PP.step | upstream/I-PP.step | 5fa24f3879f40f5ab4424e216c505cabc784d119 |
| step_files/I-IP.step | upstream/I-IP.step | fc90274eeddf9ef305a266137b65077f45ff35a3 |
| I-PP.stl | upstream/I-PP.stl | 5b05437e1ed06d754b166d5d7321a662e762cf1b |
| I-IP.stl | upstream/I-IP.stl | 673cbacb93ae97a98aeae676eed8f1ca36e4251b |

The ORCA-based derivatives here are shared with attribution under CC BY 4.0. Joy Hand changes to the source geometry include a fixed support and board interface for the proximal phalanx, twin external cable arms, a load-test boss on the distal segment, a translated origin and print orientations. The assembly, images and drawings depict that modified geometry. The joint is intentionally isolated. The added external cable route does not reproduce the original internal routing. These files do not change the license of other folders.

原始 STEP 和 STL 均按原字节保存。打印请用本目录的 STL 子目录。01 带固定支座，02 带外置拉臂和加载孔。改件用于台架试验，不能直接装回 ORCA 整手。独立张紧、分段弹簧和测量流程为本试验设计。未复制 DLR 图纸、ORCA 控制库、第三方照片或官方装配视频。

[DLR David-Hand 研究介绍](https://www.dlr.de/en/rm/research/robotic-systems/hands/david-hand) 提供拮抗驱动与非线性弹性元件的原理参考。[ORCA 论文](https://arxiv.org/abs/2504.04259)、[关节定义](https://github.com/orcahand/orcahand_description)、[原装手指装配补充说明](https://github.com/orcahand/orcahand_hardware/blob/0ce26465a4f67c8ab3391cf157853ac24b1fb9c1/orca_v2/base/ASSEMBLY_ADDENDUM.md)用于核对架构与接口。
