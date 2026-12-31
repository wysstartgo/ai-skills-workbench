# 通用工具手册

S 取实际 Skill 目录，工作目录取游戏工程。使用 Python 3.9+、Pillow 10+ 和 NumPy。浏览器回放另需 Node 18+、Playwright 和匹配的 Chromium。剪辑需带 H.264/AAC 的 FFmpeg，支持 STUDIO_FFMPEG 或 imageio-ffmpeg。只用文本规划时无需这些依赖。

## 发现与续做

```sh
python3 "$S/scripts/studio.py" doctor
python3 "$S/scripts/studio.py" log --scene bell --phase story --build v2 --status decision --note '第二次敲钟由玩家主动回应' --next '试静音状态'
python3 "$S/scripts/studio.py" log --scene bell --phase qa --build v2 --status tested --note '回头和暂停已复查' --file artifacts/bell-v2/run.json --file artifacts/bell-v2/pause.png
python3 "$S/scripts/studio.py" resume --scene bell --build v2
```

日志只追加，状态有 plan、decision、pending、built、tested、blocked。每个场景每个阶段显示最后一条及最近实测，多个独立资产使用不同阶段名如 asset-wing。记录未完成的任务键和下一步。使用 --file 多次附本地文件，tested 至少一项。恢复会比对文件摘要，变更、丢失或实测版本与 --build 不符时返回非零，重测后再追加。它不能判断证据内容真伪。未指定 --build 时和同阶段最新版本比对。没有 tested 的阶段只能看进度，退出码 0 不表示项目通过。关键决定也同步到现有进度摘要。不要存凭证。

## 资产与实机路线

```sh
python3 "$S/scripts/inspect_glb.py" assets/hero.glb assets/vehicle.glb
node "$S/scripts/replay.mjs" --probe
node "$S/scripts/replay.mjs" dist/index.html route.json artifacts/bell-v2
```

route.json 示例，按游戏真实按键和可见选择器改写。没有加载层时删掉对应等待。命令接收本地文件或本地 HTTP 地址。输出目录上级需存在，末级使用新名字。回放使用临时浏览器上下文。不要把线上账号、密钥或隐私数据放入回放。

```json
{"mode":"bell","release":"v2","quality":"high","width":960,"height":540,"steps":[
 ["hidden","#loading"],["visible","canvas"],["shot","before"],
 ["measure"],["down","w"],["wait",2400],["up","w"],["stop"],
 ["shot","after"],["press","Escape"],["wait",350],["shot","pause"]]}
```

也支持 ["click","#play"]、["text","#status","通过"]、["drag",460,230,100,230]、["reload"]。wait 单位为毫秒。用真实 UI 文本或角色状态验证结果，纯 Canvas 需逐张查看，replayed 只表明输入序列运行完。quality 和 mode 仅标记，实际画质、路线由入口与操作决定。video 为 true 时另存无声浏览器录像，性能另跑。timeout 是单次等待毫秒数。可指定 STUDIO_PLAYWRIGHT 为模块入口、STUDIO_CHROME 为浏览器执行文件。macOS 上已验证可用的 Metal 环境可用 STUDIO_METAL=1。--probe 只检查文件。

## 旧版研究评分和性能

以下 score 命令仅用于旧版 0–3 对照。最终交付使用 [7.0 双评审](gate5.md)。

```sh
python3 "$S/scripts/studio.py" score > review-new.json
python3 "$S/scripts/studio.py" score review-new.json
python3 "$S/scripts/studio.py" compare artifacts/bell-v1/run.json artifacts/bell-v2/run.json
```

卡片按[评审表](quality.md)填写，evidence 是相对工程根目录的文件列表。compare 可接单个运行报告或报告数组。匹配场景、画质、视口、录像标记、浏览器、后端和路线摘要。检查输入脚本相同后再看新减旧。历史报告缺少摘要显示 routeVerified=false，人工核对入口和条件。first 指从导航到首个等待断言满足，第一条应选择有意义的就绪条件。ms95、ms99、max 是帧回调间隔毫秒，over50 是超过 50 ms 的次数。短测试只定位问题，长度不同不能直接比较次数。

## 实机片段粗剪与成片检查

按[拍摄流程](playtest-film.md)取景。剪辑清单为连续的输出帧区间，包含 first，不含 end。clip 相对清单，in_seconds 是源片入点。示例为 30 fps 下的两秒。录屏和表演素材须已经获准使用。

```json
[{"first":0,"end":30,"clip":"a.mp4","in_seconds":0.5},
 {"first":30,"end":60,"clip":"b.webm","in_seconds":0}]
```

```sh
python3 "$S/scripts/film.py" cut rough.mp4 --fps 30 --size 1920:1080 --plan edit.json --mix final-mix.wav
python3 "$S/scripts/film.py" audit rough.mp4 --fps 30 --plan edit.json --audio
```

cut 是等速硬切，自动等比留边、统一帧率，去掉源声音。没有 --mix 则静音，有混音则补静音或截到目标长度。对白、音效和音乐须先完成混音。输出文件须不存在。audit 支持仅有 first、end 和可选 n 的镜头表，核对连续性、解码、总帧数和恒定帧率时间戳。--audio 检查音轨存在。仍要人工核对声画同步、响度、镜头内容、黑帧和最终播放器。
