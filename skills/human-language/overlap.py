"""Print every run of 3+ words a draft shares with its notes, skipping runs made only of names, numbers and stopwords."""
import re, sys
STOP = set("a an and the of to in on for with at by from is are was were be it its this that we our you your i he she they as so if or but not no".split())
tok = lambda t: re.findall(r"[A-Za-z0-9$']+", t)

def shared(draft, notes):
    d, n = tok(draft), [w.lower() for w in tok(notes)]
    grams = {tuple(n[i:i + 3]) for i in range(len(n) - 2)}
    runs, i = [], 0
    while i < len(d) - 2:
        if tuple(w.lower() for w in d[i:i + 3]) in grams:
            j = i + 3
            while j < len(d) and tuple(w.lower() for w in d[j - 2:j + 1]) in grams:
                j += 1
            run = d[i:j]
            if any(w.lower() not in STOP and not w[0].isupper() and not re.search(r"\d", w) for w in run):
                runs.append(" ".join(run))
            i = j
        else:
            i += 1
    return runs

if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        assert shared("We blocked the international phone numbers today", "intl: international phone numbers blocked") == ["international phone numbers"]
        assert shared("Hi Alex Morgan and the team", "to Alex Morgan and") == []
        print("ok"); sys.exit()
    runs = shared(open(sys.argv[1]).read(), open(sys.argv[2]).read())
    print(len(runs)); print("\n".join(runs))
