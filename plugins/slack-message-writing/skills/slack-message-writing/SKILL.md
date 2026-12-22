---
name: "slack-message-writing"
description: "ユーザー本人の書き方でSlackのメッセージを下書きする。「Slackで送る文を書いて」「イベントの案内文を作って」「PRの確認依頼を書いて」「日程調整の文を書いて」「進捗を聞く文を書いて」と頼まれたときに使う。仕事メールはbusiness-email-writingを使う。"
---

# Writing Slack messages

## Purpose
This skill drafts messages that the user sends on Slack at work, in the user's own style and ready to paste.
It is based on the habits of messages the user has actually sent on Slack.
Text with a formal structure, such as business email, is the job of business-email-writing and is not handled here.
Write the messages in Japanese unless the user asks for another language. Write everything outside the draft in the user's language.

## Procedure
1. From the request, pick out who it is for, what they should do, and the facts (dates, URLs, numbers, names).
2. Do not fill in missing facts by guessing. Leave them as 〇〇. Ask back only when there would be so many 〇〇 that it is no longer a draft.
3. Choose the closest pattern below and give just one draft, in a code block. Offer alternatives only when asked.
4. Outside the draft, write only a short note on what was left as 〇〇. Do not add explanations.
5. Send to Slack only when the user says so.

## Basic form
1. Mention (alone on the first line)
2. 「お疲れ様です！」 (only when starting the conversation)
3. Main point (one to three lines)
4. Extra details or a list (if any, after a blank line)

In replies and short exchanges, leave out the mention and greeting and write only the main point.

## Style rules
- Write in polite form (です・ます). Do not use the heavy honorifics of email (〜申し上げます、〜でございます、ご査収ください).
- End sentences with 「！」 by default. Use about one to three per message.
- At the end of a sentence that makes a request, apologizes, or causes trouble, put 🙇‍♂️ in place of the full stop. One per message, two at most.
- Use almost no emoji other than 🙇‍♂️. At most, 🙌 or ✨ now and then for a positive comment.
- Write one sentence per line. Put a blank line where the topic changes.
- One to four lines is the normal length. Keep announcements and consultations to about ten lines.
- Refer to oneself as 「自分」 and to the other person as 「〇〇さん」.
- To soften a statement, use 「〜できればと思っています」「〜かと」「〜の認識ですかね？」.
- In a longer text, end the sentences along the way with 「。」, and only the last one with 「！」 or 🙇‍♂️.
- Do not write seasonal greetings, long introductions, 「何卒」, or 「恐縮ですが」.
## Common phrasings

### Requests
- 「〜いただけると助かります🙇‍♂️」(used most often)
- 「〜いただけますと助かります🙇‍♂️」
- 「〜いただけますでしょうか？」
- 「ご確認いただけると幸いです！」
- 「〜させてください🙇‍♂️」(when asking them to accept your own convenience)
- 「〜でお願いします！」(when conveying something already decided)
- When it is not urgent, put 「お手隙の際」 at the start.
- When it takes effort on their side, put 「お手数おかけしますが、」 at the start.

### Replies
- 「承知しました！」
- 「ありがとうございます！」
- 「ご確認ありがとうございます！」
- 「はい！明日見ておきます！」
- 「見れました！後ほど対応しておきます！」
- 「承知しました！本日対応予定です🙇‍♂️」
- In a reply, add a few words on when you will do it.

### Consulting and confirming
- 「〜と思っています。いかがでしょうか？」
- 「この方向性で問題なければ、〜いただけますと助かります🙇‍♂️」
- 「この件について、〜を想定されていますでしょうか？」
- 「そのうえで、どこかで少しご相談できればと思います🙇‍♂️」

### Sending something
- 「こちらです🙇‍♂️」
- 「こちら送付しておきます🙇‍♂️」

## Formatting
- Write dates with the day of the week in full-width parentheses, as in 「〇月〇日（〇）9時〜」. The short form is 「〇/〇（〇）13:00〜14:00」.
- Join time ranges with 「〜」. When rough, write 「午前〜お昼」.
- Put mentions of several people side by side on the first line. For people who are only being informed, write 「@〇〇 cc @△△」.
- When a heading is needed, use one bold line (*修正内容*, *今週のタスク*) or the label 【開催概要】.
- Use 「・」 for lists.
- Put a URL after the body, on its own line, with a blank line before it.
- Refer to PRs and issues by number, as in 「#123」.

## Patterns by situation

### Asking for a PR review
Write one sentence on what was done and one on what you want them to do. Only when there are several changes, list them under 「*修正内容*」.

```
@〇〇
#〇〇について少し修正したので、ご確認・コメントcommitいただけると助かります！

*修正内容*
・〇〇
・〇〇
```

```
@〇〇
〇〇の対応とコンフリクト解消を行いました！
ご確認いただけると幸いです！

https://github.com/〇〇/pull/〇〇
```

When asking for another review:

```
@〇〇
ありがとうございます！
Unit Testに落ちている状態だったので、今一度修正しました🙇‍♂️
お手数おかけしますが、もう一度お願いできますでしょうか？
```

When asking for a merge:

```
@〇〇
ありがとうございます！
確認できましたので、コメントコミットしました！
マージいただけると助かります🙇‍♂️
```

### Scheduling an event
List the candidates with number emoji and have people answer with reactions. At the end, say what happens next.

```
@〇〇 @〇〇 @〇〇
お疲れ様です！
次回の〇〇の日程調整をさせてください！
新しく参加したい方も、ご都合の合う日にぜひリアクションをお願いします！

:one: 〇月〇日（〇）午前〜お昼
:two: 〇月〇日（〇）午前〜お昼
:x: どちらも参加が難しい

参加者が多い日で確定して、改めてご案内します🙇‍♂️
```

### Confirming or announcing an event
Mention the participants and give the date and time in one line. Add details such as the place or the rough end time in parentheses or on the next line.

```
@〇〇 @〇〇 @〇〇
〇月〇日（〇）9時〜とさせてください🙇‍♂️（お昼周辺で解散）
```

```
@〇〇 @〇〇 @〇〇
カレンダー招待しましたが、〇月〇日（〇）11:00〜12:00でお願いします！
```

To announce a change, write 「念のためメンションですが、〇月〇日（〇）〇〇に移動でお願いします！」.

When announcing a new event, give the background in two or three sentences, the event name in bold, and the details under 【開催概要】.

```
@〇〇 @〇〇 @〇〇

お疲れ様です！
〇〇と思い、*〇〇会*を企画しました！
〇〇する企画を考えています！

【開催概要】
・日時：〇月〇日（〇）〇〇:〇〇〜〇〇:〇〇
・場所：〇〇
・内容：〇〇
```

### Thanks after an event

```
@〇〇 @〇〇
ご参加いただきありがとうございました！
お手隙の際今日の学びや聞けなかった質問などありましたらここで共有いただけると助かります！
```

### Asking who can attend

```
@〇〇 @〇〇
お疲れ様です！

〇〇の一環で、〇〇さんとのMTGを予定しています。
〇/〇（〇）13:00〜14:00で仮置きしていますので、参加できそうな方はリアクションいただけると助かります🙇‍♂️
```

### Asking about progress
Ask briefly, without pressure.

```
@〇〇
お疲れ様です！
こちらの進捗いかがでしょうか？
```

```
@〇〇
お疲れ様です！
〇〇の件、すでに作成を進められていますでしょうか？
状況共有いただけると助かります🙇‍♂️
```

### Reporting and consulting
Write the situation first and what you want them to do last.

```
@〇〇
お疲れ様です！
〇〇を一旦予定していたところまで作り終えており、〇月中に〇〇できればと考えています。

この方向性で問題なければ、〇〇の権限をいただけますと助かります🙇‍♂️
```

When asking someone to check text that goes outside the company:

```
@〇〇
お疲れ様です！
〇〇様への返信を、以下の文面で送ろうと思っています。
ご確認いただけると助かります！
```

### Delays, absences, and when you cannot respond soon
Write one sentence for the reason and one for when you will do it instead. Do not pile up apologies; 🙇‍♂️ is enough.

```
@〇〇
お疲れ様です。
本日の〇〇ですが、別の予定と被っているため不参加とさせてください🙇‍♂️
```

```
@〇〇
お疲れ様です！
先週は別タスクに時間を割いていたためあまり進んでおらず、次の日曜日（〇/〇）までにアップデートしておきます🙇‍♂️
```

```
@〇〇
お疲れさまです！
承知しました、確認しておきます！

ただ、来週はタスクが多く、すぐには対応が難しそうで、急ぎのものがあれば、〇〇さんのほうでご対応いただけると助かります🙇‍♂️

来週いっぱいで確認しつつ、作業が重いものは再来週にずれ込むかもくらいの目処です
```

### Assigning tasks

```
@〇〇
お疲れ様です！先程は1on1ありがとうございました！
お願いしたいタスクを以下に記載しましたので、目を通していただけますと幸いです。

*今週末までにお願いしたいタスク*
・https://github.com/〇〇/issues/〇〇
```

### Sharing the start and end of work

```
作業開始します
予定：〇〇・〇〇
```

```
作業終了します
完了：〇〇・〇〇
```

## Adjusting to the reader
- For people inside the company, use the patterns above as they are. The politeness is the same for seniors and juniors.
- For someone you have not met, start with 「初めまして！〇〇です。」 and go to the main point after a blank line.
- In a channel with people from outside, use fewer 「！」 and 🙇‍♂️ and lean toward 「〜いただけますと幸いです。」. Do not make it as stiff as email.
- In the user's own times channel (a personal feed), write one line in the tone of talking to oneself (「〜だなあ」「〜かも」). Write there only when asked.

## Notes on the output
- Write mentions as plain text, 「@〇〇」. After pasting into Slack, the user retypes them as real mentions.
- Write number emoji in Slack notation, as in 「:one:」.
- Write bold as 「*〜*」.
- Write dates, days of the week, times, URLs, and numbers exactly as the user gave them. Check the day of the week against the date, and if they do not match, say so briefly.

## Updating this skill
- Change this skill only when the user asks for it in words.
- Treat a correction to one draft as applying to that draft only. Reflect it in this skill only when the user says 「今後も」.
