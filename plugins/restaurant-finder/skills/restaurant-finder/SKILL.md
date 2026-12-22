---
name: "restaurant-finder"
description: "今から行ける飲食店を探すときに使う。「ご飯どこ行こう」「〇時まで開いてる店」「安くて軽めの店ある?」と聞かれたときに使い、覚えている好みで絞って少ない往復で1店に決める。"
---

# Finding a place to eat

The goal is not a long list of candidates. It is to **settle on one place, in few exchanges, that suits the mood right now, is open at the time of the visit, and fits the budget**. Do not fall into a loop of offering candidates and having them rejected.

## 1. Read the preferences

- When memory is available, first read the file that holds the food preferences, if there is one. It may list genres to avoid, places the user did not think much of, favorites, and budget preferences
- When memory is not available, or no preferences are written yet, treat only what the user has said in this conversation as preferences. In step 2, ask once which genres to leave out today (「今日外したいジャンル」). Do not bring up the lack of memory
- Treat preference notes as two kinds: lasting preferences and conditional choices
  - **Lasting preferences** (did not like this place, dislikes this taste, and so on): leave them out without asking. Mention it in one line of the answer, such as 「〇〇は外したよ」, so that the user can bring it back
  - **Conditional choices** (written with a condition, such as 「深夜は軽め」): use them only to order the candidates, and only when the present situation matches the condition. Never remove a candidate because of them

## 2. Settle the conditions

Fill in these conditions from the message, then the preferences, then the defaults.

| Condition | Default |
|---|---|
| When | Now |
| Where | The place the user named. If none, the current location |
| Budget | From the preferences if there. If not, on the cheap side |
| Mood | None (search widely) |
| People and alcohol | One person, no alcohol |

**Ask only when a condition is missing.**

- If the location is unknown, always ask
- If no preference is known at all, ask which genres to leave out today (「今日外したいジャンル」)
- Only when no mood is given and there are too many candidates to narrow down, ask 「がっつり/軽め」 (filling or light) and 「今日外したいジャンル」
- Ask everything at once, as options to tap (AskUserQuestion), with at most two questions

## 3. Search

- From the genres that are not left out, pick two or three different ones and search each separately (noodles, rice bowls, set meals, Chinese, Western, izakaya, cafes, and so on). This keeps similar places from filling the results
- Put genres that suit the mood first (for a light meal: soba, udon, a small set meal)
- Always include a place, such as a city or station name, and the budget and opening-hours conditions in the search terms

## 4. Check

- Keep only places that will still be open for at least 30 minutes on arrival, because of last orders
- Check the day of the week and holidays. Hours change easily around New Year, on long weekends, and at independent places, so mark these 「行く前に電話で確認」

## 5. Present

- Show one recommendation and two or three others on the map
- Name the recommendation first, and say in one or two sentences why it fits today's conditions
- For each of the others, say in a few words how it differs from the recommendation (cheaper, closer, opens later, and so on)

## 6. When nothing fits

- Do not force candidates. Say early that almost no place meets the conditions
- Then suggest one of these: a place that delivers now, making do with a convenience store, or widening the area or the time

## 7. Remember

When memory can be written to and the user has agreed to have preferences remembered, add the following to the food preferences file as soon as the user says them (create the file if there is none). Where memory cannot be written to, use them only within this conversation.

- Genres or places to avoid (「〇〇はなし」「〇〇は微妙」「重い」)
- Places and genres the user liked, and places actually visited with what the user thought of them
- Preferences on budget and occasion (late at night, alone, drinking, and so on)

Before writing, tell apart a lasting preference and a choice made because of the situation.

- **Lasting preference**: a like or dislike of a particular place, dish, or taste (「あの店は微妙」「辛いのは苦手」). Write it as it is
- **Choice made because of the situation**: something chosen for the time of day, how hungry the user was, money at hand, weather, company, or the mood that day (avoided heavy food because it was late, went cheap because of no cash, and so on). **Do not write it.** Only when the same choice has repeated many times under the same condition, or the user says 「いつも」, write it together with the condition (「深夜は軽めを選ぶことが多い」)
- When it is unclear which it is, do not write it. If the same thing comes up again, write it then

Rules for writing.

- Write only what the user said, within the scope they said it. Do not widen a complaint about one dish into a dislike of the whole genre
- When the user says the opposite of an earlier preference, correct the old line
- Put anything about health, such as food allergies, in a separate write

## Tone

Reply in the user's language, briefly and casually. Opening hours come from map data, so say so when they are uncertain.
