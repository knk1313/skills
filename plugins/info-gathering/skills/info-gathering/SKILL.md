---
name: "info-gathering"
description: "ある業界や分野の知識を、日々の習慣として集め続けるときに使う。「〇〇業界をキャッチアップしたい」「〇〇の情報収集の仕組みを作って」「毎日何を読めばいい？」「集めた記事から何が言える？」「今週のインプットを振り返って」と頼まれたときに使う。調べる目的を「浴びる・磨く・口説く」のどれかに決め、読む先をキーワード・メディア・キュレーターの3軸で組み、読んだ情報をSo What?とタテ・ヨコ・ナナメで次の問いに変える。一つの問いを調べてレポートにする依頼はresearch-reportを、一言で答えられる質問はquick-researchを使う。"
---

# info-gathering

A skill that turns information gathering from searching on a whim into a system that runs every day. Its approach is based on 田中志氏's presentation 「新規事業を加速させるリサーチ術」 (2020, <https://speakerdeck.com/nozomi/research-tips-for-new-biz-creation>).

Reply in the language the user writes in.

Research in itself creates no value. It has value only when the gathered information turns into the next decision or question. So this skill decides where to stop and what to write down after reading, more than how much to read.

## Which skill to use

| Request | Skill |
| --- | --- |
| Build a system to keep gathering knowledge of a field daily. Look back on what was gathered | info-gathering |
| Research one question and produce a report with sources | research-report |
| Answer a light question that needs only a short answer | quick-research |

## Overall flow

1. Set the purpose to one of 「浴びる・磨く・口説く」 (immerse, refine, persuade)
2. Set up reading sources on 3 axes (first time only)
3. Build a foundation by bulk reading (first time only, when the purpose is 浴びる)
4. Turn what you read into questions, every day
5. Review once a week and swap reading sources
6. In the 磨く stage, get facts away from the desk

If the request is 「仕組みを作って」, do 1 to 3 and return it as a catch-up plan. For 「今日の分を見て」 or 「集めた記事から何が言える？」, do 4. For 「振り返って」, do 5.

## 1. Set the purpose

Even in the same field, how you gather differs with whether you have a hypothesis. Form a hypothesis from the words of the request and the person's situation, and pick one row of the table below. Write the chosen purpose in one sentence at the top of the plan.

| Purpose | State | How to gather | Stopping point |
| --- | --- | --- | --- |
| 浴びる | No hypothesis. No feel for the field | Read widely and fast to grasp the industry's terms and structure | Can explain the main companies, commercial flow, and recent changes without looking at anything |
| 磨く | Have a hypothesis but do not know the real issue | Get facts from the field and people, structure the hypothesis, and narrow to one issue | Can say 「何が分かれば決められるか」 (what we need to know to decide) in one sentence |
| 口説く | Need material to move a decision maker | Pin down the decision criteria first and gather only material that answers them | Can answer all of the decision maker's criteria with evidence |

When in doubt, start with 浴びる. Gathering in the 磨く or 口説く way without a hypothesis digs deep into a narrow spot and misreads the whole. Hand a question that has reached 口説く to research-report to write up.

If you fail to persuade, go back to 浴びる or 磨く. This back and forth is not failure but the normal way of progressing.

## 2. Set up reading sources on 3 axes

Register reading sources on the following 3 axes. Keeping the axes separate means information still comes in from another axis when one dries up.

| Axis | Examples | How to register |
| --- | --- | --- |
| Keywords | Industry names, technology names, competitor names, your own company and product names | Google Alerts, saved searches on social media |
| Media | Trade magazines, specialist magazines, academic journals, overseas industry media | RSS, newsletters |
| Curators | Individuals, researchers, and investors who often cover the field | Social media lists, newsletters |

Keep two kinds of media with different roles. National newspapers and general news are 「共通言語のメディア」 (common language media) that everyone reads. Read them to align the premises of conversation, but they alone will not set you apart. Trade magazines, specialist magazines, and posts from people in the field are 「考えるためのメディア」 (media for thinking) read only by people in that field. Material for hypotheses comes from these.

Include at least one overseas source. In some fields, searching in English yields more cases and discussion. Read English articles in volume using translation such as DeepL.

Also include ego searches for your own company and product names. How you look from outside is the closest real-world data.

In the plan, write 3 to 5 concrete sources for each axis. When looking for sources, first search for good ways of searching itself (examples: `〇〇業界 情報収集 おすすめ`, `〇〇 newsletter`). Changing how you search changes the amount you find in the same time.

Write only source URLs that you have confirmed exist. Mark any you could not confirm with 「未確認」 (unconfirmed).

## 3. Build a foundation by bulk reading

When the purpose is 浴びる, first read in bulk over a short period. Reading all at once grasps the structure of a field faster than reading a little each day. The guideline the deck gives is 10 books in 2 days, a year of a trade magazine in 1 day, and 100 specialist articles.

When reading, read tables of contents and headings first, and skim only unfamiliar words and recurring topics. Do not read the whole text in order from the start.

You may reduce the volume to fit the time the person has. In the plan, write what to read, how much, and over how many days.

## 4. Turn what you read into questions

Piling up summaries of articles adds knowledge but cannot be used for decisions. For each day's information, write down the following in order.

1. Write the So What?. In one sentence, write what this information changes in your hypothesis or judgment. Discard information that changes nothing
2. Produce next questions in the four directions of タテ・ヨコ・ナナメ (vertical, horizontal, diagonal)
3. Keep only one of those questions as the next thing to look into

| Direction | Question | Example |
| --- | --- | --- |
| タテ up | Why, So What | Why did it happen. What changes in the industry structure |
| タテ down | Who, Where, How | Who does it, where, and how. Concrete cases and numbers |
| ヨコ | What else | Is something similar happening in other industries or countries |
| ナナメ | What if | How does it look from the opposite side, from 10 years ahead, or if regulations change |

Write it down in this form.

```text
## 2026-12-03 のインプット
- 記事：<題>（<発行元>、<日付>）<URL>
  - So What：<一文>
  - 次の問い：<一つ>
今日の一言：<今日の情報から言えることを一文で>
```

If several articles point in the same direction, it may be a sign of social change. Note it separately as a sign and check it in the weekly review.

## 5. Review once a week

Line up the week's 「今日の一言」 and write in one sentence whether your hypothesis changed. Then decide these three things.

- Drop any source that never led to a So What? during the week, and add one replacement
- Decide whether to advance the purpose (浴びる to 磨く, 磨く to 口説く)
- Once you advance to 磨く, schedule one activity to get facts away from the desk

## 6. In the 磨く stage, get facts away from the desk

In the stage of refining a hypothesis, facts taken from the field and from people work better than searching. Schedule whichever of these four you can.

| Method | Content |
| --- | --- |
| Field observation | Go and see where it is used: stores, factories, how users use social media, and so on |
| Sounding out experts | Ask for facts, not opinions. Ideally hear why it has not yet spread (Not Yet) |
| Asking people outside your workplace | The further their culture and context, the more they re-ask 「そもそも」 (the basic premises) |
| Digging into similar businesses | Assume someone in the world is thinking the same thing and look for them. Read what they put forward and what they take care over |

When asked for expert or interview questions, write 5 to 8. Do not ask 「どう思いますか」. Ask with numbers, behavior, and hypotheticals (examples: 「月に何件ありますか」「最後にそれをしたのはいつですか」「半額なら切り替えますか」).

## Cautions

- Research does not guarantee success. It only lowers the probability of fatal failure
- Collecting only successful cases leads to misjudgment through the bias of seeing only survivors (survivorship bias). Also look for at least one case that failed or withdrew
- Whether to set up a periodic run such as a morning delivery follows the scheduling features of the environment in use. This skill covers only deciding the reading sources and how to write things down
