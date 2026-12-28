# 试验记录与复现

## 如何判断这根手指有没有变硬

同一个角度，先用相同侧向力推动两次，比较偏转角。再检验共同预紧变化时空载角是否也跟着改变。两根线的平均张力读数本身不能回答这个问题。

1. 按[接线与标定](CONTROL.md)先完成无载低预紧试验。每次只保留一轮试验的串口原文，无时间前缀，放到本地 `local/trial.log`。运行 `python3 firmware/report.py local/trial.log`，汇总 4.5–11 s 区间的角度、张力中位数和极差，全程峰值及回零偏差。仅分析完整、正常结束的日志。中止记录另存用于排障。
2. 比较 `LOCK 0 0` 和逐步确认过的高预紧点。共模增量 0 和 4 mm 的理想伸长分别为 2 和 6 mm，对应单侧约 0.70 和 3.50 N。副簧实际起效点可能不同。实测高点不必达到 4 mm，确保伸长在转折两侧，各有足够偏转余量。先测无副簧对照，再装回副簧。锁定实验仅关闭上位角度与张力纠偏。舵机内部位置环、摩擦、线与支架都会参与测出的刚度。
3. 在加载销上对称引出双线，合力与腱线同高，力臂 30 mm。固定水平导向，从 0.05 N 开始，逐步到 0.15–0.25 N 或更低的安全值。只在平台期从护罩外缓慢加力。建议一轮一个方向，3.5–4.5 s 记录空载角，5–6 s 平稳加载，7–9 s 记录稳定角，10 s 前卸载，返回斜坡前核实回零。正负两轮空载角一致后配成一对，轮换顺序，每组至少五对。中途出现滑移、脱座、异常温升或趋近限位立即停机。
4. 将[原记录表](../../ORCA_PIP/experiments/trials.csv)复制到 `local/trials.csv`，填 single/staged 及 low/high，T 填测得的张力。配对时角度按同一零点记录，正负两次空载漂移超过 0.3° 先排查。运行 `python3 ../ORCA_PIP/experiments/stiffness.py local/trials.csv`。分析方法见[0.1 试验](../../ORCA_PIP/experiments/README.md)，本机必须使用更严格的 ±3° 停机边界。
5. 理想局部刚度 K≈2r²k，r=18 mm。仅主簧时约 0.227 N·m/rad，副簧加入后约 0.680 N·m/rad。实际数据应报告成组散布、角度噪声和回零误差。初筛可采用空载漂移 ≤0.3°，角跨度 ≥静止噪声的 5 倍，线性对照高低比约 0.8–1.2，分段组重复超过 1.5。先看数据再判断，设计比值 3 不能当作测得结果。

## 复现 CAD 和检查结果

均在 ORCA_Dual 目录执行，需要同级完整 ORCA_PIP。更改参数前保留原始文件，重建会覆盖同名输出。

```sh
# Python 3.12，建议隔离环境
python3 -m pip install -r ../ORCA_PIP/requirements.txt
sh tests/build.sh
# 可选，重绘三维示意使用 Blender 4.3
python3 CAD/export_view.py
blender -b -P CAD/render.py
# C11 编译器、Python 3，无需连接硬件
sh tests/check.sh
```

[几何报告](../tests/geometry.json)重读 STEP 的 55 个实体，确认新增 12 个打印网格闭合、体积方向正确且单体，检查中位 1485 对、9 个关节角及 7 个卷轮角。实体相交阈值 0.0001 mm³。限位接触区间按 02 与 20 约 0.000001 mm³ 的相交阈值二分得到。仅覆盖取样和参考包络。紧固件、传感器焊点、绳结、线缆、弹簧运动、装入路径、实际偏心、热、疲劳和材料变形没有建模。

[控制计算测试](../tests/test_control.c)在理想角度和张力下扫描 13,122 组输入，检查共模与差动量化、过零、范围和帧校验。[模拟台架](../tests/test_bench.c)用可控时钟与模拟外设执行固件中的试验函数，覆盖 RUN、LOCK、无效参数、按键重置及磁铁丢失、ADC 停更、松键、USB 断开、力越界、坏校验和和舵机卡滞。它没有实现运动动力学或真实总线延迟，不能据此推断硬件稳定性。软件未在 Pico 上实刷，亦未验证实际 SC09 的开机行为、串口时序或急停响应。

## 从源码编译

Linux，CMake、Ninja、Arm GNU 工具链、Newlib 与 [Pico SDK 2.2.0](https://github.com/raspberrypi/pico-sdk/tree/2.2.0) 含 TinyUSB 子模块。预编译版本使用 arm-none-eabi-gcc 14.2.1。先将环境变量 PICO_SDK_PATH 设到 SDK 根目录。

```sh
cmake -S firmware -B firmware/build -G Ninja -DPICO_BOARD=pico -DPICO_NO_PICOTOOL=1
cmake --build firmware/build
python3 firmware/make_uf2.py firmware/build/joy_dual.bin
sha256sum firmware/build/joy_dual.uf2
```

使用新构建时刷写 build 内的 UF2。仓库内[预编译文件](../firmware/joy_dual.uf2)为 Pico RP2040、185 个 UF2 块。已检查封装数据与 BIN 一致、块地址、家族标记和初始向量。其 SHA256 为 `9acf0593e045f8856157e59e85b39e973f9a06fd6db0bb08152201808abae8e7`。版本与编译选项会影响哈希。随固件保留 [Pico SDK](../firmware/licenses/Pico-SDK.txt)、[TinyUSB](../firmware/licenses/TinyUSB.txt)、[Newlib](../firmware/licenses/Newlib.txt) 的上游声明。
