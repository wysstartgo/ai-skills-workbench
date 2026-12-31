# 选择模型来源与验收方式

同一场景可混用多种来源。先看游戏机位和动作需求，再选合适的制作方法。

- **程序化建模**适合重复件、风格化角色和有独立转轴的机械结构。直接在项目 src 中实现，保持外部资产列表为空即可。无需 GLB、云账号或任务队列。
- **已有模型和本地建模**可复用授权素材，或用 Blender 等工具制作角色、烘焙贴图与动画并导出 GLB。按下节导入，允许零积分预算。
- **可选外部服务**按用户选择和授权范围使用。其他工具生成的兼容 GLB 同样走本地导入。内置云任务跟踪专用于 Tripo，仅在选用该服务时阅读对应章节。

三种路径使用相同的[品质量表](quality.md)。在实际机位和近景检查轮廓、材质、接地、碰撞、动作与帧耗。合格的程序化模型可以直接作为正式资产。只有临时替代件才需要标注占位。

在项目根目录执行以下命令。S 指向当前加载的 gpt-game-3d-studio 技能。脚本只管理本地排队、占额、依赖和验收。Python 不读取账号凭证，不会自行联网或扣费。

## 直接复用已有模型

先核对素材来源与可用范围。在 brief.json 的 assets 列表写入以下结构，文件相对项目目录。不要在同一角色上同时使用直接条目和队列结果。

```json
[{"role":"fighter","file":"models/fighter.glb","animated":true,"faces":60000}]
```

快艇支持 boat，对战支持 fighter 和 opponent，果园支持 mill。每个插槽只接受一个 GLB。引擎沿最大轴等比缩放、底部对齐，若有动画默认循环第一段。使用自己的项目时需调整尺寸、轴向、动作切换和接触。可带 sha256 固定文件版本。若需记录素材指纹，可改用队列本地导入。只用本地素材时 budget.credits 可为 0。

```sh
asset5() { python3 "$S/scripts/assets5.py" --project . "$@"; }
asset5 declare local-fighter --intent '已授权角色模型 v1' --cost 0 --role fighter --animated --faces 60000
asset5 accept local-fighter models/fighter.glb
asset5 status
```

accept 会调用 inspect_glb.py，检查 GLB 容器、内嵌二进制、网格与实例化前的三角形总数（默认上限 300000），拒绝外链资源。--animated 要求蒙皮和内嵌动画通道。队列每次收集时重新核对文件摘要。检查不能替代引擎解码、运行时动作、足底与轴向复核。若文件使用压缩扩展，按实际加载器配置解码或改为支持的导出格式。

## 可选的 Tripo MCP 交接流程

1. 用宿主查询当前 tripo_ai 工具定义。按[参考图流程](story-art.md)准备合法单体图。已连接就沿用现有连接。若用户指定了 Tripo 且缺少连接，再通过插件管理查找服务并处理必要授权。用 threejs-3d-generator 的导入规范衔接 Three.js。若用户另选 Tripo CLI，请读 tripo-3d、tripo-game-asset，避免同一任务同时发给两个接口。
2. 核对上传授权、生成操作和费用。brief.json 的 budget.credits 是项目累计本地预算上限，默认 0。budget.assetConcurrency 默认 1，实际并发还受服务限制。每一步用 --cost 声明已知的保守整数额度。成本不明不能按零处理。预算字段不等于付费授权或服务端限额。下面示例变量由宿主按实际情况提供，只有最终交付 GLB 的操作填 --role。

```sh
asset5 declare make-1 --tool tripo_image_to_model --intent '已确认的角色输入图版本 1' --cost "$MAKE_COST"
asset5 declare export-1 --after make-1 --tool tripo_export_model --intent '导出游戏版 v1' --cost "$EXPORT_COST" --role fighter
asset5 reserve make-1 --approved "$APPROVAL_REF"
```

3. 仅首次返回 submit=true 时执行对应动作。用 tripo_create_image_upload_grant 上传指定单体，按当前接口传上传键，调用 tripo_image_to_model 时使用返回的 task.idempotency_key。多视图改用 tripo_multiview_to_model。登记云任务 ID 并用 tripo_get_model_task 查实际状态。只在任务结果与费用明确时完成结算。

```sh
asset5 record make-1 "$TASK_ID"
asset5 finish make-1 --charge "$ACTUAL_COST" --result "$MODEL_ID"
asset5 reserve export-1 --approved "$APPROVAL_REF"
```

4. 如需减面、绑定或重定向，分别声明步骤并用 --after 连接依赖，可重复该参数。导出应依赖最后模型与要求的动作。使用 tripo_export_model 的 source_model_id 和 animations 动作任务 ID。登记导出任务，完成后使用其 export_id 调用 tripo_get_model_export。将导出的 GLB 保存到项目再验收。

```sh
asset5 record export-1 "$EXPORT_TASK_ID"
asset5 finish export-1 --charge "$EXPORT_ACTUAL" --result "$EXPORT_ID"
asset5 accept export-1 models/fighter.glb
```

## Tripo 任务的中断、失败与替换

- 先运行 status 查看任务状态。重复声明同一 ID 和相同参数会复用记录。重复 reserve 返回 submit=false 时禁止再提交。reserved 表示已占额，响应丢失时按 creation_tool 和原键调用 tripo_get_model_task_by_idempotency_key。submitted 用已有任务 ID 继续轮询。不明成本继续占额，避免盲目重复付费。
- 已明确失败时用 `asset5 fail make-1 --charge "$ACTUAL_COST" --result "$FAILURE_REASON"`。未发起任务只能按 0 结算。真实费用超额仍须如实记账。后续按剩余额度判断。新的生成意图需要新 ID。
- 已完成但不合格的最终资产用 `asset5 retire export-1 --reason '骨骼朝向错误'` 留痕，已付费用保留。提交新 ID 替换。默认必选的角色缺失会阻止构建。--optional 可用于明确准许回退的角色。
- assets5.sqlite3 保存任务及预算。与项目一起保留，排除在发布包之外。只记录非敏感引用，不保存密钥、临时下载链接或私有提示词。多项目与多个账号间的额度由宿主另行核对。

## 可选的任务核验

文本建模输入使用 prompt_text、family、model_version、texture 和稳定的 idempotency_key。各项允许值以当前工具定义为准。提交返回 submit 只说明已进入生成阶段。即使进度显示 99%，也要等到 success 并读取 model_ids。若响应丢失，先用原 creation_tool 和原 key 调用 tripo_get_model_task_by_idempotency_key。导出使用 source_model_id 和独立的幂等键。成功后传 export_id 给 tripo_get_model_export。临时链接失效时重新查询原导出。

价格未核实时若用户明确同意按账号规则计费，可按获准的一次生成、一次导出直接由宿主执行。不能将未知价格填零伪装成已结算，也不要声称已核实余额。保留任务关联，待账单可见再做费用记录。已下载的文件可通过 local 模式入库，本地导入费用与云端生成费用分别记录。

核对三个响应时，将以下结构通过标准输入传给脚本。仅保留必要字段，从当前工具结果提取实际值。临时下载地址、令牌、账户材料和任务原始响应不进入仓库。入库时核对文件摘要。交接检查只能核实记录关联和实际文件结构，不能独立证明文件来自服务端。

```json
{
  "generation":{"task":{"status":"success","task_type":"text_to_model","model_ids":["MODEL"]}},
  "conversion":{"task":{"status":"success","task_type":"export_model","task_id":"TASK","export_id":"EXPORT"}},
  "download":{"export":{"source_model_id":"MODEL","task_id":"TASK","export_id":"EXPORT","format":"glb"}}
}
```

```sh
python3 "$S/scripts/tripo_handoff.py" . models/mill.glb --role mill --faces 12000 < "$LOCAL_RECEIPT"
```

查看验收结果再加载进实际机位。沿移动路线看脚底与遮挡，点选模型本身和落点，检查到达后是否仍能分辨角色。不要把私人模型、签名链接或原始任务响应附到公开示例。
