# Eyes test (11 auto-scored image questions)

`python3 gen.py` draws the 11 test images and writes `key.json` (answers + how each is scored).
`python3 run.py LABEL http://HOST:PORT/v1/chat/completions` asks the model (set `EYES_MODEL` to the served model name);
`python3 score.py LABEL` prints a score out of 110.

Covers: clean and low-contrast text reading, a table with a sum, a cropped word, a form, a status panel,
a boxes-and-arrows diagram, spotting 3 planted differences, two trick questions (no text, no red circles) and counting.

Our own runs used the same images with our machine names in them; this public copy swaps in neutral names
(same layout, same numbers), so scores line up to within a point or so. Our runs also had two judged items
(a desktop screenshot and a photo) that are left out here; the scores we report are the 110-point auto-scored part only.
