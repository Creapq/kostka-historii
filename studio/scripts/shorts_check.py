"""Sprawdza polski Short wg studio/lab/zasady-shorts.md: script.txt (haczyk, tempo, finał, morał, CTA, klisze,
zasiane szczegóły) i youtube.json (tytuł, opis, hashtagi, informacja o AI, zgodność tytułu z początkiem, samodzielność) oraz powtarzalność wobec innych projektów.
użycie: python scripts/shorts_check.py projects/<nazwa> [--strict]
--strict: kod wyjścia 1, gdy coś jest „DO POPRAWY”. Wyniki „info” to podpowiedzi, nie błędy."""
import sys, os, re, json, glob

args = [a for a in sys.argv[1:] if not a.startswith("--")]
strict = "--strict" in sys.argv
if not args: sys.exit(__doc__)
proj = os.path.abspath(args[0]); name = os.path.basename(proj.rstrip("/"))
projects_dir = os.path.dirname(proj)

def words(t): return re.findall(r"[0-9A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż'-]+", t)
def sents(t): return [s.strip() for s in re.split(r"(?<=[.!?…])[”\"]?\s+", t.replace("\n", " ")) if words(s)]

issues, infos = [], []
def row(ok, label, value, hint=""):
    print(f"  {'ok         ' if ok else 'DO POPRAWY '} {label:38s} {value}{('   <- ' + hint) if hint and not ok else ''}")
    if not ok: issues.append(label)
def info(label, value): print(f"  info        {label:38s} {value}")

REF_RE = r"(w poprzedni\w* (filmi\w*|odcink\w*|części)|w ostatni\w* (filmi\w*|odcink\w*)|w następn\w* (filmi\w*|odcink\w*|części)|poprzedni\w* (film|odcinek|część)|część (druga|trzecia|\d+)|\bcz\. ?\d+|\bodc\w*\.? ?\d+|\bodcin\w*\b|\bpart ?\d+|jak (już )?(mówiłem|mówiłam|wspominałem|wspominałam)|pamiętacie (mnie|go|ją|skałę|\w+ z)|ciąg dalszy|#\d+\b)"
STEM = lambda w: w.lower()[:6]
STOP = set("który która które przez potem tylko zawsze wszyscy wszystko jeszcze nawet kiedy właśnie trzeba bardzo nigdy".split())

script_path = os.path.join(proj, "script.txt")
if os.path.exists(script_path):
    text = open(script_path, encoding="utf-8").read().strip()
    low = text.lower(); S = sents(text); L = [len(words(s)) for s in S]; W = words(text)
    print(f"skrypt: {script_path}")
    print(f"  {len(W)} słów, {len(S)} zdań, ok. {len(W) / 2.4:.0f} s przy 144 słowach/min")
    row(120 <= len(W) <= 340, "długość (120–340 słów)", len(W), "cel 60–150 s; tnij zdania, bez których nic się nie zmienia")
    row(L[0] <= 16, "pierwsze zdanie krótkie (≤ 16 słów)", f"{L[0]}: {S[0][:70]}")
    row(not re.match(r"(cześć|hej|siema|witaj|dzień dobry|dawno temu|pewnego razu|kiedyś dawno|w dzisiejszym (filmie|odcinku)|dzisiaj (opowiem|pokażę)|zanim zaczniemy)", low),
        "bez powitania / „dawno temu” na starcie", S[0][:40])
    open3 = " ".join(S[:3]).lower()
    ask = re.findall(r"(subskryb\w*|łapk\w*|polub\w*|obserwuj\w*|zostaw komentarz)", open3)
    row(not ask, "początek bez próśb o suby / o kanale", ask or "brak", "pierwsze sekundy dowożą obietnicę tytułu")
    info("haczyk = zasada świata?", "tak" if re.match(r"(w (tym|moim|naszym) (mieście|świecie|miasteczku|kraju|domu|wiosce|szkole)|u nas|każd|nikt|wszyscy|tu)", low)
         else "sprawdź ręcznie, czy pierwsze zdanie mówi dziwną zasadę jak coś normalnego")
    long_ = [(i + 1, n) for i, n in enumerate(L) if n > 14]
    row(not long_, "zdania ≤ 14 słów", long_[:6] or "wszystkie", "podziel długie zdania (jedno zdanie = jedno ujęcie)")
    row(L[-1] <= 10, "ostatnie zdanie ≤ 10 słów", f"{L[-1]}: {S[-1][:70]}", "finał krótki, potem cięcie")
    cta = re.findall(r"(subskryb\w*|łapk\w*|polub\w*|dzięki za oglądanie|dziękuję za oglądanie|dzięki za obejrzenie|zostaw komentarz|napisz w komentarz\w*|część druga wkrótce|obserwuj\w*)", low)
    row(not cta, "bez wezwań (subskrybuj, łapka…)", cta or "brak", "short po prostu się kończy")
    refs = re.findall(REF_RE, low)
    row(not refs, "samodzielny (bez „w poprzednim filmie”)", [r[0] for r in refs][:4] or "brak", "każdy film ma działać sam, bez znajomości innych")
    tail = " ".join(S[-4:]).lower()
    moral = re.findall(r"(morał|najważniejsze (jest|w życiu)|prawdziw\w+ (skarb|szczęści|bogactw)|liczy się\b|zrozumiałem, że|nauczyłem się, że|nauczyłam się, że|lekcj\w+|tak naprawdę chodzi o|najlepsz\w+ (życzenie|prezent) to)", tail)
    row(not moral, "finał bez morału", moral or "brak", "pokaż, nie tłumacz; wytnij zdanie z morałem")
    CLICHE = ["w dzisiejszym świecie", "nagle okazało się", "nie mogłem uwierzyć własnym oczom", "serce zabiło mi mocniej",
              "od tamtej pory wszystko się zmieniło", "i wtedy wszystko się zmieniło", "nikt nie spodziewał się", "jak się okazało",
              "czas stanął w miejscu", "łzy napłynęły mi do oczu", "to był dopiero początek", "ale to nie wszystko",
              "wyobraź sobie", "magiczn", "podróż życia", "na zawsze zmienił"]
    cl = [c for c in CLICHE if c in low]
    row(not cl, "bez klisz AI", cl or "brak", "zamień na konkretną scenę")
    sad = re.findall(r"(nieuleczal\w*|umierając\w*|chor\w+ siostr\w*|chor\w+ brat\w*|głuch\w+ od urodzenia|sierot\w*)", low)
    row(not sad, "bez wyciskania łez", sad or "brak", "YouTube: treści „off-putting” tracą monetyzację")
    # zasiane szczegóły: słowa z pierwszych 20 % wracające w ostatnich 15 %
    n = len(W); head = {STEM(w) for w in W[: max(1, n // 5)] if len(w) >= 5 and w.lower() not in STOP}
    back = sorted({w.lower() for w in W[int(n * 0.85):] if len(w) >= 5 and STEM(w) in head and w.lower() not in STOP})
    row(bool(back), "szczegół z początku wraca w finale", back[:6] or "nic", "zasiej przedmiot/zdanie/ksywkę na początku")
    # powracający gag: zdanie lub słowo powtórzone >= 3 razy
    reps = {}
    for w in W:
        if len(w) >= 4 and w.lower() not in STOP: reps[w.lower()] = reps.get(w.lower(), 0) + 1
    gag = sorted([w for w, c in reps.items() if c >= 3 and w not in ("jest", "było", "mnie", "sobie", "mówi", "jego", "była")], key=lambda w: -reps[w])[:5]
    info("powtarzane słowa (gag?)", ", ".join(f"{w}×{reps[w]}" for w in gag) or "brak; rozważ powracający żart")
    turn = next((i for i, s in enumerate(S) if re.match(r"(aż|ale (pewnego|jednego)|pewnego dnia|jednego dnia|tej nocy|wtedy|i wtedy)", s.lower())), None)
    info("moment „aż pewnego dnia”", f"zdanie {turn + 1} z {len(S)} ({round(sum(L[:turn]) / n * 100)} %)" if turn is not None else "nie znaleziono; zwrot powinien przyjść ok. 30–45 %")
else:
    print(f"brak {script_path}"); issues.append("script.txt")

yt_path = os.path.join(proj, "youtube.json")
if os.path.exists(yt_path):
    yt = json.load(open(yt_path, encoding="utf-8")); t = yt.get("title", ""); d = yt.get("description", "")
    print(f"youtube.json: {yt_path}")
    row(0 < len(t) <= 50, "tytuł ≤ 50 znaków", f"{len(t)}: {t}")
    emo = len(re.findall(r"[\U0001F300-\U0001FAFF☀-➿]", t))
    row(emo <= 1, "max 1 emoji w tytule", emo)
    row(not (t.isupper() and len(t) > 8), "tytuł nie cały CAPSLOCK", t[:30])
    row("#" not in t, "bez hashtagów w tytule", t[:30])
    trefs = re.findall(REF_RE, (t + "\n" + d).lower())
    row(not trefs, "tytuł/opis bez numerów i nawiązań", [r[0] for r in trefs][:3] or "brak", "bez „część 2”, „odc. 3”, „w poprzednim filmie”")
    vague = re.match(r"\s*(nie uwierzysz|musisz to zobaczyć|zobacz,? co|to się (stało|wydarzyło)|nikt nie wie|nikt nie dawał|nikt się nie spodziewał|tego nikt)", t.lower())
    row(not vague, "tytuł konkretny (zasada, nie mgła)", t[:40], "hity mówiły zasadę świata wprost, np. „W moim mieście w niedzielę nie wolno się ruszać”")
    if os.path.exists(script_path):
        GENERIC = STOP | set("mieście miasto świecie każdy każda wszyscy nikt".split())
        tw = {STEM(w) for w in words(t) if len(w) >= 4 and w.lower() not in GENERIC}
        fw = {STEM(w) for w in words(" ".join(S[:2])) if len(w) >= 4}
        common = sorted(tw & fw)
        row(bool(common), "tytuł = to, co słychać w 1.–2. zdaniu", common or "nic wspólnego",
            "pierwsze sekundy mają dowieźć obietnicę tytułu (to samo słowo/zasada)")
    # hashtagi (Michał 21.12.2026): bez #shorts, 3–5 tematycznych, żeby film trafiał do ludzi szukających tematu
    tags_h = re.findall(r"#(\w+)", d)
    SHORTS = {"shorts", "short", "youtubeshorts", "shortsvideo", "shortvideo", "ytshorts"}
    GENERIC_H = SHORTS | {"animacja", "historia", "historyjka", "bajka", "kreskówka", "fyp", "viral", "dlaciebie", "foryou", "kostkahistorii"}
    bad = [h for h in tags_h if h.lower() in SHORTS] + [x for x in yt.get("tags", []) if x.strip().lower().lstrip("#") in SHORTS]
    row(not bad, "bez #shorts w opisie i tagach", bad or "brak", "usuń #shorts; YouTube sam rozpozna Shorta, a miejsce zajmij hashtagiem z tematu")
    row(3 <= len(tags_h) <= 5, "3–5 hashtagów w opisie", ["#" + h for h in tags_h])
    story_txt = (t + " " + d.split("#")[0] + " " + (" ".join(S) if os.path.exists(script_path) else "")).lower()
    topical = [h for h in tags_h if h.lower() not in GENERIC_H and any(STEM(w) == STEM(h.lower()) or w.startswith(h.lower()[:5]) for w in words(story_txt) if len(w) >= 4)]
    row(len(topical) >= 2, "co najmniej 2 hashtagi z tematu filmu", ["#" + h for h in topical] or "brak",
        "hashtagi z rzeczy, miejsca i emocji z historii (np. #drzwi #zima #tata), nie same ogólne #animacja")
    row(bool(re.search(r"\bAI\b|sztuczn\w+ inteligencj", d)), "opis mówi o użyciu AI", "tak" if re.search(r"\bAI\b", d) else "nie")
    first = d.split("\n")[0]
    row(20 <= len(first) <= 220, "1. linia opisu = haczyk (20–220 zn.)", f"{len(first)} zn.")
    row(5 <= len(yt.get("tags", [])) <= 12, "5–12 tagów (bez „shorts”)", len(yt.get("tags", [])))
    # podobieństwo do innych tytułów (szablonowość)
    others = []
    for f in glob.glob(os.path.join(projects_dir, "*", "youtube.json")):
        if os.path.dirname(f) == proj: continue
        try: others.append(json.load(open(f, encoding="utf-8")).get("title", ""))
        except Exception: pass
    def start(x): return " ".join(words(x.lower())[:3])
    same = [o for o in others if o and start(o) == start(t)]
    row(not same, "tytuł nie zaczyna się jak inne", same[:3] or "różny", "zmieniaj budowę tytułów (anty-szablon)")
else:
    print(f"brak {yt_path} (sprawdzę po napisaniu)")

# imiona postaci powtarzane z innych projektów
cast_path = os.path.join(proj, "cast.json")
if os.path.exists(cast_path):
    def names(p):
        try:
            c = json.load(open(p, encoding="utf-8")); items = c if isinstance(c, list) else c.get("cast", c.get("characters", c))
            vals = items.values() if isinstance(items, dict) else items
            return {str(x.get("name", "")).lower() for x in vals if isinstance(x, dict) and x.get("name")}
        except Exception: return set()
    mine = names(cast_path); used = set()
    for f in glob.glob(os.path.join(projects_dir, "*", "cast.json")):
        if os.path.dirname(f) != proj and not os.path.basename(os.path.dirname(f)).startswith(name.split("_")[0]): used |= names(f)
    rep = sorted(mine & used - {"ja", "narrator", "narrador"})
    row(not rep, "imiona nowe względem innych filmów", rep or "tak", "nowe imiona = mniej szablonu")

print("WYNIK:", "zgodne z zasadami" if not issues else f"{len(issues)} do poprawy: " + "; ".join(issues))
if strict and issues: sys.exit(1)
