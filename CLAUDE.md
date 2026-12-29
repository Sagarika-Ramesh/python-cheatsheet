# Python cheatsheet

One page, `index.html`, served by GitHub Pages. No build step. All content is the text inside
`<script type="text/plain" id="content">`. The comment above it explains the format: sections,
entries, interview entries (`### !`), `RULE:` lines, code blocks, and pointer, strip and circle diagrams.

## How entries are written
- Sagarika pastes notes from a Python course. Fact check them first and say what is wrong or incomplete.
- Never reuse the pasted example. Write a different one for each case.
- If a point is already on the page, do not add it again. Extend the existing entry or leave it.
- Keep it simple and to the point: the core idea, one clear example, a diagram when it helps. No side details.
- Add important interview points the notes miss, under the section they belong to.
- No emojis and no dashes in the writing.
- Keep replies short. Do not open or display the page unless asked.

## Checking
Run `python3 -W ignore tools/check.py index.html` after every change. It runs every example and
compares it with the result shown, and checks pointer and circle diagrams. It must report 0 mismatches.
Strip diagrams are not checked, so check those by hand.

## Where we are
Done: strings, f-strings, numbers, booleans, functions and methods, loops, loop patterns, lists, tuples,
dictionaries, sets, nested data. In progress: comprehensions. Next: functions.
When functions start, add this held entry to that section:

    
    ### ! Never use a list as a default argument
    The default is made once, when the function is defined, so every call shares it.
    ```
    def add_tag(tag, tags=[]):
        tags.append(tag)
        return tags
    add_tag("new")  # ["new"]
    add_tag("sale")  # ["new", "sale"], the first tag is still there
    ```
    Use None and make the list inside.
    ```
    def add_tag(tag, tags=None):
        if tags is None:
            tags = []
        tags.append(tag)
        return tags
    add_tag("new")  # ["new"]
    add_tag("sale")  # ["sale"]
    ```
    ~~~ strip: The second call
    tags=[] : !"new"! | "sale" // shares the old list
    tags=None : _ | *"sale"* // starts fresh
    ~~~
