# BoardShell AI

#嘉立创EDA AI生态热身赛

[![板子画好了，外壳的孔怎么办？点击播放 25 秒演示](./cover.jpg)](https://467185039zpp.github.io/BoardShell-AI/)

[▶ 点这里直接播放（25 秒，中文配音）](https://467185039zpp.github.io/BoardShell-AI/) ｜ [视频文件](./demo.mp4)

**一句话：板子改一次，外壳上的孔就白画一次。这个工具让孔自己跟着接口走。**

视频按「问题 → 麻烦 → 现在能做什么」讲五件事：

1. **问题**：板子画好了，外壳上的孔却对不上，孔的位置得跟接口对上。
2. **麻烦**：只差两毫米，插头就插不进去。
3. **麻烦**：板子一改，外壳又得重画一遍，手动画很容易漏。
4. **现在**：把接口尺寸说给 AI（宽 9.2、高 3.5、每边留 0.4 毫米），开孔自动算成 10 × 4.3 毫米，外壳自动生成、能直接打印。
5. **现在**：板子改了，重新跑一次，孔中心从 10.16 跟到 12.70 毫米。

> GitHub 的文件页面不能播放 mp4（实测返回二进制、raw 地址是下载流），所以视频放在本仓库的网页里播，点上面的封面即可，无需下载。

面向需要在 PCB 改版后调整前壁开孔的开发者。横坐标来自嘉立创 EDA 专业版 PCB，安装高度及接口宽高由用户提供。程序离线生成无盖底壳，不上传 PCB。

## 安装与运行

安装 Python 3.11 和 Blender 4.5 LTS，把 blender 加入 PATH，在仓库根目录运行。Python 仅使用标准库；已保存的样例不需要启动 EDA。若要重新设计，请使用嘉立创 EDA 专业版（实测 4.1.140）。

```sh
python -m unittest -v
blender -b --factory-startup -t 2 --python-exit-code 1 -P shell.py -- examples/lamp.epcb2 examples/ports.json out/lamp
blender -b --factory-startup -t 2 --python-exit-code 1 -P shell.py -- examples/BS-USB-Power/pcb/PCB1.epcb2 examples/BS-USB-Power/ports.json out/usb
blender -b --factory-startup -t 2 --python-exit-code 1 -P shell.py -- examples/BS-Switch/pcb/PCB1.epcb2 examples/BS-Switch/ports.json out/switch
python fit.py out/lamp/dual.json
python fit.py out/usb/typec.json
python fit.py out/switch/switches.json
```

每个结果含同名 blend、STL（毫米）、JSON。使用新输出目录。供机械验证的两块独立测试板未设计电路，不用于投产。

|案例|预期结果|本地验收|
|---|---|---|
|555 呼吸灯|dual：J1、SW1 双孔；另输出 usb 和 loose|网格闭合，dual 净空通过|
|单 Type-C 机械板|typec：J1 孔 10 × 4.3 mm|网格闭合，净空通过|
|双开关机械板|switches：两个 8 × 4 mm 开孔|网格闭合，净空通过|

## 目标验收表

|目标|结果与复现依据|
|---|---|
|位置联动|修改 PCB 后重新运行，不是实时监听。test_board 将 J1 平移 100 mil，孔中心从 10.16 变为 12.70 mm。|
|异常处理|test_fit 检查偏移、孔过小、缺值和无效数据。fit 返回非零时检查 issues，不得作为已通过。|
|生成底壳|上述三个案例检查网格闭合和切除体积。仅支持单矩形板框、顶层零度、距最小 Y 边 200 mil 内的器件。底厚和壁厚 2 mm，总高 14 mm，板边单侧余量 0.5 mm。|
|AI 辅助|MiniMax-M4 在线实测下方示例，返回 J1=[6,9.2,3.5]、余量 0.4。Blender 4.5.9 生成一个 10 × 4.3 mm 通孔，网格闭合，fit 检查 1 项、问题 0 项。Agent 指引见 skills/boardshell/SKILL.md。|
|实物装配|未验证。样例值非实测，不含安装柱、行程和插头包络；呼吸灯原理图仍有 ATTRMATCHCODE 告警。|

## 在线模型参数提取

默认使用 MiniMax-M4（中国区），在环境中设置 MINIMAX_API_KEY，不要提交密钥。可选 `--provider qwen` 使用阿里云百炼北京地域 DASHSCOPE_API_KEY（千问尚未在线验证）。只发送参数描述，可能计费。核对输出后用生成的配置替换上面的第二个输入文件。faces 按位号映射到 [中心距壳底高度,宽,高]，margin_mm 为单边余量，均为毫米。

```sh
python qwen.py "J1 中心距壳底6毫米，宽9.2毫米，高3.5毫米，单边余量0.4毫米" proposed.json
blender -b --factory-startup -t 2 --python-exit-code 1 -P shell.py -- examples/lamp.epcb2 proposed.json out/ai
python fit.py out/ai/minimax.json
```
