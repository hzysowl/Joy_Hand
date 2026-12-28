# Joy Hand 0.2 · 从拮抗肌腱到吉他拨弦

[40 秒视频](Joy-Hand.mp4)　·　[独立交互版](Joy-Hand.html)　·　[机械装配](../docs/ASSEMBLY.md)　·　[台架试验](../docs/VERIFY.md)

![总装、两种预紧和拨弦目标的节选](teaser.gif)

视频为 1280 × 720，24 fps，H.264 + AAC，可直接播放。交互版请下载原始 HTML 文件，在支持 WebGL 2 的浏览器打开。模型和声音均已包含，无需联网。点击章节可跳转，空格暂停，打开声音可听到合成音频。第 2 至第 5 节可拖动下方滑块，手动改变输入并暂停在对应画面。移动端建议横屏。演示不会连接或控制硬件。

## 六个镜头

| 时间 | 观察内容 | 模型边界 |
|---|---|---|
| 0–5 s | 双电机、测力梁、双簧、关节角度计 | 55 个 CAD 实体经简化，补画紧固件和动态腱线，运动为多种输入组合 |
| 5–11 s | 单侧收放约 0.63 mm，关节转动约 ±2° | 18 mm 名义力臂，假设无摩擦。为看清转轴隐去桥板及磁钢托 |
| 11–18 s | 两档预紧下施加同一侧力 | 锁住卷轮，在 30 mm 处施力。角度按 q=asin(0.030 F/K) 算，K 为 0.2268 和 0.6804 N·m/rad。0.25 N 对应约 1.90° 与 0.63° |
| 18–23 s | 一侧腱绳额外伸长，指尖偏离零位 | 低预紧、两侧等线性刚度、共同中位固定，A 侧增加 δ mm 时 q=−asin(δ/36)。δ=0.20 mm 仅为假设 |
| 23–29 s | 镍钛调节副簧空程的设想 | 主簧伸长固定 3 mm，副簧介入点 g 从 4 到 2 mm，单侧张力 1.05+0.70 max(0,3−g) N。橙色部分代表等效调节机构，未设计实际丝长、温控、散热和回位 |
| 29–40 s | 轻拨、重拨及三次连续拨弦 | 假设独立抬离轴、更大扫弦角和额外指甲形接触面。沿用 02 外形，简化近节和驱动。0.2 现有机械止挡无法完成该动作 |

本片为三维工程演示，未使用实测数据。中间四个镜头的刻度为理想准静态计算。时间经过压缩，不能据此推断舵机速度、材料寿命或控制精度。腱线、卷绕、弹簧、钢丝位置与接触按画面可读性近似，未做接触动力学求解。最后一弦以有限个模态示意慢放，琴声按 E4 约 329.63 Hz 单独合成，力度控制相对音量与谐波，开头的电子配乐也由程序生成。

## 重建

建议在副本中执行，命令会覆盖演示文件。直接播放无需安装以下依赖。三维网格来自上一层 CAD/export_view.py，需保留同级 ORCA_PIP 及其上游模型。参考环境为 Python 3.12、Linux、Noto Sans CJK SC、Chromium、Node.js、FFmpeg。打包时从 jsDelivr 获取 Three.js r160 并校验 SHA256，后续可复用本地缓存。

```sh
# 从 ORCA_Dual/demo 运行
python3 -m pip install -r ../../ORCA_PIP/requirements.txt
python3 -m pip install pillow embreex fast-simplification playwright
python3 ../CAD/export_view.py
python3 pack.py
python3 build.py
# 可选，按 24 帧每秒导出全部 960 帧并合成视频
python3 capture.py ../local/frames
sh encode.sh ../local/frames
```

- [pack.py](pack.py) 简化 CAD 并为表面计算环境遮蔽。[model.js](model.js) 生成动态腱线、指骨运动及吉他模型。
- [film.js](film.js) 驱动镜头、算式和滑块。[score.js](score.js) 生成音乐与尼龙弦模拟声。[chapters.txt](chapters.txt) 标记视频时间段。
- 需要分段渲染时可给 capture.py 追加起止秒数，如 29 40。输出帧序号沿用全片时间。各平台字体与 GPU 差异可能影响画面。

**ORCA Hand by ORCA Dexterity, Inc. — CC BY 4.0**。[上游署名及改动记录](../../ORCA_PIP/NOTICE.md) · [原许可](../../ORCA_PIP/upstream/LICENSE) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。本目录基于 Joy Hand 改制手指和双电机台架制作轻量化场景、动画和假设拨弦末端，含上游几何的演示沿用 CC BY 4.0。HTML 内含 [Three.js MIT 许可](THREE-LICENSE.txt)。
