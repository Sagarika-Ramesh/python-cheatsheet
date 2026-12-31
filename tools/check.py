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

last = {}  # function name -> (its names at the end of the last call, what it returned)

def trace(frame, event, arg):
    if frame.f_code.co_filename != "x": return None
    if event == "return": last[frame.f_code.co_name] = (dict(frame.f_locals), arg)
    return trace

def check_frames(lines):
    global checked, bad
    objs = {m[1]: (m[2], m[3]) for m in (re.match(r"@(\w+) = (\w+) (.+)", l) for l in lines) if m}
    refs, names = {}, None
    def same(v, kind, text):
        if type(v).__name__ != kind: return False
        if kind == "function":
            args = v.__code__.co_varnames[:v.__code__.co_argcount]
            return f"{v.__name__}({', '.join(args)})" == re.sub(r"=[^,)]+", "", text)
        if text == "empty": return len(v) == 0
        cells = text.split(" | ")
        if kind in ("dict", "set"): return v == ast.literal_eval("{" + ", ".join(cells) + "}")
        return list(v) == [ast.literal_eval(x) for x in cells]
    for l in lines:
        if l.startswith("@"): continue
        checked += 1
        if l.startswith("["):
            f = l[1:-1].split(",")[0]
            g = ns.get(f[12:]) if f.startswith("defaults of ") else None
            names = ns if f == "Global" else dict(zip(g.__code__.co_varnames[:g.__code__.co_argcount][::-1], g.__defaults__[::-1])) if g else {**last[f][0], "returns": last[f][1]} if f in last else {}
            ok = bool(names)
        else:
            n, t = l.split(" : ", 1)
            ok = n in names
            if ok and t[0] == "@": ok = refs.setdefault(t[1:], names[n]) is names[n] and same(names[n], *objs[t[1:]])
            elif ok: ok = type(names[n]) is type(ast.literal_eval(t)) and names[n] == ast.literal_eval(t)
        if not ok: bad += 1; print("FRAMES MISMATCH", l)
    if set(refs) != set(objs) or len({id(v) for v in refs.values()}) != len(refs): bad += 1; print("FRAMES refs wrong", lines)

def run(lines):
    global checked, bad
    groups = []
    for l in lines:
        if groups and (l.startswith(" ") or l == "}" or groups[-1][0].count('"""') % 2 or groups[-1][0].split("\n")[-1].startswith("@")):
            groups[-1][0] += "\n" + l
        elif not l.startswith("#"):
            src, _, want = l.partition("  # ")
            groups.append([src, want])
    for src, want in groups:
        got = err = None
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                sys.settrace(trace)
                try:
                    got = eval(compile(src, "x", "eval"), ns)
                except SyntaxError:
                    exec(compile(src, "x", "exec"), ns)
                    m = re.match(r"(\w+) = ", src)
                    got = ns.get(m[1]) if m else None
        except Exception as e:
            err = type(e).__name__
        finally:
            sys.settrace(None)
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
        if l == "~~~": (check_frames if fr else check_diagram)(dia); dia = None
        else: dia.append(l)
    elif l.startswith("~~~ "): dia = []; fr = l.startswith("~~~ frames: ")
    elif l == "```":
        if code is None: code = []
        else: run(code); code = None
    elif code is not None: code.append(l)
    elif l.startswith("## "): ns = {}; last.clear()
print(f"checked {checked}, mismatches {bad}, not checkable {unread}")
