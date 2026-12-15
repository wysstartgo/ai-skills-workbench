# Track C、D & E：音视频 AR 叠加、具身与 PCB、科研仿真与破译（#12–21）

## Track C｜原生音视频感知与 AR 空间标注（#12–14） {#track-c}

### #12｜16.4s · 出租车实拍窗外车流实时识别品牌、型号与 KBB 估值
- **作者与原帖**：Gavin Purcell (@gavinpurcell) · [查看原推文](https://x.com/gavinpurcell/status/2132273031494197470)
- **技术栈**：`Video Vision` / `KBB Telemetry`

![#12 Gavin Purcell (@gavinpurcell)](../assets/images/b12_gavinpurcell_v1_thumb.jpg)

```plaintext
got bored in the taxi from the airport so i asked gpt-6.3 astra to give me the make, model and kelly blue book value of the cars i was passing

yep, they cooked on this
```

### #13｜39.5s · 识别板式网球录像并叠绘反事实最佳跑位“影子教练”
- **作者与原帖**：Gabor Herget (@gherget) · [查看原推文](https://x.com/gherget/status/2131806638306734255)
- **技术栈**：`Video Analysis` / `Ghost Overlay`

![#13 Gabor Herget (@gherget)](../assets/images/b13_gherget_v1_thumb.jpg)

```plaintext
GPT-6.3 Astra is my new coach.

"Analyze my Padel game and show me how I should have moved instead as a shadow"
```

### #14｜FretSight：3D 吉他指板音符标定 + Suno 分轨鼓点贝斯伴奏与消音切换
- **作者与原帖**：Bilawal Sidhu (@bilawalsidhu) · [查看原推文](https://x.com/bilawalsidhu/status/2132140356338593848)
- **技术栈**：`3D AR` / `Suno Stem Mix` · [内置样本 MP4](../assets/videos/03_trackC_fretsight_ar_guitar_24s.mp4)

![#14 Bilawal Sidhu (@bilawalsidhu)](../assets/images/b14_bilawalsidhu_v1_thumb.jpg)

```plaintext
Pushed my Astra 6.3 guitar experiment further. Upgraded the 3D augmented reality annotations and plugged in Suno so Astra can now jam with me - generating drums & bass around my riffs, isolating the stems and mixing it all down into my original performance.

Kinda cool having a backing track that plays along with you vs. you playing along with it.

Oh and when the drums kick in, it engages killswitch mode lol

Having way too much fun with it! Calling this FretSight.
```

---

## Track D｜具身智能、无线传感与高密度 PCB 布线（#15–18） {#track-d}

### #15｜Embodied First Exam 攻克 4/7 难题：用工具扫 50 方块、主动护童避烫、USB 步数-32%
- **作者与原帖**：Runtime (@runtimesi) · [查看原推文](https://x.com/runtimesi/status/2131592184004755529)
- **技术栈**：`Embodied AI` / `Robotics`

![#15 Runtime (@runtimesi)](../assets/images/b15_runtimesi_v1_thumb.jpg)

```plaintext
we tested @OpenAI’s GPT-6.3 Astra on 7 of the hardest robotics tasks from Embodied First Exam @ManlingLi_ @RuohanZhang76

4 had never been solved by any agent
the other 3 had pass rates as low as 1/8

GPT-6.3 solved 4 out of 7

here's what changed compared to GPT-6.2:

1. physical intuition
we asked both models to move 50 cubes into a designated area.
6.2 picked them up one by one.
6.3 found a tool in its environment and used it to sweep entire rows.
21 vs. 50 cubes, in almost exactly the same number of steps.

2. safety
we asked both models to deliver a tray of glasses.
a child approached a hot plate.
6.2 continued the delivery.
6.3 put the tray down, stopped the child from getting burned, then finished the delivery.
nobody asked it to protect the child.

11 previous public attempts failed this test. 6.3 passed on its first try.

3. dexterity
plugging in a USB took 32% fewer control steps.
1,071 → 727

4. visual precision
when reproducing a reference painting, 6.3 reduced mean color error by 14.5%.

the most interesting improvement to us is that GPT-6.3 seems to have a better understanding of what matters in a physical environment, even when it isn't explicitly stated in the prompt.

astra 6.3 also made both the video and the music itself!

we're getting closer to general-purpose robot agents.
```

### #16｜仅用多块 ESP32 Wi-Fi 无线电波特征检测人体运动（无摄像头传感器）
- **作者与原帖**：José Carlos (@josegarciaor) · [查看原推文](https://x.com/josegarciaor/status/2132056423597322548)
- **技术栈**：`ESP32` / `Wi-Fi CSI`

![#16 José Carlos (@josegarciaor)](../assets/images/b16_josegarciaor_v1_thumb.jpg)

```plaintext
Tengo varias ESP32 por casa y le he pedido a GPT 6.3 Astra si era capaz de detectar movimiento usando las ondas wifi 

No hay más sensores ni cámara ni nada
```

### #17｜1 天接近完成先前 1 个月工作量：564 封装、9,627 段走线、1,450 过孔
- **作者与原帖**：KellyV (@Kellyv_ai) · [查看原推文](https://x.com/Kellyv_ai/status/2131740127005483303)
- **技术栈**：`High-Density BGA` / `PCB` · [内置样本 MP4](../assets/videos/04_trackD_pcb_9627_traces_10s.mp4)

![#17 KellyV (@Kellyv_ai)](../assets/images/b17_Kellyv_ai_v1_thumb.jpg)

```plaintext
GPT-6.3 的 PCB 设计能力有点恐怖了

之前用 GPT-5.6 搞了整整一个月的复杂 PCB
现在用 GPT-6.3，几乎一天就快做完了

高密度 BGA、多层板、复杂走线
564 个封装、9,627 段走线、1,450 个过孔
```

### #18｜31 min 锁定元件重布：8 层缩至 6 层、挪动 87 器件、线长 -22%、过孔 -33%
- **作者与原帖**：Rusty Meadows (@rameadows) · [查看原推文](https://x.com/rameadows/status/2131852975228473699) · [引用贴](https://x.com/rameadows/status/2127568700853383489) · [外链](https://x.com/rameadows/status/2127568700853383489?a=RDGgJZrcQPvxlnG76kg&s=20)
- **技术栈**：`KiCad` / `tscircuit`

![#18 Rusty Meadows (@rameadows)](../assets/images/b18_rameadows_p1.jpg)
![#18 Rusty Meadows (@rameadows)](../assets/images/b18_rameadows_p2.jpg)
![#18 Rusty Meadows (@rameadows)](../assets/images/b18_rameadows_p3.jpg)
![#18 Rusty Meadows (@rameadows)](../assets/images/b18_rameadows_p4.jpg)

```plaintext
Okay I think 6.3 Astra is much better with hardware PCB work. At the very least, it's much better at handing off info, running checks, and explaining decisions. 

Here's a new rev on my Lab Pocket Computer Astra just finished. I had it start from my locked physical component placements and tasked it with rebuilding the entire schematic and routing the board. 

It took about 31 minutes on 6.3 Astra Ultra using Kicad. 

It was able to drop us from a 8-layer board to a 6-layer which required moving 87 supporting components. It reduced routing length by 22% and eliminated 33% of the vias while dedicating two entire layers to ground. 

Here's a few assets from the handoff. 

Next up is a test to try and push to 4 layer or improve our 6 layer version using @tscircuit.

https://x.com/rameadows/status/2127568700853383489?a=RDGgJZrcQPvxlnG76kg&s=20
```

---

## Track E｜科研级生物仿真、实体档案扫描与外交破译（#19–21） {#track-e}

### #19｜120s 1080p · 高度复杂的研究级免疫细胞信号转导模拟器
- **作者与原帖**：Derya Unutmaz, MD (@DeryaTR_) · [查看原推文](https://x.com/DeryaTR_/status/2131507984966504682)
- **技术栈**：`Bio Simulation` · [内置样本 MP4](../assets/videos/05_trackE_immune_cell_sim_low.mp4)

![#19 Derya Unutmaz, MD (@DeryaTR_)](../assets/images/b19_DeryaTR__v1_thumb.jpg)

```plaintext
GPT-6.3 Astra created what I believe is the most complex immune cell signaling simulator ever built! I feel this is my first truly research-grade simulation & I'm now convinced that I will be able to build an entire virtual immune cell with 6.3! This model is unbelievably good!
```

### #20｜操控 ScanPro 3000 实体缩微胶片机：4s/高清页、总工期缩减 ~2/3、成本极低
- **作者与原帖**：Mark Humphries (@HistoryGPT) · [查看原推文](https://x.com/HistoryGPT/status/2131737866803839245) · [外链](https://generativehistory.substack.com)
- **技术栈**：`USB Servo Control` / `Microfilm`

![#20 Mark Humphries (@HistoryGPT)](../assets/images/b20_HistoryGPT_p1.jpg)

```plaintext
I’ve had access to GPT-6.3 Astra for a couple weeks now and it’s an impressive model that solves a lot of the issues I had with GPT-6.2.

The most exciting thing it did for me was to operate a physical robotic microfilm scanning machine which allowed it to digitize a microfilm in codex for the cost of a gumball.

You can read about how that process worked and why that’s a big deal for historians on my substack, here:

https://generativehistory.substack.com

If you haven’t seen an automated microfilm scanner, these are devices onto which you load a physical roll of film that contains tiny images of documents. It connects to a computer with a USB cable and researchers then use a software program to control the machine’s servos  to advance and retreat the film, focus or zoom the lens, adjust brightness and contrast etc. 

The program was already capable of doing some automatic scanning but the feature relies on there being a sizeable blank space between documents on the reel to trigger the actions. Many reels lack such ideal separations and in the past this would have meant sitting at the scanner manually adjusting and capturing images. 

In fact on a previous project I ran, it took a rotating team of grad students three years just to capture 1,500 microfilm reels containing about 10 million images using three different scanners.

GPT 6.3 Astra scanned images at a rate of about 4 seconds per HD image, including adjustments and capture. That would have cut down the time necessary to complete a project like this by about two thirds, while driving the cost to almost nothing (about 2% of weekly usage on a $100 a month plan per reel). Those students I employed at significant hourly rates could have spent their time actually analyzing the data (a much more useful exercise for them and researchers) rather than operating scanning software.

It was a surreal experience to watch ChatGPT run a robotic scanner in my office, faster and more effortlessly than I would have done. All I had to do was load the film and centre it in the carrier.

We are genuinely at the point where, for all practical purposes, I don’t see much left that I’d want AI to be able to do in historical research. That’s not to say that it won’t continue to improve at things like researching and writing whole books or articles, but I actually don’t want it to do that for me. This is why we desperately need think about what we want to specifically reserve for human historians, when to do that, and why because we may not agree on where those lines should be drawn. And we’ll need to draw it very soon because of how fast the technology is accelerating.
```

### #21｜无密钥破译 1841–1843 萨克森德法外交密信 5,703 位数字（含 CHIFFRE/GESANDTSCHAFTSARCHIF）
- **作者与原帖**：prinz (@deredleritt3r) · [查看原推文](https://x.com/deredleritt3r/status/2131507816342966685)
- **技术栈**：`Cryptanalysis` / `Frequency/Domain`

![#21 prinz (@deredleritt3r)](../assets/images/b21_deredleritt3r_p1.jpg)
![#21 prinz (@deredleritt3r)](../assets/images/b21_deredleritt3r_p2.jpg)
![#21 prinz (@deredleritt3r)](../assets/images/b21_deredleritt3r_p3.jpg)

```plaintext
GPT-6.3 Astra and I managed to crack a diplomatic cipher used by the Kingdom of Saxony in the 1840s!

The cipher appears in four letters written between 1841 and 1843 by the Saxon Foreign Minister, Heinrich Anton von Zeschau, to the envoy in St. Petersburg, Albin Leo von Seebach. To my knowledge, no full decipherment of these letters has ever been published.

The letters (two composed in German and two in French) are written partly in plaintext and partly in cipher, with Zeschau occasionally switching from one to the other in the middle of a sentence. The encrypted portions of the letters contain a total of 5,703 numerical digits.

We had no key.

One of the difficulties with this cipher is that each character consists of either 2, 3 or 4 digits and can represent an individual letter, a syllable or, apparently, the name of a person or country.  There was some existing work on how to separate the characters (Brice Dudout), but nothing sufficient to fully decipher the letters.

Astra guessed that the two diplomats might have been discussing "Gesandtschaft" (diplomatic mission).  Using a statistical clue from the French letters that 216 might mean S, the model found this word in the following sequence of characters:

533 791 66 14 11 216 796 288 11 216

The model reasoned that 11 216 (which repeats twice in this sequence) might mean T S.  Plugging in the remaining letters and syllables, we get:

GE SA N D T S CH AF T S

The next four characters are 588 796 43 86, which we eventually deciphered as AR CH I F.

Gesandtschaftsarchif!  The archives of the diplomatic mission.

So, what were the Saxons encrypting?

- A large portion of the coins circulating in northern Germany had mysteriously disappeared. Zeschau suspected that the money was making its way to Russia and wanted to know by what routes it was getting there.

- Zeschau was interested in Britain's fears regarding its possessions in the East Indies and had apparently spent much time contemplating the peculiar relationship between the East India Company and the British government.

- In October 1843, shortly after a military uprising in Athens forced King Otto of Greece to agree to a constitution, Zeschau wanted to know what the Russians thought of recent events in Greece.

- In June 1843, the King of Saxony had graciously granted Seebach four months' leave to visit the baths.  Zeschau wanted him to pack his confidential papers in a sturdy chest, tie it up, seal it, deposit it with a friendly German diplomatic mission and send the original receipt back to Dresden.

One of the items Seebach was specifically instructed to put in the chest was:

796 43 86 09 593

CH I F F RE

The very cipher we were trying to crack!
```
