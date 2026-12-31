---
name: "thumbnail-maker"
description: "記事・動画・投稿のサムネイル、見出し画像、アイキャッチ、OGP画像を作る・直すときに使う。「サムネ作って」「見出し画像を作って」「この写真でアイキャッチ作って」「サムネの文字を直して」「YouTubeのサムネほしい」と頼まれたときや、サムネに載せるコピーを考えてほしいときに使う。暗くした写真の上に、細長いかなと広い字間の白い文字を載せる、決まった見た目で1枚作る。仕組みや流れを説明する図はsvg-figure-rules、データのグラフはdatavizに任せる。"
---

# thumbnail-maker

Make one thumbnail in a fixed style: white, narrow Japanese lettering with wide spacing over a darkened photo. The text takes the top 40% of the height and the subject the lower 60%, so that both survive when the image is shown small.

Reply in the user's language. `<skill-dir>` is the absolute path of the directory containing this SKILL.md.

## 1. Decide the words

Read the article, script, or outline first. If the user gave the words, use them unchanged. If they are too long for one line, split them between the sub copy and the main copy; if they still don't fit, propose a shorter version and ask. If they claim more than the content holds, keep them and say so.

- **Main copy**: one line, about 8 to 13 characters. Put the reader's situation or question in words that someone new to the subject understands
- **Sub copy**: one short line above the main copy, read first. Add a reason to open the content; repeating the main copy or the title wastes the line
- **Latin line** (optional): a product name or a category, below the main copy. Leave it out when there is nothing real to put there

Only the main copy is readable when the image is small, so it has to work alone. When the words are yours, claim nothing that the content doesn't contain, and also give the user two other options for the main copy as text.

## 2. Choose the photo

- Use a photo that the user gave or took. Don't take pictures from the web, because the right to use them is unclear
- Look at it. Estimate the top edge of the subject as a share of the photo's height from the top; this is `--subject-top`. The script only crops, so the photo needs free space above the subject: 40% of the finished height
- If a face, an address, a screen with personal information, or someone else's property is visible, tell the user before using it
- Only crop, darken, and put text on it. Don't alter what the photo shows
- With no photo, leave out `--photo`. Larger text then sits in the middle of a plain background (`--background`, dark gray by default)

## 3. Make it

```bash
python3 <skill-dir>/scripts/thumb.py out.png --photo photo.jpg --subject-top 0.45 --title 'メインコピー' --sub 'サブコピー' --latin 'LATIN LINE'
```

It needs Pillow. If Pillow is missing, ask the user before installing it, and install it into a virtual environment. The font (M PLUS 1p) is bundled.

- `--size`: the default 1280x670 fits note. Use 1280x720 for YouTube and 1200x630 for link previews. For any other place, look up its current size. When one image has to serve two places, ask which matters more or make both
- `--dark`: raise it from 0.42, up to about 0.6, when the text is hard to read on a bright photo
- `--ratio`: the share of the height for the text. Change it only when the user asks for another balance
- When it prints 「注意」, the photo has too little free space. Use another photo if the user gave several. Otherwise deliver the best version, say in plain words what overlaps, and ask for a photo with more space above the subject
- When the text is too long, shorten the copy. Smaller text can't be read in a list of thumbnails

## 4. Look at the result

Open the image at full size, then shrunk to 320px wide, and check:

- the main copy can be read at 320px
- the text doesn't cover the subject, unless the photo leaves no room
- no character is missing or in another font
- nothing private is visible

Fix what fails and look again. Then show the user the image. Don't upload or publish it unless the user asks.
