---
name: "note-thumbnail-maker"
description: "note記事のサムネイル（見出し画像、アイキャッチ）を作る・直すときに使う。「noteのサムネ作って」「見出し画像を作って」「この写真でアイキャッチ作って」「サムネの文字を直して」と頼まれたときや、サムネに載せるコピーを考えてほしいときに使う。手持ちの写真の傾きを直して切り抜き、細長いかなと広い字間の白い文字を載せる、決まった見た目で作る。画像生成は使わない。仕組みや流れを説明する図はsvg-figure-rules、データのグラフはdatavizに任せる。"
---

# note-thumbnail-maker

Make the thumbnail of a note article in a fixed style: white, narrow Japanese lettering with wide spacing over a photo. The text takes 40% of the height and the subject 60%, so that both survive when the image is shown small. The text may be at the top or the bottom.

Reply in the user's language. `<skill-dir>` is the absolute path of the directory containing this SKILL.md.

## 1. Decide the words

Read the article, script, or outline first. If the user gave the words, use them unchanged. If they are too long for one line, split them between the sub copy and the main copy; if they still don't fit, propose a shorter version and ask. If they claim more than the content holds, keep them and say so.

- **Main copy**: one line, about 8 to 13 characters. Say the reader's situation or what the content gives them, in words that someone new to the subject understands. Avoid a question that tests or scolds the reader, and don't drop the object when the meaning becomes unclear without it
- **Sub copy** (optional): one short line above the main copy, read first. Add a reason to open the content; repeating the main copy or the title wastes the line
- **Latin line** (optional): a product name or a category, below the main copy. Leave it out when there is nothing real to put there

Only the main copy is readable when the image is small, so it has to work alone. When the words are yours, claim nothing that the content doesn't contain, and make three images with clearly different main copies, so that the user can choose by eye. Say which one you recommend and why.

## 2. Choose the photo

- Use a photo that the user gave or took. Don't take pictures from the web, because the right to use them is unclear
- Check that the photo and the copy tell the same story
- If a face, an address, a screen with personal information, or someone else's property is visible, tell the user before using it
- Straighten it, crop it, and put text on it; do nothing else to it, tone and colors included. Don't use image generation in any form: no generated picture, no filled-in margin, no object added or removed. If the photo lacks space, ask for another photo
- With no photo, leave out `--photo`. Larger text then sits in the middle of a plain background (`--background`, gray by default)

### Measure the photo

Positions are shares from 0 to 1, from the top left of the upright photo: x = pixel ÷ width, y = pixel ÷ height. If the photo opens sideways, turn it upright before measuring. Crop and enlarge the area around an edge to read its position; an estimate from the whole photo is too rough for the tilt.

- **`--text-at top|bottom`**: put the text on the side where the photo has more free space. The script never adds space, so that side needs 40% of the finished height
- **`--subject-edge`**: the y of the subject's edge that faces the text: its top edge for `top`, its bottom edge for `bottom`. Measure it in the original photo near its horizontal center
- **`--upright x1,y1,x2,y2`**: two points, far apart, on an edge that is vertical in reality: a corner of a wall, a pillar, a door, a window frame. Check every photo for tilt, and repeat the option once per edge

Which edges to use:

- Never judge by a horizontal edge, such as the top of an object or the edge of a table. Seen at an angle, a level edge looks slanted, and leveling it over-rotates the photo
- Avoid cloth, plants, people, things that bend, and things that may lean in reality. Prefer edges of the building or large furniture over edges of the subject, which may stand at an angle
- Give two or more edges when the photo has them, on the left and the right, at least 25% of the width apart. The script then also corrects edges that converge because the camera looked up or down. With one edge it only rotates, so choose one near the center
- If all good edges are on one side, also make a version with a single edge, and keep the one where an edge on the other side looks more upright
- For a blurred edge, read the same side of the blur at both points
- Tilt may change steadily from left to right. Drop an edge that doesn't follow that change. An error of half a degree isn't noticeable, so don't measure further
- If the edges are already vertical, or the photo is tilted on purpose, leave the option out. If no vertical edge is visible, don't force a correction; ask the user whether the photo looks tilted

## 3. Make it

```bash
python3 <skill-dir>/scripts/thumb.py out.png --photo photo.jpg --text-at top --subject-edge 0.45 --upright 0.08,0.05,0.09,0.9 --upright 0.93,0.1,0.92,0.8 --title '記事の題' --sub '題を補う一言' --latin 'CATEGORY'
```

It needs Pillow. If Pillow is missing, ask the user before installing it, and install it into a virtual environment. The font (M PLUS 1p) is bundled.

- `--size`: the default 1280x670 fits note. Change it only when the user wants the image for another place too, after looking up that place's current size
- The script puts a soft shadow around the letters only. If they are still hard to read, put the text on the other side, change the crop with `--subject-edge` so that a plainer area lies behind the text, or ask for another photo
- `--ratio`: the share of the height for the text. Change it only when the user asks for another balance
- When it prints 「注意」, the photo has too little free space. Use another photo if the user gave several. Otherwise deliver the best version, say in plain words what overlaps, and ask for a photo with more space above or below the subject
- When it stops because an edge leans more than 10 degrees, that edge isn't vertical in reality or was measured wrong. Choose again
- When the text is too long, shorten the copy. Smaller text can't be read in a list of thumbnails

## 4. Look at the result

Open the image at full size, then shrunk to 320px wide, and check:

- the main copy can be read at 320px
- after a tilt correction, a vertical edge that you did not measure is upright too
- the text doesn't cover the subject, unless the photo leaves no room
- no character is missing or in another font
- nothing private is visible

Fix what fails and look again. Then show the user the image. Don't upload or publish it unless the user asks.
