import json, os, pathlib, random, re, sys
# Real sentences from people's sent mail stay on their own machine, never in this shared skill.
path = pathlib.Path(os.environ.get("HUMAN_LANGUAGE_BANK", "~/.config/human-language/bank.json")).expanduser()
JOBS = "open event cause impact done next pointer ask offer pushback thanks close".split()
SUBS = [(r"https?://\S+|www\.\S+", "<link>"), (r"[$€£]\s?\d[\d,.]*k?", "<amount>"),
        (r"\b\d{1,2}/\d{1,2}(/\d{2,4})?\b", "<date>"), (r"\s*[–—]\s*", " - ")]
# A person's contact details cannot be turned into a placeholder safely, so the sentence goes.
DROP = [r"\S+@\S+\.\w+", r"\+?\d(?:[ ]?\d){7,}"]

def clean(s):
    for pat, rep in SUBS:
        s = re.sub(pat, rep, s)
    s = s.strip()
    if any(re.search(p, s) for p in DROP) or len(re.findall(r"[A-Za-z']+", s)) < 5:
        return None
    return s

def build(pairs, bank=None):
    bank = {j: set((bank or {}).get(j, [])) for j in JOBS}
    for job, s in pairs:
        if job in bank and (s := clean(s)):
            bank[job].add(s)
    return {j: sorted(v) for j, v in bank.items()}

if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["--test"]:
        assert clean("See https://x.com/a for the $5,200 quote due 22/7 — thanks") == "See <link> for the <amount> quote due <date> - thanks"
        assert clean("Call me on 0412 345 678 when you are free") is None
        assert clean("Email bob@acme.com the file today please") is None
        assert clean("Too short here") is None
        assert clean("We were billed for it in 2017-2018 as well") == "We were billed for it in 2017-2018 as well"
        assert build([["ask", "Can you check the March ones please?"], ["bogus", "one two three four five"],
                      ["ask", "Can you check the March ones please?"]]) == {**{j: [] for j in JOBS}, "ask": ["Can you check the March ones please?"]}
        print("ok"); sys.exit()
    if args == ["add"]:
        bank = build(json.load(sys.stdin), json.loads(path.read_text()) if path.exists() else None)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(bank, indent=1))
        path.chmod(0o600)
        print(path, {j: len(v) for j, v in bank.items()})
        sys.exit()
    if not path.exists():
        sys.exit(f"no sentence bank at {path}: skip section 3, or build one with section 8")
    bank = json.loads(path.read_text())
    for s in random.sample(bank.get(args[0], []), min(5, len(bank.get(args[0], [])))):
        print(s)
