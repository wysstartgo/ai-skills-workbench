# 第一性原理解决问题：17 节中英双语完整手册

> 依据 [@Tz_2022 中文翻译版](https://x.com/Tz_2022/status/2132990943318167778) 与 [@BookNoteApp 英文原版](https://x.com/BookNoteApp/status/2132830542512943392) 全部 16 张高清长图逐页精校转录，保留全部逻辑图解、规则框（RULE / 规则）与经典案例。

---

## 引言 / Introduction

大多数人碰到问题，第一反应是照搬：看看别人怎么处理，自己也差不多照做。日常小事大多如此，这招挺管用，还省时间。

可问题一旦变难、变陌生，或者怎么都推不动，照搬就不灵了。**抄来的不只是答案，还有答案背后的全部假设，包括那些本来就错的。** 第一性原理思维（First principles thinking）是一种习惯：把问题一层层拆下去，直到只剩几条确凿的事实，再从这些事实出发，重新搭出自己的答案。

---

## 第 01 节：照搬，还是推理 / Section 01: Copying vs. Reasoning

做决定有两条路：
1. **照搬（Copying / 类比推理 Reasoning by analogy）**：别人怎么做，就跟着怎么做，因为那套办法看起来对他们管用。
2. **从第一性原理出发的推理（Reasoning from first principles）**：先弄清自己处境里的事实，再据此推出答案。

```
问题 (Problem) ---- 照搬 (Copying, 虚线捷径) ----> 答案 (Answer)
    \                                                 ^
     \________ 推理 (Reasoning, 触底) _______________/
             [  确凿事实 (Facts)  ]
```

* **真实案例 · 选专业盲从**：有人挑专业，只因为父母和哥哥都当了会计。家里人都走这条路，看起来很稳妥，可从没人问过：这条路适合他吗？他擅长什么？喜欢什么？这个选择是抄来的，不是想出来的。照搬又快，多数时候也没错。麻烦在于，理由被藏起来了——等到这些理由已经不适用于自己，往往还浑然不觉。

> **规则 01 / RULE 01**：发现自己做某件事只是因为「别人都这么做」，先停下来，问问对方的理由对自己还成不成立。  
> *When you notice you are doing something because others do it, stop and check whether their reasons are also true for you.*

---

## 第 02 节：什么是第一性原理 / Section 02: What a First Principle Is

**第一性原理，就是再也拆不动的事实。** 它不看谁的意见，也不看事情「通常怎么做」。两千多年前，亚里士多德（Aristotle）就把它称作认识事物的最初依据（the first basis from which something can be known）。

```
           [ ]             \
         [ ] [ ]            |  信念 / Beliefs (一层叠一层，可改变)
       [ ] [ ] [ ]          /
  [ ] [ ] [ ] [ ] [ ]      <-- 第一性原理 / First principles (最底层确凿事实)
```

信念是一层叠一层的。顺着每个信念往下追问「它靠什么撑着」，总会碰到一个再也追问不动的东西，因为它本身就是真的。这些就是第一性原理。它们之上的一切都可以改，哪怕沿用了很久。

> **规则 02 / RULE 02**：关于问题的一切看法都可以质疑，只有最底层的事实除外。  
> *Treat everything you believe about a problem as open to question, except the facts at the very bottom.*

---

## 第 03 节：事实和假设 / Section 03: Facts vs. Assumptions

人们对一个问题自以为「知道」的东西，大多并不是事实（Fact），而是**假设（Assumption）**：没核实就信了的东西。置身其中，假设摸起来跟事实一模一样，所以格外难发现。

| 事实 (Facts) | 假设 (Assumptions) |
| :--- | :--- |
| —— 仅有寥寥几条（经本人亲自核实） | ———— 堆满一整列（未经检验便信以为真） |

* **真实案例 · 「我数学不好」**：有人总说自己数学不好。回头去找这个想法的源头，不过是十二岁那年考砸过一次，外加一位老师叹了口气。此后便再没人检验过它。**事实只有一条：小时候有一次考试没考好。** 「数学不好」是叠在这上面的假设，却悄悄替他做了很多决定——从选什么科目，到哪些工作他从来没去申请。

> **规则 03 / RULE 03**：把对这个问题的所有看法写下来，逐条标上「事实」或「假设」。**只有亲自核实过的，才算事实。**  
> *Write down everything you believe about the problem. Next to each belief, write "fact" or "assumption". Only count something as a fact if you have checked it yourself.*

---

## 第 04 节：一路问到底 / Section 04: Ask Why Until You Hit the Bottom

想挖到问题底下，最快的办法是连着问「为什么」：先问它为什么会发生，再对得到的答案继续问为什么。丰田把这套做法定成了工厂的标准流程，叫**五个为什么（Five Whys）**，因为大约问上五轮，通常就能摸到真正的原因。

* **真实案例 · 每天上班迟到**：

```
[上班迟到 Late for work]
   ↓ 为什么？ (why?)
[出门太晚 Leaves the house late]
   ↓ 为什么？ (why?)
[在找钥匙 Looks for the keys]
   ↓ 为什么？ (why?)
[钥匙没有固定位置 Keys have no fixed place]  <-- 可直接动手改变的底层原因
```

几乎天天迟到，晚了十分钟出门是因为在找钥匙、钱包和工牌；要找是因为每晚放的地方都不一样。真正的原因既不是起晚了，也不是「没条理」的人格标签，而是**钥匙没有固定位置**。门口放个小碗，问题就解决了。

> **规则 04 / RULE 04**：问题一再出现，就连着问「为什么」。问到能直接动手改的那一层，再停。  
> *When a problem keeps happening, ask why it happened, then ask why about your answer. Stop when you reach something you can change directly.*

---

## 第 05 节：把问题拆开 / Section 05: Break It Into Parts

大问题整块摆在面前，很难想清楚。拆开之后，它往往变成几个小问题，其中有些比原来那个整体好办得多。

* **真实案例 · 马斯克造火箭（SpaceX）**：2000 年代初，埃隆·马斯克想把火箭送上火星，却发现买一枚火箭要花几千万美元。他没有接受这个报价，而是换了个问法：**火箭到底是用什么做的？** 答案是铝（Aluminium）、钛（Titanium）、铜（Copper）、碳纤维（Carbon fibre）还有燃料（Fuel）。他接着问，这些材料在公开市场上值多少钱？结果是，大约**只占成品火箭售价的 2%**。其余 98% 的价格，来自火箭历来的制造和销售方式，跟材料本身无关。

> **规则 05 / RULE 05**：把问题拆成几部分，一部分一部分地看。最烧钱的那一块，往往不是你以为的那一块。  
> *Split the problem into its parts and look at each one separately. The part that costs the most is often not the part you expected.*

---

## 第 06 节：找到真正的目标 / Section 06: Find the Real Goal

人们常常把「想要什么」和「打算怎么得到它」搅在一起。一旦搅在一起，就只会去找长得像第一个念头的办法。

* **真实案例 · 电钻 vs 墙上的洞**：营销圈有句老话：**人们要的不是电钻（a drill），而是墙上的一个洞（a hole in the wall）。** 电钻不过是打洞的办法之一。认定自己要买电钻的人，会花一下午比较各种电钻；而清楚自己要的是「洞」的人，也许会改用免钉挂钩（adhesive hook），或者去邻居家借一把电钻。

```
电钻 (A drill)    --- \
挂钩 (A hook)     ----> [ 墙上的洞 (The hole) ]
找邻居借 (Neighbour) -- /
```

> **规则 06 / RULE 06**：找办法之前，先写下真正想达成的目标。**目标里不要出现任何具体方案。**  
> *Before you look for solutions, write down what you are really trying to achieve, in a way that does not mention any solution.*

---

## 第 07 节：真限制，还是老习惯 / Section 07: Real Limits vs. Inherited Limits

有些限制来自事实，只能绕开；另一些来自习惯——很久以前有人出于某个理由定下了它，如今理由早已不在，后来的人却不问缘由，一直照做。

* **真实案例 · 外婆的小烤盘（切掉两头的火腿）**：一位女士每次烤火腿都要先把两头切掉。女儿问为什么，她说妈妈一直这么做。母女俩去问外婆，外婆笑了：原来当初外婆家的烤盘太小，整只火腿放不下，只好切掉两头。**三代人守着的，其实是一条只为那口小烤盘定下的规矩。**

> **规则 07 / RULE 07**：听到「一直都是这么做的」，就去问：当初是谁定的，为什么这么定。理由没了，规矩也可以放下。  
> *When someone tells you "that is just how it is done", ask who first decided it and why. If the reason no longer applies, neither does the rule.*

---

## 第 08 节：和最低限度比一比 / Section 08: Compare It to the Minimum

有个好用的检验方法：**假如从零开始，这件事最简单、最便宜或最快能做成什么样？** 拿这个最低限度（Minimum）对照现在的做法（Now），差距有多大，就说明现在的做法里有多少只是习惯，而不是必要。

```
现在 (Now)   : [ 已用核心 |      没人看的页面 (Pages nobody reads) ~3小时      ]
最低限度 (Min): [ 20分钟 ]
```

* **真实案例 · 每周五的十页周报**：有人每周五下午都要写一份十页的周报。他问起这份报告到底有什么用，才知道经理只从里面取三个数字，用来安排下周的工作。最低限度的版本就是这三个数字，二十分钟就能整理好。另外三个小时，全花在了没人看的页面上。

> **规则 08 / RULE 08**：凡是耗掉大量时间或金钱的事，先算出仍能把事办成的最小版本，再问问自己：为什么要做得更多？  
> *For anything that takes a lot of your time or money, work out the smallest version that would still do the job. Then ask why you are doing more than that.*

---

## 第 09 节：从零重建 / Section 09: Rebuild From the Ground Up

把问题拆开，只算做完了一半。另一半，是把这些事实按新的方式重新拼起来，而不是照着从前的做法来。

* **真实案例 · SpaceX 可复用火箭**：弄清原材料成本极低之后，马斯克没有去找更便宜的成品火箭，而是创办了 SpaceX，直接买原材料，大部分零件自己造，并实现了火箭着陆与重复飞行（老牌厂商从没做过）。发射成本降到同行报价的一小部分。**材料一直都很便宜，真正改变的，是有人从这些事实出发重新把火箭造了出来，而不是沿用老办法。**

> **规则 09 / RULE 09**：拿到事实后，只根据这些事实设计答案。**做完了，再拿别人的做法来对照。**  
> *Once you have the facts, design your answer from them alone. Compare it with how others do it only after it is finished.*

---

## 第 10 节：用大白话讲清楚 / Section 10: Explain It Simply

一件事如果没法用大白话讲清楚，多半还没拆到位。生僻词和行话（hard words and jargon），常常正好盖住了理解断掉的地方。

```
晦涩的词 (Hard words)  o ~~~ 绕弯曲线 ~~~> 一头雾水 (Lost)
大白话   (Plain words) o ----------------> 懂了 (Got it)
```

* **真实案例 · 费曼（Richard Feynman）的物理课**：物理学家理查德·费曼曾被请去给大一新生讲一个物理难点。几天后他回来说讲不了：这个问题他没法讲到新生能懂的程度，而在他看来，这说明其实还没有人真正弄懂它。对费曼来说，能不能讲简单，就是检验有没有真懂的标准。

> **规则 10 / RULE 10**：把问题大声讲给完全不懂的人听。讲到卡住，或者想拿个漂亮词糊过去的地方，就是还没弄懂的地方。  
> *Explain the problem out loud to someone who knows nothing about it. Wherever you get stuck or reach for a fancy word, you have found something you do not yet understand.*

---

## 第 11 节：先测试，再相信 / Section 11: Test Before You Trust It

用第一性原理搭出来的答案，牢不牢，全看底下的事实。只要其中某个「事实」其实是假设，上面搭的一切都可能出错，推理再仔细也没用。

```
计划 (Plan) ---> [ 小测试 Small test ] --- 有效 (works) ---> 投入 (Commit)
                                       \-- 失败 (fails) ---> 停止 (Stop)
```

* **真实案例 · 在家卖 \$30 蛋糕**：有人算了一笔账，觉得靠在家卖蛋糕就能谋生。账算得很细，但整件事都押在一个信念上：附近的人愿意花 \$30 买一个蛋糕。辞职之前，完全可以先去周末市集摆几次摊直接试一试。就算没人买，损失的也只是几个周末，而不是一份收入。

> **规则 11 / RULE 11**：找出新计划最依赖的那个信念，投入之前，先用小成本的办法试一次。  
> *Find the one belief your new plan depends on most, and test it in a small, cheap way before you commit to the plan.*

---

## 第 12 节：什么时候不必用 / Section 12: When Not to Use It

第一性原理思维又慢又费神。每个决定都这么来一遍，别的事就顾不上了。多数日常决定，照着已经管用的办法做就好。比如怎么煮鸡蛋，没必要从头推一遍。

三种值得花力气深挖的情况：
1. **卡住了**，老办法已经不管用（Stuck）；
2. **决定事关重大**，而且很难撤回（Large and hard to undo）；
3. **周围人都这么做，却没人说得出为什么**（Consensus without reason）。

> **规则 12 / RULE 12**：日常小事照搬就好。第一性原理思维，留给卡住的问题和事关重大的决定。  
> *Copy for small, everyday decisions. Save first principles thinking for the problems where you are stuck or where a lot is at stake.*

---

## 第 13 节：实战案例 · 没时间健身 / Section 13: Worked Case: No Time to Get Fit

* **表面困境**：马克想健身但工作时间很长，觉得没时间，因为在他脑中「健身 = 办卡 + 开车去健身房 + 每次一小时 + 每周四次（共约 6 小时/周）」，日程排不下就干脆什么都不做。
* **拆出三个隐藏假设**：必须去健身房、每次必须一小时、每周必须四次。
* **底层事实**：
  1. 肌肉在逐渐加大的阻力下会变强；
  2. 心脏持续高强度运转一段时间会变得更健康。（两条事实均未提及健身房！）
* **从零重建方案**：每周三次、每次二十分钟（合计仅 1 小时），在家做自重训练，每次比上次稍难一点——正好塞进他本来就有的时间里。

---

## 第 14 节：实战案例 · 她其实不需要那门课 / Section 14: Worked Case: The Course She Did Not Need

* **表面困境**：做客服的莎拉想转到市场营销，以为必须先考一张营销资格证书——花费 **\$40,000、两年时间**，为此攒了很久的钱。
* **亲自核实**：她翻了 30 条营销岗位招聘信息，又找了 2 位负责招这类岗位的人聊了聊。虽多数招聘写了资格证书，但招聘方真正看重的是：**候选人能不能拿出带来客户的证据（proof that a candidate can bring in customers）**。证书只是证明方式之一，本身不是证明。
* **从零重建方案**：免费帮一家本地商家做一次小型营销活动，测量效果，带着真实业绩结果去面试。**耗时仅几个月晚上，不用两年，也不用 \$40,000。**

---

## 第 15 节：为什么会觉得别扭 / Section 15: Why It Feels Uncomfortable

对大家都默认的事去问最基本的问题，起初会显得有点迟钝。开会时问一句「我们为什么要这样做？」（`Why do we do it this way?`），听起来可能很天真，好像漏掉了别人都明白的常识。

多数人就卡在这一步——不是因为问题问错了，而是因为这么问显得不好看。其实身边的人往往也不知道答案，他们只是接着前人的做法往下走，就像那个切火腿的家庭。**这种别扭的感觉，通常说明你碰到了一件很久没人核实过的事。**

> **规则 13 (Sec 15) / RULE**：问基本问题时，难免会觉得别扭。照样问，然后留意：有多少次，其实没人答得上来。  
> *Expect to feel awkward when you ask the basic questions. Ask them anyway, and notice how often nobody has an answer.*

---

## 第 16 节：一张纸，拆开任何问题 / Section 16: How to Break Down Any Problem on One Page

把问题摊在纸上，比只在脑子里想要容易，因为纸上能一眼看到所有信念：

1. 在纸的最上端，用一句话写下问题（不要带方案）。
2. 在下面列出你对这个问题的全部看法，一行一条。
3. 划掉所有**没有亲自核实过**的看法。
4. 圈出剩下的，这些就是**事实**。
5. 只用圈出来的事实，写出**三种不同的解法**。

---

## 第 17 节：五个问题，戳破假设 / Section 17: Five Questions That Break an Assumption

拿不准一件事到底是事实还是假设时，用这五个问题过一遍那个信念：

1. **我怎么知道这是真的？**（如果答案是「大家都这么说」，那就是假设）
2. **这个看法是从哪来的？**（很多看法最初只来自很久以前的某一个人、某一件事）
3. **我信了它，谁会受益？**（如果一个看法能让别人赚钱，就值得多看一眼）
4. **怎样才能证明它是错的？**（如果想不出任何能推翻它的情况，说明其实还没真正检验过它）
5. **如果它不是真的，我会怎么做？**（答案常常会露出那个一直被忽略的选项）

> **规则 14 (Sec 17) / RULE**：做重大决定之前，把最依赖的那个信念，用这五个问题过一遍。  
> *Before you make a big decision, run the belief it depends on most through all five questions.*
