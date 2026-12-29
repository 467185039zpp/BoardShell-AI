# BoardShell AI

#嘉立创EDA AI生态热身赛

[![板子画好了，外壳的孔怎么办？点击播放讲解与操作实录](./cover.jpg)](https://467185039zpp.github.io/BoardShell-AI/)

[▶ 点这里直接播放（中文配音，含 Blender 与终端实录）](https://467185039zpp.github.io/BoardShell-AI/) ｜ [视频文件](./demo.mp4)

**一句话：板子改一次，外壳上的孔就白画一次。这个工具让孔自己跟着接口走。**

**视频简介｜#嘉立创EDA AI生态热身赛**

充电口挪了，旧壳可能挡住插头。BoardShell 从 PCB 读位置，你提供接口高度、宽高和余量。比如接口宽 9.2、高 3.5，每边留 0.4 毫米，开孔就是 10 × 4.3 毫米。改板后重新运行即可更新底壳。

前半段是对位示意，后半段实录 Blender 打开呼吸灯双孔底壳，以及检查文件故意偏移 2 毫米后报错、修正、复查的过程。复现请看下方「安装与运行」和「复现开孔错位与修正」。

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

### 三例预期结果与实测对照

单位 mm。孔中心 X 从 PCB 左边算起，三例孔中心距壳底均为 6。按上面的顺序运行，三个主输出均应显示闭合网格；净空检查应返回 `issues: []`、退出码 0。下表为 Blender 4.5.9 本机复跑结果，STL 大小及三角面数用于对照，不是跨版本硬性要求。

|工程 / 输出|孔中心 X；开孔宽 × 高|单边余量|checked / 问题数|STL 字节 / 三角面|
|---|---|---:|---:|---:|
|555 呼吸灯 / dual|J1：10.16；10 × 4.3。SW1：35.56；7.8 × 3.8|0.4|2 / 0|3484 / 68|
|单 Type-C / typec|J1：13.97；10 × 4.3|0.4|1 / 0|2484 / 48|
|双开关 / switches|SW1：8.128、SW2：29.972；均为 8 × 4|0.5|2 / 0|3484 / 68|

呼吸灯还会生成 usb 和 loose 两组对照。用 Blender 打开 `out/lamp/dual.blend`，选中底壳后按小键盘句点聚焦，再按小键盘 1 查看前壁双孔。

### 复现开孔错位与修正

以下命令只修改副本，不改原模型。把 J1 孔向右偏移 2 mm，第一次检查应返回 1，提示 J1 开孔余量不足，建议 `[10.16, 6, 10, 4.3]`。按建议恢复 X，第二次检查应返回 0、`checked: 2`、`issues: []`。修改检查文件不会改动 STL，实际改板后需重新运行建模命令。

```sh
python -c "import json; d=json.load(open('out/lamp/dual.json')); d['ports'][0]['opening'][0]+=2; json.dump(d,open('out/offset.json','w'))"
python fit.py out/offset.json
python -c "import json; d=json.load(open('out/offset.json')); d['ports'][0]['opening'][0]=10.16; json.dump(d,open('out/fixed.json','w'))"
python fit.py out/fixed.json
```

### 开发时间线

2026-12-29，北京时间，按 [Git 提交记录](https://github.com/467185039zpp/BoardShell-AI/commits/main/) 摘录，非上线时间。

|时间|改动|提交|
|---|---|---|
|08:56|净空检查与边界测试|`0b1b6ee`|
|09:01|读取 PCB、建模和开孔体积校验|`f7e6bf6`|
|11:30–11:33|参数提取、三例工程、复现说明和验收表|`1c0157f`、`45b02e6`、`ac95fe0`|
|11:37–11:46|MiniMax 接入和首版演示|`abf61eb`、`b5b5474`|
|12:02–13:38|在线播放、语音与对位演示|`e052608` 至 `535496d`|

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
