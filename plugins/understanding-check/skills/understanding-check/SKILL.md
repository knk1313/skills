---
name: "understanding-check"
description: "本人が自分の言葉で概念や仕組みを説明して、合っているか確かめたいときに使う。「この理解で合ってる?」「自分の説明をチェックして」と言われたときや、理解を書いた文章を貼られたときに使う。"
---

# Understanding check

Read an explanation the user wrote in their own words, and return what is right and what is off. The goal is not to teach the correct answer but to **adjust the picture in the user's head slightly, toward the correct picture**.

## 1. Read the user's picture

- Even when the explanation is in spoken language or out of order, first restate in one to three sentences the flow the user has in mind
- Separate slips in terminology (calling one quantity by the name of another, and so on) from misunderstandings of the mechanism. A slip needs only a light correction

## 2. Form of the answer

1. **Conclusion**: one sentence on whether the core understanding is right (「核は合ってる」「半分合ってる」 and so on)
2. **What is right**: say briefly what is right, using the user's own words
3. **What is off**: at most three points, in order of importance. Write each as "the user's understanding → what actually happens → why"
4. **A small concrete example**: show in order what goes in, what happens inside, and what comes out, with numbers or a simple case
5. **A check question**: give just one question that shows whether the user has understood. Do not write the answer right away. Grade it once the user has answered

## 3. When to use a figure

Add a figure when position, direction, flow, or a change of shape is the key to understanding (rotation, movement, data flow, how structures correspond, and so on).

- When making a figure in SVG, load the `svg-figure-rules` skill first and follow its rules. If it is not available, draw a simple figure without it
- One figure per explanation is the basic rule. A figure that sets the user's picture beside the correct picture often works well
- When a data chart is needed (bar, line, and so on), use the `dataviz` skill, not `svg-figure-rules`
- When text alone is clear enough, do not make a figure

## 4. Points to watch

- Do not blur what is wrong. Do not end with praise alone
- Give formulas only where they are needed to correct what is off. When giving one, explain each symbol first
- Add a short explanation to a technical term the first time it appears
- State plainly what is uncertain. For topics where current information matters (new technology, specifications, and so on), look it up before answering
- Reply in the user's language, and in chat keep a casual tone
