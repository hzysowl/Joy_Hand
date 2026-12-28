# Joy Hand 0.2 · 双电机拮抗食指

[40 秒三维演示](demo/Joy-Hand.mp4) · [交互版下载](demo/Joy-Hand.html) · [演示章节与计算假设](demo/README.md)

**一个 PIP 关节，两只独立收放的舵机。** A 收 B 放，改变指尖角度。A、B 一起收紧，副簧逐步参与承力，改变对外力的抵抗。第一轮目标是在指尖空载角接近不变的情况下，量出两档可重复的刚度。这是固定台架试制设计，尚未打印、通电或在琴上验证。独立抬离和回程还需另一条运动轴。

[总装 STEP](CAD/dual.step) · [新打印件](STL) · [材料与采购](BOM.csv) · [机械装配](docs/ASSEMBLY.md) · [接线与操作](docs/CONTROL.md) · [实验和测试](docs/VERIFY.md) · [Pico 固件](firmware/joy_dual.uf2)

![右食指试验台，红蓝双卷轮、三轮测力装置、双簧及转轴正上方的角度计](docs/assembly.png)

左端两个卷轮各对应一条腱线。银色横梁是独立称重梁，黄色叉承接中间导轮。右端蓝色小板固定在转轴上方。图中省去螺钉、线束、护罩、控制板及部分挂钩。线径和弹簧为示意。STEP 中以 REF 开头的是接口包络或外购件，无需打印。

## 第一次动手

1. 看[采购表](BOM.csv)。全套 24 项粗估 **381–991 元**，其中两台舵机按合计 100–180 元预留。按小批量试制估算，无实时报价与库存确认。不含运费、工具和测量仪器，旧件可扣除。
2. 先买一只 [微雪 Waveshare SC09，SKU 24440](https://www.waveshare.net/shop/SC09-Servo.htm)，确认附原装 Ø18 圆盘。打印 [09 试片](STL/09_coupon.stl) 和一只 [14 卷轮](STL/14_spool.stl)，检查安装耳、盘孔和高度。再买第二只。优先利用原装花键，避免小尺寸打印花键传扭打滑。
3. 沿用 [0.1](../ORCA_PIP) 的 [01](../ORCA_PIP/STL/01_PP_fixed.stl)、[02](../ORCA_PIP/STL/02_IP_lever.stl)、轴承和弹簧。用[打印清单](CAD/print.csv)、[1:1 孔位与绕线图](docs/layout.svg)和[坐标表](CAD/drill.csv)在 340 × 160 mm 新板上安装。购买前核对导轮槽径、TAL221 孔型和模块封装。
4. 照[接线图](docs/wiring.svg)做带独立硬件急停的 5 V 供电和 3.3 V 逻辑。**无绳改号和点动 → 断电标定 → 接绳预紧 → LOCK 小步 → RUN 纠偏**。完整顺序、条件和命令见[电控手册](docs/CONTROL.md)。同一台架保留主动纠偏和固定卷线目标两组数据。

## 为什么选这套硬件

| 子系统 | 选择及依据 | 实测前的限制 |
|---|---|---|
| 执行器 | 两只 SC09，TTL 串行总线可同步写目标、逐台读位置和电压。国内有厂商中文商城和图纸，安装座按其轮廓设计 | 4–6 V。厂商 6 V 堵转 2.3 kgf·cm，约 0.226 N·m。5 V 连续力矩、死区、回差、温升和小步响应均需实测 |
| 传动 | Ø0.40 mm 线，8 mm 有效半径。3.5 N 时每轴理想需求 0.028 N·m，4.3 N 时约 0.0344 N·m，未计摩擦和加速 | 300°/1024 对应约 0.041 mm/码，差动单侧一格约对应关节 0.13° 的对称步幅。实际定位精度可能更低 |
| 角度 | 02 上的 18 磁钢托与 19 固定桥上的 AS5600 同轴，直接读关节 | 12 位分辨率。检查偏心与磁干扰，用光学基准复核 |
| 张力 | 每侧一个 1 kg TAL221、一个三轮测力座和一块 80 SPS HX711 | 先标定整条线。导轮摩擦、叉架变形和 ADC 延迟限制动态表现 |
| 控制 | RP2040 Pico，外层 40 Hz。标定脚本、C 源码、预编译固件和日志汇总均在 [firmware](firmware) | 目标 ±2°，角度保护 ±3°，机械限位模型约 ±4.05°。仅做低速准静态对照，禁止直接上琴 |

**已完成的检查**　[几何结果](tests/geometry.json)包含 55 个 STEP 实体、12 个新增 STL、9 个关节姿态和 7 个卷轮姿态。控制数学、串口指令处理、模拟外设故障、UF2 格式和钻孔坐标均有[复现方法](docs/VERIFY.md)。计算和仿真不能替代试装。

## 来源与使用范围

**ORCA Hand by ORCA Dexterity, Inc. — CC BY 4.0**。[原版和 0.1 的改动、版权与来源](../ORCA_PIP/NOTICE.md) · [保留上游许可](../ORCA_PIP/upstream/LICENSE) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。0.2 继续使用 0.1 修改后的近节、末节与外置拉臂，新增底板、垫高、卷轮、称重叉、角度桥和限位。含 ORCA 改件的总装、示意和衍生几何沿用 CC BY 4.0。DLR David-Hand 提供拮抗和非线性弹性的原理参考，未使用其工程图。项目独立于原厂，外购件按接口自建简化包络。

装配设计参考 [SC09 规格](https://www.waveshare.net/wiki/SC09_Servo)、[尺寸图](https://www.waveshare.net/photo/accessories/SC09-Servo/SC09-Servo-details-size.jpg)、[原厂 STEP](https://www.waveshare.net/w/upload/9/9f/SC09.zip)、[TAL221 数据表](https://cdn.sparkfun.com/assets/9/9/a/f/3/TAL221.pdf)、[HX711 数据表](https://cdn.sparkfun.com/datasheets/Sensors/ForceFlex/hx711_english.pdf)及 [AS5600](https://ams-osram.com/products/sensors/position-sensors/ams-as5600-position-sensor)。厂商 STEP 按安装面核对，未打包进仓库。非标模块必须核对实际接口。
