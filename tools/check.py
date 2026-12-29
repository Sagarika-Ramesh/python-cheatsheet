"""Run every example in the cheatsheet and compare it with the result shown."""
import ast, contextlib, io, re, sys, warnings
warnings.simplefilter("ignore")
html = open(sys.argv[1], encoding="utf-8").read()
text = html.split('id="content">', 1)[1].split("</script>", 1)[0]
ns, code, checked, bad, unread = {}, None, 0, 0, []

def literal(s):
    for i in range(len(s), 0, -1):
        try:
            if s[:i].strip().endswith(",") or (isinstance(ast.literal_eval(s[:i].strip()),tuple) and s[0]!="("): continue
            return True, ast.literal_eval(s[:i].strip())
        except Exception:
            pass
    return False, None

def run(lines):
    global checked, bad
    groups = []
    for l in lines:
        if (l.startswith(" ") or l == "}") and groups:
            groups[-1][0] += "\n" + l
        elif not l.startswith("#"):
            src, _, want = l.partition("  # ")
            groups.append([src, want])
    for src, want in groups:
        got = err = None
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                try:
                    got = eval(compile(src, "x", "eval"), ns)
                except SyntaxError:
                    exec(compile(src, "x", "exec"), ns)
                    m = re.match(r"(\w+) = ", src)
                    got = ns.get(m[1]) if m else None
        except Exception as e:
            err = type(e).__name__
        if not want:
            ok = err is None
        elif re.match(r"\w+Error", want):
            ok = err == re.match(r"\w+Error", want)[0]
        elif want.startswith("prints "):
            ok = out.getvalue().strip() == want[7:]
        else:
            found, val = literal(want)
            if not found:
                unread.append((src, want)); continue
            ok = err is None and type(got) is type(val) and got == val
        checked += 1
        if not ok:
            bad += 1
            print("MISMATCH", repr(src), "| shown:", want, "| got:", repr(got), err, out.getvalue())

def check_diagram(lines):
    global checked, bad
    if len(lines) > 2 and re.search(r" : [LBR]+ : ", lines[2]):
        reg = dict(zip("LBR", [set(t.split()) for t in lines[1].split(" , ")]))
        for l in lines[2:]:
            e, on, _ = l.split(" : ")
            checked += 1
            if eval(e, ns) != set().union(*(reg[k] for k in on)): bad += 1; print("VENN MISMATCH", l)
        return
    inner = {m[1]: m[2] for m in (re.match(r"@(\w+) : (.+)", l) for l in lines) if m}
    seen, refs = [], {}
    for l in lines:
        m = re.match(r"([^@].*?) (->|=>) (.+)", l)
        if not m: continue
        objs = [ns[n] for n in m[1].split(", ") if n in ns]
        ok = bool(objs) and all(o is objs[0] for o in objs) and not any(o is objs[0] for o in seen)
        seen.append(objs[0])
        if m[2] == "=>" and m[3][0] == "@": ok = ok and refs.get(m[3]) is objs[0]
        elif m[2] == "=>": ok = ok and objs[0] == ast.literal_eval(m[3])
        else:
            cells = m[3].split(" | "); ok = ok and len(cells) == len(objs[0])
            for c, v in zip(cells, objs[0]):
                if c[0] == "@":
                    ok = ok and refs.setdefault(c, v) is v and (v == ast.literal_eval("{" + inner[c[1:]].replace(" | ", ", ") + "}") if isinstance(v, dict) else list(v) == [ast.literal_eval(x) for x in inner[c[1:]].split(" | ")])
                else: ok = ok and v == ast.literal_eval(c)
        checked += 1
        if not ok: bad += 1; print("DIAGRAM MISMATCH", l)
    if len({id(v) for v in refs.values()}) != len(refs): bad += 1; print("DIAGRAM refs wrong", lines)

dia = None
for l in text.split("\n"):
    if dia is not None:
        if l == "~~~": check_diagram(dia); dia = None
        else: dia.append(l)
    elif l.startswith("~~~ "): dia = []
    elif l == "```":
        if code is None: code = []
        else: run(code); code = None
    elif code is not None: code.append(l)
    elif l.startswith("## "): ns = {}
print(f"checked {checked}, mismatches {bad}, not checkable {unread}")
