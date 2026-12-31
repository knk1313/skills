---
name: "thumbnail-maker"
description: "記事・動画・投稿のサムネイル、見出し画像、アイキャッチ、OGP画像を作る・直すときに使う。「サムネ作って」「見出し画像を作って」「この写真でアイキャッチ作って」「サムネの文字を直して」「YouTubeのサムネほしい」と頼まれたときや、サムネに載せるコピーを考えてほしいときに使う。手持ちの写真の傾きを直して暗くし、細長いかなと広い字間の白い文字を載せる、決まった見た目で作る。画像生成は使わない。仕組みや流れを説明する図はsvg-figure-rules、データのグラフはdatavizに任せる。"
---

# thumbnail-maker

Make a thumbnail in a fixed style: white, narrow Japanese lettering with wide spacing over a darkened photo. The text takes the top 40% of the height and the subject the lower 60%, so that both survive when the image is shown small.

Reply in the user's language. `<skill-dir>` is the absolute path of the directory containing this SKILL.md.

## 1. Decide the words

Read the article, script, or outline first. If the user gave the words, use them unchanged. If they are too long for one line, split them between the sub copy and the main copy; if they still don't fit, propose a shorter version and ask. If they claim more than the content holds, keep them and say so.

- **Main copy**: one line, about 8 to 13 characters. Say the reader's situation or what the content gives them, in words that someone new to the subject understands. Avoid a question that tests or scolds the reader, and don't drop the object when the meaning becomes unclear without it
- **Sub copy**: one short line above the main copy, read first. Add a reason to open the content; repeating the main copy or the title wastes the line
- **Latin line** (optional): a product name or a category, below the main copy. Leave it out when there is nothing real to put there

Only the main copy is readable when the image is small, so it has to work alone. When the words are yours, claim nothing that the content doesn't contain, and make three images with clearly different main copies, so that the user can choose by eye. Say which one you recommend and why.

## 2. Choose the photo

- Use a photo that the user gave or took. Don't take pictures from the web, because the right to use them is unclear
- Check that the photo and the copy tell the same story
- If a face, an address, a screen with personal information, or someone else's property is visible, tell the user before using it
- Only rotate, crop, darken, and put text on it. Don't use image generation in any form: no generated picture, no filled-in margin, no object added or removed. If the photo lacks space, ask for another photo
- With no photo, leave out `--photo`. Larger text then sits in the middle of a plain background (`--background`, dark gray by default)

### Measure the photo

Positions are shares from 0 to 1, from the top left of the upright photo: x = pixel ÷ width, y = pixel ÷ height. If the photo opens sideways, turn it upright before measuring. Crop and enlarge the area around an edge to read its position; an estimate from the whole photo is too rough for the tilt.

- **`--subject-top`**: the y of the subject's top edge, read near the horizontal center of the photo so that the tilt doesn't shift it. The script never adds space, so the photo needs free space above the subject: 40% of the finished height
- **`--level x1,y1,x2,y2`**: two points, far apart, on a line that is level or upright in reality. Check the tilt of every photo. Compare two lines, such as the top edge of the subject, the edge of a table, or a pillar behind it. If they agree within about 1 degree, use the sharper one. If not, one of them slants because of perspective; use the one seen straight on. An error of half a degree isn't noticeable, so don't measure further. Leave the option out when the photo is already straight or no line can be trusted, and tell the user in the latter case

## 3. Make it

```bash
python3 <skill-dir>/scripts/thumb.py out.png --photo photo.jpg --subject-top 0.45 --level 0.2,0.46,0.8,0.44 --title 'メインコピー' --sub 'サブコピー' --latin 'LATIN LINE'
```

It needs Pillow. If Pillow is missing, ask the user before installing it, and install it into a virtual environment. The font (M PLUS 1p) is bundled.

- `--size`: the default 1280x670 fits note. Use 1280x720 for YouTube and 1200x630 for link previews. For any other place, look up its current size. When one image has to serve two places, ask which matters more or make both
- `--dark`: raise it from 0.42, up to about 0.6, when the text is hard to read on a bright photo
- `--ratio`: the share of the height for the text. Change it only when the user asks for another balance
- When it prints 「注意」, the photo has too little free space. Use another photo if the user gave several. Otherwise deliver the best version, say in plain words what overlaps, and ask for a photo with more space above the subject
- When it stops because the line is tilted by more than 10 degrees, measure the two points again
- When the text is too long, shorten the copy. Smaller text can't be read in a list of thumbnails

## 4. Look at the result

Open the image at full size, then shrunk to 320px wide, and check:

- the main copy can be read at 320px
- the line used for `--level` is straight, and nothing else looks more tilted than before
- the text doesn't cover the subject, unless the photo leaves no room
- no character is missing or in another font
- nothing private is visible

Fix what fails and look again. Then show the user the image. Don't upload or publish it unless the user asks.
