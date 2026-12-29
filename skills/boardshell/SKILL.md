---
name: boardshell
description: 从嘉立创 EDA 专业版 PCB1.epcb2 读取矩形板框和前沿接口位置，在 Blender 批量生成带开孔的底壳、STL 及净空报告。适用于开孔、变更联动和余量复核。
---

在仓库根目录运行。仅使用已保存的 PCB 文件，禁止改写 PCB。需要 Blender 4.5，先确认可执行路径。

1. 确认位号、前壁朝向、接口中心距壳底高度、宽、高和单边余量（毫米）。没有实测值时必须标为样例，不要推断尺寸。仅支持矩形板框、顶层零度、距前沿不超过 200 mil 的接口。前壁为最小 Y 边。
2. 按 examples/ports.json 组织参数。faces 中每个位号对应 [中心高度,宽,高]，横向位置从 PCB 同名位号读取。板边单边预留 0.5 mm，壁厚和底厚 2 mm，总高 14 mm。选择新的输出目录。
3. 运行 `blender -b --factory-startup -t 2 --python-exit-code 1 -P shell.py -- examples/lamp.epcb2 examples/ports.json out`，实际任务替换三个路径。任意失败都要停止，不可用旧文件冒充结果。
4. 针对每个案例运行 `python fit.py out/dual.json`，按案例名替换 dual。核对网格闭合、切除体积和净空，列出文件。PCB 变更后在新目录重跑并比较开孔中心。报告不覆盖插拔空间、安装支柱、开关行程或实物装配。
