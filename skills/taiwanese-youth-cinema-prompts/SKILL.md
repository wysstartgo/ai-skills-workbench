---
name: taiwanese-youth-cinema-prompts
description: 20 套 1990 年代台式青春文艺电影风人像 AI 绘画提示词库与定制生成器（提炼自 @Alexvhyn《Selin 的魔法时刻 4.0》）。收录清晨豆浆店、铁皮天台、机车头盔、漫画租书店、平交道栅栏、淡水河堤、老戏院、夜市捞金鱼、夜间公交与机车后座等全部 20 组中英双语提示词及 21 张 3:4 高清视觉样本；含参考图换脸锁五官前缀、35mm/50mm/65mm/85mm 胶片（Kodak 5247 / Vision3 500T / Fuji 500T）冷暖混光配方、以及交互式 Prompt 定制 CLI。当用户想生成 90 年代台湾文艺片/杨德昌侯孝贤岩井俊二质感人像、给参考照换装换场景保持人脸一致、或快速按时段/镜头选提示词时触发。
---

# 台式青春文艺电影 20 套提示词库（Selin 的魔法时刻 4.0）

> **核心美学基因**：以 1990 年代台北街头与校园为舞台，用 **`35mm–85mm` 电影定焦镜头 + 真实胶片底片感（`Kodak 5247` / `Vision3 500T` / `Fuji 500T` / `1990s 35mm`）+ 湿润冷青绿对比暖白炽灯/钨丝灯**，捕捉不看镜头的松弛微动作（吹热气、扣帽带、转狗尾草、掰开热红豆饼），自带胶片呼吸感与叙事张力。

![台式青春文艺电影 20 套提示词封面](assets/images/00-cover.jpg)

---

## 一、快速上手：参考照锁脸配方 & 自定义原则

想要把**你自己的脸 / 特定模特脸**套进任意一套场景，只需传一张正面参考照，并在任意一条英文提示词最前面加上以下锁脸前缀（补充具体特征如短发、眼镜、泪痣更稳）：

```text
Keep the same young East Asian woman's face and natural features from the reference photo.
```

> 若想替换穿搭或性别，可直接替换核心角色描述 `a young East Asian woman` 及对应服装句，但**保留镜头焦段（如 `50mm` / `85mm`）、胶片型号（如 `Kodak Vision3 500T`）与冷暖混光句**，电影感即刻锁定。

---

## 二、20 组场景分类速查目录（按光线时段与情绪划分）

| 时段/氛围 | 编号与场景名 | 核心视觉元素与胶片配方 | 详参章节 |
| :--- | :--- | :--- | :--- |
| **清晨与阴天日光** | `01` 豆浆店热气晨光 · `02` 天台晾衣 · `05` 窗台拨弄爬藤 · `14` 巷口榕树猫 | `35mm` 蒸汽漫射 / 铁皮天台青灰阴云 / `Kodak 5247 65mm` 90° 纯侧脸 / `50mm` 低机位红砖巷湿润柔光 | [场景 01–10 详集](references/01-scenes-01-to-10-daytime.md) |
| **冷绿室内日光灯** | `04` 漫画租书店 · `06` 柑仔店冰柜 · `07` 午后教室 · `08` 冰果室红豆冰 · `09` 泡沫红茶店 · `10` 唱片行 · `15` 录像带店 | 闪烁青绿荧光灯管 × 冰柜冷白光 / 教室吊扇 `50mm` / `Fuji 500T` 45° 低头红豆刨冰 / `85mm` 木格卡座 / 西门町 Walkman 海绵耳罩 | [场景 01–10 详集](references/01-scenes-01-to-10-daytime.md) / [11–20](references/02-scenes-11-to-20-dusk-night.md) |
| **蓝调暮色与交通** | `03` 机车扣安全帽 · `11` 平交道栅栏 · `12` 淡水河堤 · `13` 老戏院售票口 · `20` 机车后座 | `85mm` 骑楼暖钨丝碰撞青绿暮色 / 铁道红灯配黄黑栅栏 / 台风前河堤狗尾草 / `50mm` 摇拍林荫大道蓝调追风 | [场景 11–20 详集](references/02-scenes-11-to-20-dusk-night.md) |
| **夜市与深夜微光** | `16` 夜市捞金鱼 · `17` 夜市红豆饼 · `18` 夜天桥 · `19` 夜间公交 | 高感颗粒 `35mm` 清绿鱼池 / `Vision3 500T 85mm` 暖橙灯泡穿破夜雾 / 天桥车流虚化光海 / 公车水汽车窗冷绿映橙黄 | [场景 11–20 详集](references/02-scenes-11-to-20-dusk-night.md) |

---

## 三、完整图文参考与 Prompt 定制 CLI

1. **场景 01–10 完整双语提示词与实拍效果预览**：[references/01-scenes-01-to-10-daytime.md](references/01-scenes-01-to-10-daytime.md)
2. **场景 11–20 完整双语提示词、实拍效果预览 & Selin 系列美学库（`@Alexvhyn` / `alexselin.com`）**：[references/02-scenes-11-to-20-dusk-night.md](references/02-scenes-11-to-20-dusk-night.md)
3. **21 张资产溯源索引**：[assets/MEDIA_NOTICE.md](assets/MEDIA_NOTICE.md)
4. **Prompt 快速筛选、锁脸拼接与导出 CLI (`scripts/prompt_builder.py`)**：

```bash
# 1. 按时段筛选场景清单（dawn / indoor / dusk / night / all）
python3 scripts/prompt_builder.py list --period dusk

# 2. 为指定场景自动拼接参考照锁脸前缀，并可定制画幅与补充细节
python3 scripts/prompt_builder.py build --scene 11 --face-lock --extra "she wears black-rimmed round glasses"

# 3. 随机抽取 1 套台式胶片提示词作为灵感
python3 scripts/prompt_builder.py random --face-lock
```
