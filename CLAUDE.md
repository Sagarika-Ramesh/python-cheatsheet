# Python cheatsheet

One page, `index.html`, served by GitHub Pages. No build step. All content is the text inside
`<script type="text/plain" id="content">`. The comment above it explains the format: sections,
entries, interview entries (`### !`), `RULE:` lines, code blocks, and pointer, strip and circle diagrams.

## How entries are written
- Sagarika pastes notes from a Python course. Fact check them first and say what is wrong or incomplete.
- Avoid plagiarism. Never reuse anything from the pasted notes: not the example, the def name, the variable names, the values, the heading or the sentences. Use a different def name and scenario for each case, and explain the idea in fresh words. Standard Python terms and error messages are fine.
- If a point is already on the page, do not add it again. Extend the existing entry or leave it.
- Before the first example, show the syntax with placeholder names in a `~~~ syntax` block.
- Sagarika likes the `~~~ frames:` diagram (names on the left, objects on the right). Use it wherever a call, a shared object or a return is easier to see than to read.
- When an object changes over several calls, draw one frames diagram per stage, starting from the beginning. Do not show only the final state.
- Keep it simple and to the point: the core idea, one clear example, a diagram when it helps. No side details.
- Add important interview points the notes miss, under the section they belong to.
- No emojis and no dashes in the writing.
- Keep replies short. Do not open or display the page unless asked.

## Checking
Run `python3 -W ignore tools/check.py index.html` after every change. It runs every example and
compares it with the result shown, and checks pointer, circle and frames diagrams. It must report 0 mismatches.
Strip diagrams are not checked, so check those by hand.

## Where we are
Done: strings, f-strings, numbers, booleans, functions and methods, loops, loop patterns, lists, tuples,
dictionaries, sets, nested data, comprehensions. In progress: functions, under
"Writing functions".
