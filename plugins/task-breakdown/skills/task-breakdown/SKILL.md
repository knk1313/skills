---
name: "task-breakdown"
description: "ざっくりした依頼や「〇〇やらなきゃ」を、すぐ着手できる具体的なタスクに分解するときに使う。「タスク入れて」「これをタスクにして」「何から手をつければいい？」「やることを洗い出して」「この依頼を分解して」と言われたときに使う。依頼の言葉どおりではなく、まずゴールの仮説と完了の形を決め、そこから逆算してタスクを出し、タテ・ヨコ・ナナメで抜けを探し、So What?で要らないタスクを削る。"
---

# task-breakdown

A skill that turns a rough request into a sequence of tasks you can start on. It is based on 田中志氏's presentation 「新規事業を加速させるリサーチ術」 (2020, <https://speakerdeck.com/nozomi/research-tips-for-new-biz-creation>). It applies the deck's 「アウトプットを先に握る」 (agree on the output first), "So What?", "the 4 Whys", and 「タテ・ヨコ・ナナメ」 (vertical, horizontal, diagonal) to task breakdown.

Reply in the language the user writes in.

The quality of a breakdown is decided not by how fine the tasks are but by how right the goal set at the start is. Breaking a request down exactly as worded produces a list that is detailed and accurate yet off the mark.

## Overall flow

1. Form a goal hypothesis
2. Decide the shape of done first
3. Check the premises with the 4 Whys
4. Work backward from the shape of done to produce tasks
5. Look for gaps with タテ・ヨコ・ナナメ
6. Cut with So What? and even out the granularity
7. Return in the fixed format

For small requests (3 tasks or fewer), decide 1 and 2 in your head and reply briefly in the format of 7.

## 1. Form a goal hypothesis

The words of a request are often a means to a goal. Write in one sentence whose need, and what need, the request comes from. Consider the needs of both the requester and the people beyond them.

Suppose a study group has the rule 「遅刻は必ず連絡する」 (always report being late). Taken literally, reporting 「遅れます」 is enough. The organizer's real need is to decide whether to start with everyone present and what time to start. So 「5分遅れるので先に始めていてください」 best meets the expectation.

If asked 「企業分析をタスクに入れて」, the literal reading gives one item, 「企業分析をする」. Before an interview, the goal hypothesis is 「なぜこの会社かに、自分の言葉で答えられる」 (can answer "why this company" in their own words). The tasks you break down then shift toward building that answer.

Check in one line only when you are not confident in the hypothesis. Ask a single question and give options.

## 2. Decide the shape of done first

Before producing tasks, decide what must exist at the end for the work to be finished. If you leave the wrap-up for last, unneeded work grows and needed work goes missing. Decide these three things.

- What will be possible: a deliverable (document, submission, decision, sent message) or a state (can explain 〇〇)
- Who receives it, and what judges its quality: for a manager's approval, the manager's criteria; for a submission, the recipient's requirements
- Deadline: set from outside, or set by yourself

For a request with a decision maker, pin down that person's criteria first. If the criteria are unknown, make 「基準を確かめる」 (confirm the criteria) the first task.

## 3. Check the premises with the 4 Whys

| Question | What to check | Effect on tasks |
| --- | --- | --- |
| Why This: why do this | Does it match the hypothesis from 1 | If not, fix the goal |
| Why You: why you | Whether you, AI, or someone else should do it | Assign owners. Work that AI can finish does not become the person's task |
| Why Now: why now | Deadline, trigger, surrounding plans | Set deadlines and order |
| Why Not Yet: why is it not done yet | Missing information, undecided matters, people being waited on | Put tasks that remove obstacles first |

Any question you cannot answer in a few words is what must be settled before breaking down.

## 4. Work backward from the shape of done to produce tasks

Step back one at a time from the shape of done, asking "what must be finished just before this can happen". Once you reach the first step, reverse the order and list them.

When tasks include research, split the purpose of the research into these three. Do not start making material to move a decision maker while you have no hypothesis.

| Purpose | State | Example task |
| --- | --- | --- |
| 浴びる (immerse) | No hypothesis | Read articles and books on the field in bulk and grasp the terms and structure |
| 磨く (refine) | Have a hypothesis but do not know the issue | See the field, ask knowledgeable people for facts, look into similar cases |
| 口説く (persuade) | Need material to move a decision maker | Gather and organize material that answers the decision maker's criteria |

Always give a research task a stopping point. Write it as a time limit or as the question to be answered, because research has no end. When a system for daily information gathering is also needed, use the info-gathering skill.

## 5. Look for gaps with タテ・ヨコ・ナナメ

Review the listed tasks from four directions.

| Direction | Question | What it finds |
| --- | --- | --- |
| タテ up | Why, So What | Tasks missing when seen from the purpose one level above the goal |
| タテ down | Who, Where, How | Tasks too coarse, with who, where, or with what left undecided |
| ヨコ | What else | Reusable precedents, templates, past deliverables |
| ナナメ | What if | Smaller approaches or other means. A route that puts out part first to see the reaction instead of building everything |

## 6. Cut with So What? and even out the granularity

Ask of each task "what part of the shape of done does this advance". Cut tasks that cannot answer, or move them to a postpone list.

Bring the remaining tasks to this granularity.

- Start with a verb and write it so that completion is visible. Write 「〇〇の候補を3つ挙げて表にする」, not 「〇〇を調べる」
- Make each 30 minutes to 2 hours. Split anything over 2 hours
- Make the first step something that can be started within 15 minutes. A heavy task at the head delays the start
- Split a task that waits for someone's reply into 「依頼を送る」 and 「返事を受けて〇〇する」

When replying, state that the durations are estimates.

## 7. Return in the fixed format

Return in the following format. Omit the cut items and the points to confirm when there are none.

```text
ゴールの仮説：<一文>
完了の形：<何ができていれば終わりか>（期限：<日付>）
まだできていない理由：<一つ>

| # | タスク | 完了の条件 | 目安 | 担当 | 期限・順番 |
| --- | --- | --- | --- | --- | --- |
| 1 | <動詞で始まるタスク> | <見て分かる条件> | 15分 | 自分 | 今日 |

削ったもの：<一行>
確かめたいこと：<一つ>
```

In environments where tasks go into a task management tool or calendar, hand over this table as is. Follow that environment for destination rules such as category and calendar names.

## Improving accuracy

Use the actual results of finished tasks in the next breakdown. For where to keep them, follow the notes or memory of the environment in use.

- For a task whose actual time differed from the estimate by 2 times or more, leave its type and the reason in one line
- For a task added later, record which question (4 Whys, タテ・ヨコ・ナナメ) could have found it earlier
- For a task you cut but ended up doing, record where the So What? judgment went wrong
