---
name: schedule-adjustment
description: 日程調整で、カレンダーの空きから候補日時を出し、曜日の誤りをなくして返信の下書きまで作るときに使う。「空いてる日で返信作って」「候補日を出して」「日程調整して」「この中で行ける日を選んで返して」「みんなの空きから合う時間を探して」「決まったから予定に入れて」と言われたとき、日程を聞くメールやメッセージを渡されたときに使う。候補日時がすでに決まっていて文面だけがほしいときは、slack-message-writingかbusiness-email-writingを使う。
---

# schedule-adjustment

Turn "when are you free?" into a reply that can be sent as is. Dates come from calendars and a script, never from mental arithmetic.

Reply in the user's language. Write the draft in the language of the message being answered (Japanese by default).

## 1. Read the request

Take these from the message and the conversation. Ask only if the counterpart cannot be determined.

- Which side offers dates: the user offers candidates, the user picks from the other side's candidates, or several people's availability must be matched
- Period, length, online or in person, reply deadline
- Channel: email or chat

Infer the period, hours, and length from everything given, even when not stated outright: wording such as 「来週中」「年明け」「月内」, the reply deadline, the date something is needed by, dates already proposed, the kind of meeting. Count relative wording from the date the message was sent, not from today, and leave out times already past.

Only for what cannot be inferred, use the default: the next 10 days from tomorrow, weekdays 10:00–18:00, 60 minutes. State what was inferred, from what, and which defaults were used.

## 2. Collect events

List the user's calendars and read **every** one that can hold commitments, not only the primary one. Follow `nextPageToken` until it ends. If a calendar cannot be read, say which.

If no calendar tool is available, ask the user to paste their free or busy times, then continue from step 3.

Sort each event:

| Kind | Examples | Treatment |
| --- | --- | --- |
| Fixed | meetings, classes, reservations, travel | busy |
| Movable | tentative holds, blocks the user set aside for solo work | free only if needed |
| Not a conflict | declined, cancelled, timed events set to show as free (「予定なし」) | ignored by the script |

If the kind is unclear, treat it as fixed. A tentative hold made for this same request is not a conflict.

## 3. Calculate

Save each calendar's result as JSON (`{"events": [{"summary", "start": {"dateTime"}, "end": {"dateTime"}}]}`; the raw calendar output works too) and run:

```bash
python3 scripts/slots.py free --from 2030-01-07 --to 2030-01-11 --hours 10:00-18:00 --minutes 60 \
  --busy a.json --busy b.json --movable c.json --movable-title '<regex>'
```

- `--movable` marks a whole calendar as movable, `--movable-title` marks single events by title
- `--buffer 30` keeps a gap around events. Use it for in-person meetings, and allow for real travel time
- `--weekend` includes Saturdays and Sundays
- To match several people, or to test the other side's candidates, add one `--also name.json` per person or list: `[{"start": "2030-01-07T10:00", "end": "2030-01-07T12:00"}]`

All-day events are printed as notes, even when set to show as free, and do not block time. Decide from their meaning (a holiday or a trip usually rules the day out).

If Python cannot run, calculate by hand and tell the user to check the weekdays.

## 4. Choose what to offer

- Do not aim for a fixed number of slots. Follow the number the other side asked for; otherwise decide from the period, how free the user is, and how easy the list is to answer. Continuous free time can stay one range
- Prefer slots with nothing movable in them. If a movable event has to give way, tell the user which one, outside the draft
- When picking from the other side's candidates, answer with one, plus a second choice if there is one
- When nobody's times match, say so, name the closest slot and who blocks it, and propose the next period
- If someone's availability is partly unknown, do not call the slot confirmed

## 5. Write the draft

Use `slack-message-writing` for chat or `business-email-writing` for email if installed. Otherwise write a short polite message yourself. Put dates in one form throughout: 「〇月〇日（〇）〇:〇〇〜〇:〇〇」.

Never put event titles or reasons for being busy in the draft.

Then check every date in the finished text:

```bash
python3 scripts/slots.py check --base 2030-01-04 draft.txt
```

If the user's own text or the other side's message has a date and weekday that disagree, do not guess which is right. Point it out and ask.

## 6. Return

1. The draft, in a code block
2. Up to three short notes: the inferred period and defaults used, movable events that would give way, anything unconfirmed

Send the message, or add events to a calendar, only when the user asks.

## 7. When the date is settled

If asked to register it, check that the time is still free, then create the event on the calendar where the user keeps meetings, with the meeting URL, contact, and things to bring in the description. Do not invite attendees unless asked, because it sends them a notification. Mention any tentative holds that can now be deleted.
