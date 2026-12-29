# Joy Hand · 古典吉他右手概念验证

**首个成品目标**　独立桌架上的五指右手能张合、对指、归位。对准古典吉他后，食指 i 与中指 m 交替弹一弦空弦，重音可辨，回程不二次触弦。完成一次演示后可以原位重复。这里把「70%」用作项目范围，未按比例计算研发进度。

![ORCA 右手与古典吉他，独立桌架概念渲染](whole-view.png)

[指尖近景](macro-view.png) · [按打印盘整理的零件索引](plates.csv) · [静态几何结果](geometry.json) · [八音节奏草案](phrase.csv)

图中右手姿态使用官方 ORCA v2 右手描述模型。食指和中指用金色标出。前臂外壳是官方简化包络，图中的调节架、铭牌、配色和琴体是 Joy Hand 的概念设计。尚无支架加工图、整手实物、实际轨迹或演奏录音。桌架需要承受前臂悬臂载荷并刚性夹固在桌面，配机械防坠。琴体仅由带软垫的琴托支撑。

## 从哪个版本开始

目标为 **ORCA Hand v2 Base 右手、Feetech 塔架、标准五指、完整前臂与手腕**。拇指四轴，其余四指各三轴，另有腕轴，总计 17 个主动轴。装配可一次按整手规划，经费和工时优先给可靠的传动、腕部支撑和可重复定位。拿到匹配的整套散件或装配好的同版右手，可以省掉分散采购和多个非打印件的加工风险。

| 环节 | 固定参考与选择 |
|---|---|
| 机械 | [硬件仓库](https://github.com/orcahand/orcahand_hardware/tree/0ce26465a4f67c8ab3391cf157853ac24b1fb9c1) 的 [Prints-1100.3mf](https://github.com/orcahand/orcahand_hardware/blob/0ce26465a4f67c8ab3391cf157853ac24b1fb9c1/orca_v2/base/Prints-1100.3mf)。跳过第 1 盘，飞特用第 2 盘。第 3 盘卷轮与棘轮，第 4、5 盘为 TPU 皮肤，第 6、7 盘含左右手和共用件，第 8、9 盘有外壳与外观件 |
| 非打印件 | 第 10 盘明确不推荐 FDM，核对 SpoolHolder、SpoolTensioner 与安装接口。[加工参考目录](https://github.com/orcahand/orcahand_hardware/tree/0ce26465a4f67c8ab3391cf157853ac24b1fb9c1/orca_v2/base/06_CNC) 不能替代完整供应商报价单。桌架接口取决于选定的后端固定结构，FrankaConnector 按需选 |
| 电机 | [官方驱动型号](https://github.com/orcahand/orca_core/blob/4d7cd9a3820a5b566023d92d99c67e6305c0c3a4/orca_core/constants.py#L180) 指向手指 HLS3915 系列 ×16、腕 HLS3930 系列 ×1。[右手映射](https://github.com/orcahand/orca_core/blob/4d7cd9a3820a5b566023d92d99c67e6305c0c3a4/orca_core/models/v2/orcahand-right/config.yaml) 按每轴一台电机配置。购买前向供应商确认型号后缀、舵盘、尺寸、通信接口、额定电压和回读型号，先试各一只 |
| 走线 | [装配视频](https://www.youtube.com/watch?v=TgIz7HiyaoU) 与 [V2 装配补充](https://github.com/orcahand/orcahand_hardware/blob/0ce26465a4f67c8ab3391cf157853ac24b1fb9c1/orca_v2/base/ASSEMBLY_ADDENDUM.md) 配套看。V1100 卷轮为四孔，V1000 为五孔。预先核对腕销、轴承、拇指槽、掌部与塔架各 32 条 PTFE 导管，以及掌皮安装次序 |
| 皮肤 | 先用匹配外形试装。TPU 便于快速试打，官方提醒掌皮配合尚待确认，也提供硅胶浇注模具。先在独立尼龙弦上测出弦干净程度，过黏会拖弦。目标为固定指腹直接拨弦，无外夹拨片 |
| 软件 | 用 [orca_ui](https://github.com/orcahand/orca_ui) 的 `uv run orca-ui --mock` 先熟悉调试流程。再按 [orca_core](https://github.com/orcahand/orca_core/tree/4d7cd9a3820a5b566023d92d99c67e6305c0c3a4) 核对实际板卡、版本、方向、限流、张紧与标定。v2.0 和 v2.1 张紧脚本不同。3MF 盘号及 1100 文件名不能确定电子版本 |

**采购前核对**　让供应商分别报价 16 台手指电机、1 台腕电机、加工件、轴承销轴与紧固件、皮肤、绳与套管、主板与通信、接线和电源，再加桌架、急停、模拟弦与备件。每台指电机差价 50 元，整手就相差 800 元。本目录 CSV 只统计 3MF 内的零件实例，含备件及左右件，不能按列求和当采购清单。先核对打印机工作空间和耗材配置，按实机重新切片。

[中文复现记录](https://github.com/jb6396892-byte/orca-hand-v2-feetech-build-log-seu) 可参考飞特采购、掌皮安装和接线排错。该记录采用较早的 1000 系列文件，记录中仍有未完成的控制和验收项目。以本页锁定的官方版本为机械基准，避免混用零件。

已有的 [ORCA Dual 0.2](../ORCA_Dual) 用两台 SC09 研究一个关节的共同预紧与被动刚度。保留台架来筛选线材和测试指腹。0.2 的外置拉臂、卷轮、供电与 Pico 固件不能直接接入 ORCA 整手。整手第一阶段把力度作为拨弦速度、入弦深度、音量反馈的实验变量。原版传动没有 0.2 的双侧独立预紧能力。

## 首轮验收

1. **先干跑。** 整手离琴，关节逐一核对方向和行程。检查急停与失电后下落，手腕与桌架有硬限位。标定在远离琴和人体处进行，标定程序可能主动顶到关节限位。
2. **固定腕位，在架空的备用尼龙弦试验。** 食指先独立完成靠近、带弦、出弦、抬离、复位，再对中指重复。用各指已有的掌指和指间关节合成回程。先锁定外部支架。如果扫到邻弦，先调手腕姿态与横向偏置，再判断是否需要额外抬离轴。
3. **切换到真琴前测尺寸。** 在实际拨弦点量一二弦中心距、面板到弦中心高度，以及支架重装后的偏差。先在两条仿弦上排除误拨。机械防坠不能依赖程序或舵机力矩。
4. **重复八音。** 一弦空弦，60 BPM，四分音符为一拍，每拍两个音，i-m 交替。将重音从 i 移到 m，检查强弱是否跟随乐句。固定同一麦克风位置和增益，关闭自动增益。建议连续三轮每轮恰有八次起音，无额外碰弦，重音相对轻音的同指中位电平差达到 3 dB。该阈值是首轮建议值。录音过载或噪声大时不评价。
5. **再扩展音域。** 加入拇指低音弦，尝试 p-i-m 空弦分解和弦。左手换把、多乐器和形状记忆合金留到基本节奏可重复以后。[吉他动作研究](https://github.com/xupei0610/guitar) 提供动作和仿真参考，不能直接当作 ORCA 实机指令。

## 对弦几何检查

![食指和中指错开接近同一根高音弦](macro-view.png)

琴弦近似成直圆柱，一二弦中心距假设 10.4 mm，中心高度沿参考线从 10.1 到 11.0 mm。食指和中指指腹网格最低点沿弦方向错开约 20.5 mm。准备姿态下，皮肤至一弦表面的最小间隙分别约 1.44、1.88 mm。

对每个手指单独采样 90 个姿态，固定其余轴。以一弦与末节皮肤参考网格重叠 0 至 0.35 mm 为初触候选区。食指找到 3 个，中指找到 6 个。候选中该指末节皮肤与其他五根静态弦表面的最小间隙分别约 2.98、3.57 mm。结果包含模型离散误差，网格重叠不代表实际入弦深度或张力。仅说明静态接近值得试验，未检查全手自碰撞、连续出弦轨迹、线束摩擦、支架挠度、弦振与软指腹变形。不要将图中姿态下发给电机。

## 复现本页

在本目录运行，Python 3.12、NumPy、SciPy、trimesh、Blender 4.3。渲染输出为 whole.png 和 macro.png。可选的去噪脚本使用 ImageMagick 7 和 Intel Open Image Denoise 2.3.3。读取打印包仅需 Python 标准库，脚本核对原文件散列。

```sh
git clone --filter=blob:none --sparse https://github.com/orcahand/orcahand_description.git desc
git -C desc sparse-checkout set v2
git -C desc checkout 78580a550c30cf03e3d984380227eeeca4d06b26
python3 -m pip install numpy scipy trimesh
python3 study.py
N=7 W=1440 blender -b -t 4 --python-exit-code 1 -P render.py
sh clean.sh
curl -fL https://raw.githubusercontent.com/orcahand/orcahand_hardware/0ce26465a4f67c8ab3391cf157853ac24b1fb9c1/orca_v2/base/Prints-1100.3mf -o Prints-1100.3mf
python3 plates.py
```

**署名**　[ORCA 描述模型](https://github.com/orcahand/orcahand_description/tree/78580a550c30cf03e3d984380227eeeca4d06b26) © 2025 ORCA，[MIT 许可](ORCA-MIT.txt)。[ORCA Hand 硬件](https://github.com/orcahand/orcahand_hardware/tree/0ce26465a4f67c8ab3391cf157853ac24b1fb9c1) by ORCA Dexterity, Inc. — [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，[原始声明](../ORCA_PIP/upstream/LICENSE)。Joy Hand 另行设置右手姿态、配色、支架、琴体和场景，并从硬件文件提取分盘索引。所属上游未对该吉他构想作性能背书。
