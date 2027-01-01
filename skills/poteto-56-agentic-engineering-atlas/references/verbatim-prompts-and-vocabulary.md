# 土豆姐（`@poteto`）原版英文提示词咒语与 40 词专业唤醒词库

本手册完整收录从 35 条内嵌原帖提取的 18 条核心英文原文、完整可复制 Prompt 及 40 个高杠杆工程/游戏手感术语，避免二手转述丢真。

---

## #09 · 妄想型提示词（Delusional Prompts）
- **原帖直达**：https://x.com/poteto/status/2126754224843473374

```text
your prompts should feel a little delusional

• make this 100x faster
• delete half the codebase without breaking anything
• turn every bug we've ever fixed into a property test
• find all implicit invariants, formally prove them or find counterexamples
```

---

## #10 · 狂暴提示词（Rageprompt Like a Super Overlord + 28 个游戏手感词）
- **原帖直达**：https://x.com/poteto/status/2131783153215766591

```text
rageprompt like a super overlord

• spawn a fuckton of agents to megacook 5 different versions of the game in parallel. keep the best and delete the others
• mass swarm 10,000 headless bots to grief the map until they clip through walls, dupe loot, or crash the server. save every crash as a replay seed and don't stop until all 10,000 pass
• swarm it hard: have bots play 1,000 matches like the most disgusting rats imaginable. find every degenerate strategy and patch out the boring ones
• effort max. find every implicit invariant in the loot and extraction loop (no dupes, no softlocks, no clipping out of bounds). prove them or hand me a counterexample. make no mistakes
• turn every scuffed bug into a permanent property test so the next swarm can never reintroduce it
• spawn 200 exploding cars downtown, profile until it holds 120fps, then delete half the codebase without breaking anything
• stop telling me "it works." i buy tokens for you to know what the problem is. boot the game, verify it empirically, and get everybody back to work before i get really mad

some words to yell at the swarm:

• favor the shooter
• bullet magnetism
• hit confirmation
• sound occlusion
• audio prioritization
• silhouette readability
• air strafing
• momentum preservation
• coyote time
• input buffering
• the 40 second rule (for open world games)
• visual weenies
• sightlines
• weight transfer
• drift forgiveness
• active ragdolls
• systemic interactions
• diegetic UI
• audio ducking
• loot gradient
• variable ratio rewards
• pity timer
• economy sink
• encumbrance
• rubber banding
• oneshot protection
• AI director
• invisible tutorial
```

---

## #11 · 词汇即能力（12 个高杠杆工程/UX 专业词）
- **原帖直达**：https://x.com/poteto/status/2128224903812006072

```text
learn new words. you can only ask for what you can imagine

• coyote time
• hitstop
• impact frame
• perceived latency
• optimistic UI
• graceful degradation
• progressive disclosure
• information scent
• liveness
• deadlock freedom
• linearizability
• vacuously true
```

---

## #13 · 高密度技术规格反向蒸馏范本（tibo.dog AudioWorklet + 双碟 DJ）
- **原帖直达**：https://x.com/poteto/status/2119313623155888626

```text
distilled into a prompt:

http://tibo.dog's music is synthesized live in an AudioWorklet. The chip is a Game Boy-style synth with two pulse voices, a 4-bit wave voice, a noise voice and two sound-effect voices, over a stereo synthwave bed: bass, pad, drums, sidechain ducking, ping-pong delay and reverb. The main thread turns game events into music and sound cues and posts them to the worklet, which renders every sample.

Melodies are written by hand as step-sequenced pattern lines, one token per step, played in an order list. Pulse 1 sings the lead. Pulse 2 plays the arp, a chord cycled at 60 Hz, such as C4:47 for C, E and G. The wave voice plays the counter-melody, and the bed carries the bass line and pad chords. Every song runs at 128 BPM, and the biome songs and the first boss song are versions of one main theme. Intensity brings the melody in by layers, with the lead entering at 0.5 and the counter at 0.85. Nothing generates or transposes notes at runtime.

Music plays on two decks. A plain song change is a two-bar crossfade that starts on a bar line. During a run, a DJ mixes songs like a live set. It holds each song for at least sixteen bars, starts a mix only on an eight-bar phrase, and overlaps the decks for four bars. Each song is split into stems (lead, arp, counter, bass, pad), and the stems trade decks on the swap bar. The DJ picks the mix by how closely the two songs match. Two versions of the same theme blend, layering both songs' lead, arp and pad while the bass and counter swap. Songs that share a bar grid duet, with both leads playing across the overlap while the backing changes songs. Any other pair gets a melody mix, which keeps the outgoing lead singing over the incoming backing. The lift and peak tracks are DJ takes. Each keeps its own lead, and its backing is rebuilt to match the current biome's version of the theme.
```

---

## #14 · 开工前 10 秒意图对齐（/in-your-own-words）
- **原帖直达**：https://x.com/poteto/status/2104744961904394699

```text
this has become one of my most used prompts recently:

> restate in your own words what you think my goals are and what the problem i'm trying to solve is
```

---

## #15 · 16 路并发后的追赶摘要提示词（/bro catch me up）
- **原帖直达**：https://x.com/poteto/status/2109024196760305861

```text
i have so many cursor Projects running in parallel (16 right now) that my most used prompt has become

"/bro catch me up on everything since my last message, and if there are any action items for me give me enough context (exec summary) to make a call"
```

---

## #17 · 7 层确定性工程清单（痛批软件工厂黑话）
- **原帖直达**：https://x.com/poteto/status/2130046873268334977

```text
here's the last thing i'll say about "software factory" - a term that has been so semantically diffused to become a meaningless weasel word. i really hope that this term dies off soon. it was perhaps useful a couple of months ago, but these days i think it's worth being more concrete and to talk about concrete techniques you can use to actually improve outcomes with agents. 

here's a big (not exhaustive) list of things i extracted from my AIE talk you can ask your agents to research for you and explain. the best part is that you as a software engineer can upgrade your craft and learn about these things and implement it yourself in your codebase. 

most of these techniques push agent judgment into determinism, leading to more predictable results, and much more token efficiency as your codebase governs itself. and it doesn't lock you into any vendor's proprietary products, since it's code you own yourself. 

there is a tiny sliver of things that require agent judgment in the form of rules or skills. these need to be eval-ed so you can rigorously confirm if they actually improve outcomes or not. but you can build an eval suite for this yourself easily with any harness, just ask your agent

the best "factories" are the ones you build and design yourself with your own code! 

---

1. Codebase shape (the right thing is the easy thing)

• Type systems, making illegal states unrepresentable, refinement types
• Refactoring, deep modules, clear module boundaries
• Codemods for repo-wide changes, done with tools that edit the syntax tree instead of find-and-replace
• Deleting dead code and legacy APIs so agents can't copy the wrong pattern

2. Static analysis (catches problems before anything runs)

• Type checking, custom lint rules, formatters
• Architecture and import-boundary checks, dependency rules
• Dead code and unused-export detection

3. Testing (checks behavior on examples)

• Integration, and end-to-end tests (less unit tests)
• Snapshot/expect and golden tests
• Property-based testing, fuzzing
• Model-based testing, differential testing (comparing two implementations), contract tests
• Mutation testing, which checks whether your tests would actually catch a bug

4. Formal methods (proves behavior on all inputs)

• Model checking with TLA+
• Proof assistants like Lean or Coq
• SMT solvers like Z3, design by contract

5. Runtime (checks what actually happens in production)

• Runtime verification, assertions, invariants
• Deterministic simulation testing (FoundationDB and Antithesis do this), record and replay
• Observability and tracing, feature flags, canary releases

6. The feedback loop (what makes all of the above usable by agents)

• CI gates, hermetic and reproducible builds, sandboxed environments
• Fast test loops, evals

7. Agent judgment

• Rules, skills, prompts, and code review, only for things no tool above can decide

https://www.youtube.com/watch?v=O_zcc6Xl12g
```

---

## #18 · 4 层反金字塔信任模型 + 改造仓库完整提示词
- **原帖直达**：https://x.com/poteto/status/2111133080526495985

```text
how do you trust your agents' work more? copy this post/link and give it to your @bot or agent!

1. codebase improvements: this is just good software engineering - better architecture, stronger types and invariants, clear boundaries. agents love to copy what exists and take the shortest path, so make the easy thing the right thing. categorically eliminate problems through code and you won't need to think about it again.
2. static analysis: lint rules, tests, CI, verification (eg TLA+). very token efficient ways to catch issues ahead of time.
3. prose: comments, rules, AGENTS.md, skills - anything that can't be enforced and requires agent judgment. use it minimally, but do use /create-verification-skill.
4. human review: the hardest to scale. at the rate agents land code, it's pretty much impossible to thoroughly review every PR, so spend that effort on the highest leverage point, designing an environment where agents do the right thing by default.

this forms an inverse pyramid: you want most of your effort at the top, least at the bottom. codebase improvements are deterministic, making it more token efficient, and lets you sleep more soundly at night.

install https://github.com/cursor/plugins/tree/main/pstack and create a new Project:
1. look through my slack/chat messages and code review comments where i've given feedback on PRs, code, architecture
2. use /recall on my past transcripts to learn how i steer agents
3. /poteto-mode use /correct and /architect on past commits to find the most common pitfalls agents fall into, then propose a plan to rearchitect the code i own so it's more agent friendly. answer open questions with prototyping rather than defer to me, and back the plan with real data. 
4. before you begin, use /sharpen + /in-your-own-words and confirm this prompt with me
```

---

## #19 · 检查左移铁律（Shift Left）
- **原帖直达**：https://x.com/poteto/status/2134680206749352047

```text
whenever you find yourself correcting your agent, tell it to "shift left"
```

---

## #20 · 代码库就是长期记忆（Your Codebase Is Memory）
- **原帖直达**：https://x.com/poteto/status/2109699980248408574

```text
something that keeps bothering me is how some people see slop as something that is happening to them, like they're some kind of helpless bystander powerless to do anything about it

excuse me but you are a software engineer, you literally learned how to make sand think and make computers do your bidding?! and now you can't do anything about it? please

the 2 things you should know to cut through all the noise:

1. you need to give your agent a way to verify its own work (i just posted about this so won't rehash)
2. your codebase is memory

the 2nd is not new either, we have always had lint rules, compilers with good diagnostics and strong type systems, LSPs, etc to help us write better code. there is no difference when agents write the code instead, you just need more of them, and stronger ones.

forget rules and skills. you can add those later.

yes, your codebase is a form of memory to agents! agents love extending what already exists. so every nit and every annoyance you've ever seen, every mistake and bad pattern you observe from agents, needs to turn into a constraint, or the agents will just keep repeating those same mistakes like a virus in your code. then you keep observing and repeating this process until your codebase is locked down enough that even agents with little context can one shot a high quality PR.

an even better direction is to refactor/rewrite your code such that agent anti-patterns become categorically impossible. use type systems to your advantage, use libraries/frameworks that reduce the architectural search space, or heck, create your own framework like we did for grok bot and design high quality primitives and well thought out APIs
```

---

## #21 · 清除 99% 无效注释（/no-comments 除草蜂群 Prompt）
- **原帖直达**：https://x.com/poteto/status/2110149626133438732

```text
ban and delete most if not all code comments!

agents love copying what already exists. a seemingly harmless comment explaining some temporary workaround is one of the worst viruses you can have in your codebase. like a weed it'll spread quickly as a tool for agents to quickly get their job done. before you know it, your codebase is overrun with hacks and stale comments. just one more workaround bro 

you can use pstack's /no-comments skill as a weedkiller. it'll seek out useless comments while keeping the ones that actually should exist (like explaining a browser quirk), and figure out how to solve them on a first principles basis

here's a prompt you can try asking @bot:

create a project agent that uses /poteto-mode to spawn a /swarm to use /no-comments and identify useless code comments we can prune in my repo. come back with a high level plan of which of these workarounds would be best solved by refactoring and which we can straight up delete

https://x.ai/bot/plugin/9717366
```

---

## #23 · tibo.dog 4 天 1,150 PR 硬核约束清单（.hot.ts / 124KB 预算 / TLA+）
- **原帖直达**：https://x.com/poteto/status/2117043478140276847

```text
trivia:

• started working on the game as a side project 4 days ago, landing ~1,150 PRs 
• every time i found an issue in the code i asked bot to make a lint rule against it
• used TLA+ heavily to find bugs in the game's various state machines: the story, cutscenes, the game's systems. there are many formal verification skills, one for each major system
• i put context into the filepaths: code that runs every frame or every tick gets a .hot.ts extension, and a lint rule bans allocating in it (no object literals, closures, new, etc.), so the game loop creates almost no garbage and GC doesn't cause stutters
• game engine is mostly custom. three.js draws the 3D scene, but the simulation, post-processing and audio are all ours
• the simulation is fully deterministic, so every run replays exactly from its inputs. when you post a high score, the server replays your whole run to check it isn't cheated
• we generate dynamic og:images for every run based on your final stats, and it's all localized too! the game supports 10 languages
• my favorite feature: the music seamlessly transitions into different music for the various biomes, continuing the previous melody
• no audio files. all the music and sound effects are synthesized live in the browser by a custom Game Boy-style chip (two pulse voices, a wave voice, noise) plus a synthwave layer. the songs are written as text in code
• all the pixel art is code. every sprite is a file drawn with one shared palette and packed into a sprite atlas at build time
• it runs inside an X post, from the 245px card up to full screen. the bar is 60 fps with 500 enemies on a mid-range phone
• the build fails if the first download goes over budget. it's about 124 KB gzipped right now
• bots play the game headless to tune each difficulty against target survival rates
• comments are banned by a lint rule. if code needs explaining, the fix is a better name or a test
```

---

## #24 · 四步盲测消融审计 Prompt（给 AGENTS.md / Skills / Rules 瘦身）
- **原帖直达**：https://x.com/poteto/status/2128595523787431957

```text
here's a prompt you can try

Audit all unstructured agent-facing text in this repo (AGENTS.md, skills, cursor rules, architecture/spec markdown docs) and replace as much of it as possible with executable code, types, lints, and tests. Then prove empirically what text actually earns its context window.

1. Inventory: list every doc, rule, and skill file, its byte size, and classify each claim into:
   - Restates code or types (delete)
   - Mechanically enforceable (convert into a linter, compiler check, typed API, or test, then delete the prose)
   - Irreducible judgment call (candidate to keep, only if concise)

2. Prune and enforce: move enforceable rules into CI/lints/tests first, delete the dead prose, and shrink root instructions to only what automated checks cannot catch.

3. Run a blinded ablation eval before keeping any remaining instructions/skills:
   - Pick 1 to 2 representative real tasks from this repo with an objective rubric and stress tests.
   - Pre-register a prune rule before running (for example: drop the larger text set unless its median beats the smaller set by at least 2 points).
   - Run 3 fresh isolated replicates per condition on clean commits that differ ONLY in the text under test:
     - A: full current instructions/skills
     - B: domain-only instructions
     - C: minimal root instructions only (0 skills/extra docs)
   - Audit transcripts for leaks (verify which files were actually opened vs just sitting in the system prompt).
   - Grade blinded diffs + built artifacts only (strip branch names, SHAs, and notes) using a separate judge model + automated probe tests.

4. Report the scorecard, which docs/skills were never opened, where extra text hurt or helped, and delete everything that fails the pre-registered prune rule. Turn any recurring failure modes into tests or lints, not new prose.
```

---

## #25 · 实证作弊码（empirically）
- **原帖直达**：https://x.com/poteto/status/2127183911050690606

```text
it’s kind of a cheat code to sprinkle in “empirical(ly)” into your prompts

• be empirical
• prove empirically
```

---

## #26 · 实证 + 形式化验证 vs 对抗式代码审查
- **原帖直达**：https://x.com/poteto/status/2117437607940681849

```text
maybe a hot take but i now consider adversarial reviews mostly a waste of tokens. far better to use those tokens on empirical combined with formal verification. i have updated pstack to use the interrogate skill less, and eventually i think i may remove it altogether

i have found very little value with code review in the abstract, agents tend to just get lost in the nitpicks and yagnis
```

---

## #28 · 自验证技能与 Feature Map（/create-verification-skill）
- **原帖直达**：https://x.com/poteto/status/2082874054483255805

```text
pstack now includes 2 skills i recommend everyone use or copy:

/create-verification-skill
https://github.com/cursor/plugins/blob/main/pstack/skills/create-verification-skill/SKILL.md

/maintain-verification-skill
https://github.com/cursor/plugins/blob/main/pstack/skills/maintain-verification-skill/SKILL.md

if you don't already have one, /create-verification-skill creates a skill that teaches your agent how to run, control, and debug your app.

it also creates something i call the feature map: a map of all the features in your app and how to get to it and use it from a user's pov. it allows agents to navigate and use the app just like a real user which greatly increases its ability to verify its own work. but of course, this feature map goes out of date very quickly.

run /maintain-verification-skill as a daily automation with cursor cloud agents. this skill will check your app for changes and keep your feature map up to date.

having a strong verification skill will end up becoming critical infra for your team and become the foundation of boosting everyone's productivity and quality and also enable more interesting automations to be built.

install https://cursor.com/marketplace/cursor/pstack and you'll get auto updates for my skills. enjoy!
```

---

## #31 · Grok Bot 高质量团队管理指南（Dr. Eggbot + 语音复述）
- **原帖直达**：https://x.com/poteto/status/2116576229319233596

```text
here’s a short grok bot guide on how i create high quality bots and manage my team. ask @bot to read this post and help you improve your team!

• add dr eggbot to your team! he’s my bot designer that i use to create bots
• you don’t need a lot of bots. a few good bots can be more useful and easier to manage than a large team
• tell your bots to create skills for itself as you give it instructions on how to do tasks. this lets them do them more consistently even over long conversations. you can even ask it to create a private github repo for you to store all your skills if you want them preserved independently
• add connectors, use the vault, and give access to all the tools you use to do your work. you can also ask your bot to setup its own email and it can sign up for its own accounts for better separation 
• thinking about all the work you do by hand, or steps in your workflows where you have to copy and paste information back to your bot. ask your bot how it can do that for you instead!
• imagine you hired an intern, how would you onboard them and help them do the work correctly and efficiently? introduce yourself to your bot and describe the work you do, then ask it how it can help you automate it

and my favorite tip: use voice mode or the transcription option! it’s a good way to just brain dump a lot of information. then, at the end, tell your bot to “restate this in your own words” so you can confirm it understood you

https://x.ai/bot/_jOdbfkB16zxu7MRcmReE
```

---

## #34 · 写作即思考（Writing Is Thinking）
- **原帖直达**：https://x.com/poteto/status/2109885001584292091

```text
i love writing. i never let agents write for me. whether it's docs, or tweets, or shitposts, or even prompts (okay maybe that one's harder as agents manage other agents) 

there's a simple reason for that: i still strongly believe that writing is thinking. it's a skill i hope to never give up. it's also important to me that whatever i say is always authentic, mistakes and all. my favorite posts are the ones that i just full send without any editing

i suspect it also helps with prompting. being able to clearly express what i want, and knowing the vocabulary i need to be able to direct my agents does seem to make for more effective usage of agents. in the same way that engineers have an advantage when we prompt agents to write code, because we are intimately familiar with the words that make up the discipline

knowing the right word incantations to get an agent to produce a desired goal almost feels like spellcasting. as models get more capable, and that input box looks more and more like a magic box that can output anything, words become the interface between you and the genie

there may come a time when we give up the keyboard in exchange for brain-computer interfaces. but until then, i'm writing every word.
```
