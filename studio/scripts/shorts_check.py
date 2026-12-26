"""Sprawdza Short (polski albo angielski, wg jezyk.txt projektu) wg studio/lab/zasady-shorts.md: script.txt (haczyk, tempo, finał, morał, CTA, klisze,
zasiane szczegóły) i youtube.json (tytuł, opis, hashtagi, informacja o AI, zgodność tytułu z początkiem, samodzielność) oraz powtarzalność wobec innych projektów.
użycie: python scripts/shorts_check.py projects/<nazwa> [--strict]
--strict: kod wyjścia 1, gdy coś jest „DO POPRAWY”. Wyniki „info” to podpowiedzi, nie błędy.
Od 21.12.2026 filmy idą na przemian po angielsku i po polsku: dla projektu z jezyk.txt = en wszystkie listy
(powitania, wezwania, morał, klisze, nawiązania, hashtagi ogólne) są angielskie."""
import sys, os, re, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jezyk import lang_of  # noqa: E402

args = [a for a in sys.argv[1:] if not a.startswith("--")]
strict = "--strict" in sys.argv
if not args: sys.exit(__doc__)
proj = os.path.abspath(args[0]); name = os.path.basename(proj.rstrip("/"))
projects_dir = os.path.dirname(proj)
LANG = lang_of(proj)
EN = LANG == "en"
PL_LETTERS = re.compile(r"[ąćęłńóśźżĄĆĘŁŃÓŚŹŻ]")

def words(t): return re.findall(r"[0-9A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż'’-]+", t)
def sents(t):
    # bez cięcia po skrótach typu Mr. / Mrs. / Dr. (angielskie filmy)
    t = re.sub(r"\b(Mr|Mrs|Ms|Dr|St|Jr|Sr|Prof)\.", r"\1", t.replace("\n", " "))
    return [s.strip() for s in re.split(r"(?<=[.!?…])[”\"]?\s+", t) if words(s)]

issues, infos = [], []
def row(ok, label, value, hint=""):
    print(f"  {'ok         ' if ok else 'DO POPRAWY '} {label:38s} {value}{('   <- ' + hint) if hint and not ok else ''}")
    if not ok: issues.append(label)
def info(label, value): print(f"  info        {label:38s} {value}")

REF_PL = r"(w poprzedni\w* (filmi\w*|odcink\w*|części)|w ostatni\w* (filmi\w*|odcink\w*)|w następn\w* (filmi\w*|odcink\w*|części)|poprzedni\w* (film|odcinek|część)|część (druga|trzecia|\d+)|\bcz\. ?\d+|\bodc\w*\.? ?\d+|\bodcin\w*\b|\bpart ?\d+|jak (już )?(mówiłem|mówiłam|wspominałem|wspominałam)|pamiętacie (mnie|go|ją|skałę|\w+ z)|ciąg dalszy|#\d+\b)"
REF_EN = r"(in (my|the|our) (last|previous|next) (video|episode|part|short)|(last|previous) (video|episode|part)|part (two|three|four|\d+)|\bpt\.? ?\d+|\bep(isode)?\.? ?\d+|as i (said|mentioned|told you)|remember (me|him|her|when)|to be continued|#\d+\b)"
REF_RE = REF_EN if EN else REF_PL
STEM = lambda w: w.lower()[:6]
STOP_PL = set("który która które przez potem tylko zawsze wszyscy wszystko jeszcze nawet kiedy właśnie trzeba bardzo nigdy".split())
STOP_EN = set("which there their about would could should after before always everyone everybody everything again even when where while just really never every other these those because little".split())
STOP = STOP_EN if EN else STOP_PL
# listy zależne od języka: (PL, EN)
T = {
    "greet": (r"(cześć|hej|siema|witaj|dzień dobry|dawno temu|pewnego razu|kiedyś dawno|w dzisiejszym (filmie|odcinku)|dzisiaj (opowiem|pokażę)|zanim zaczniemy)",
              r"(hi\b|hey\b|hello|what'?s up|welcome|once upon a time|(a )?long (time )?ago|in today'?s (video|episode)|today i('m| am) (going|gonna)|before we start)"),
    "ask": (r"(subskryb\w*|łapk\w*|polub\w*|obserwuj\w*|zostaw komentarz)",
            r"(subscrib\w*|like (and|this|the video)|smash\w*|follow (me|for)|leave a comment|comment below)"),
    "hook": (r"(w (tym|moim|naszym) (mieście|świecie|miasteczku|kraju|domu|wiosce|szkole)|u nas|każd|nikt|wszyscy|tu)",
             r"(in (this|my|our) (town|city|world|village|country|house|home|school|family)|where i live|here\b|every|everyone|everybody|nobody|no one|all )"),
    "cta": (r"(subskryb\w*|łapk\w*|polub\w*|dzięki za oglądanie|dziękuję za oglądanie|dzięki za obejrzenie|zostaw komentarz|napisz w komentarz\w*|część druga wkrótce|obserwuj\w*)",
            r"(subscrib\w*|smash\w*|like and|hit the like|thanks for watching|thank you for watching|leave a comment|comment below|let me know in the comments|part two (is )?coming|follow (me|for more))"),
    "moral": (r"(morał|najważniejsze (jest|w życiu)|prawdziw\w+ (skarb|szczęści|bogactw)|liczy się\b|zrozumiałem, że|nauczyłem się, że|nauczyłam się, że|lekcj\w+|tak naprawdę chodzi o|najlepsz\w+ (życzenie|prezent) to)",
              r"(moral|the (most )?important thing|true (treasure|happiness|wealth|meaning)|what really matters|i (realized|learned|understood|finally understood) that|the lesson|it was never about|it'?s not about|the best (gift|wish) is)"),
    "cliche": (["w dzisiejszym świecie", "nagle okazało się", "nie mogłem uwierzyć własnym oczom", "serce zabiło mi mocniej",
                "od tamtej pory wszystko się zmieniło", "i wtedy wszystko się zmieniło", "nikt nie spodziewał się", "jak się okazało",
                "czas stanął w miejscu", "łzy napłynęły mi do oczu", "to był dopiero początek", "ale to nie wszystko",
                "wyobraź sobie", "magiczn", "podróż życia", "na zawsze zmienił"],
               ["in today's world", "little did i know", "i couldn't believe my eyes", "my heart skipped a beat", "my heart raced",
                "everything changed", "nothing would ever be the same", "nobody expected", "no one expected", "as it turned out",
                "time stood still", "tears welled up", "it was only the beginning", "but that's not all", "imagine",
                "magical", "journey of a lifetime", "changed forever", "a testament to", "little did they know", "deafening silence"]),
    "sad": (r"(nieuleczal\w*|umierając\w*|chor\w+ siostr\w*|chor\w+ brat\w*|głuch\w+ od urodzenia|sierot\w*)",
            r"(terminal\w*|dying\b|sick (little )?(sister|brother)|orphan\w*|deaf since birth|cancer)"),
    "gag_skip": (("jest", "było", "mnie", "sobie", "mówi", "jego", "była"),
                 ("that", "this", "with", "have", "from", "they", "what", "said", "were", "just", "then", "into", "your", "says")),
    "turn": (r"(aż|ale (pewnego|jednego)|pewnego dnia|jednego dnia|tej nocy|wtedy|i wtedy)",
             r"(until|but one (day|night|morning)|one (day|night|morning)|that (night|day|morning)|then\b|and then)"),
    "vague": (r"\s*(nie uwierzysz|musisz to zobaczyć|zobacz,? co|to się (stało|wydarzyło)|nikt nie wie|nikt nie dawał|nikt się nie spodziewał|tego nikt)",
              r"\s*(you won'?t believe|you need to see|wait for it|watch what|this (happened|is what)|nobody (knows|expected)|no one (knows|expected)|this changed)"),
    "generic_title": ("mieście miasto świecie każdy każda wszyscy nikt", "town city world every everyone everybody nobody where live your you're with that this have from they them what"),
    "generic_h": ({"animacja", "historia", "historyjka", "bajka", "kreskówka", "dlaciebie"},
                  {"animation", "animated", "story", "storytime", "storytelling", "cartoon", "3danimation"}),
    "ai": (r"\bAI\b|sztuczn\w+ inteligencj", r"\bAI\b|artificial intelligence"),
    # zwrot do widza (zasady-shorts.md §16): „ty” w zaimku albo czasowniku w 2. osobie
    "you": (r"\b(ty|ciebie|cię|ci|tobie|tobą|tw[oó]j\w*|two(ja|je|i|ich|im|imi)|\w+(łeś|łaś|esz|isz|ysz|asz))\b", r"\b(you|your|yours|you'\w+)\b"),
    "you_skip": ({"nasz", "wasz", "łukasz", "tomasz", "klawisz", "afisz", "towarzysz"}, set()),
    "wpm": (175, 155),
}
TL = lambda k: T[k][1 if EN else 0]

script_path = os.path.join(proj, "script.txt")
if os.path.exists(script_path):
    text = open(script_path, encoding="utf-8").read().strip()
    low = text.lower(); S = sents(text); L = [len(words(s)) for s in S]; W = words(text)
    print(f"skrypt: {script_path}")
    print(f"  język: {LANG}; {len(W)} słów, {len(S)} zdań, ok. {len(W) / (TL('wpm') / 60):.0f} s przy {TL('wpm')} słowach/min")
    pl_chars = len(PL_LETTERS.findall(text))
    if EN:
        row(pl_chars == 0, "tekst po angielsku (bez polskich liter)", pl_chars or "tak",
            "film ma być po angielsku (jezyk.txt = en); przetłumacz skrypt albo popraw jezyk.txt")
        curly = len(re.findall(r"[’‘]", text))
        row(curly == 0, "proste apostrofy (don't, nie don’t)", curly or "tak",
            "zamień ’ na ' — make_story liczy słowa wyrażeniem z prostym apostrofem, inaczej napisy rozjadą się z lektorem")
    else:
        row(pl_chars >= max(3, len(W) // 40), "tekst po polsku (są polskie litery)", pl_chars,
            "film ma być po polsku (jezyk.txt brak lub pl); jeśli to angielski film, wpisz en do jezyk.txt")
    row(120 <= len(W) <= 250, "długość (120–250 słów)", len(W), "cel 170–230 słów, 60–85 s; tnij zdania, bez których nic się nie zmienia")
    row(L[0] <= 16, "pierwsze zdanie krótkie (≤ 16 słów)", f"{L[0]}: {S[0][:70]}")
    row(not re.match(TL("greet"), low), "bez powitania / „dawno temu” na starcie", S[0][:40])
    open3 = " ".join(S[:3]).lower()
    ask = re.findall(TL("ask"), open3)
    row(not ask, "początek bez próśb o suby / o kanale", ask or "brak", "pierwsze sekundy dowożą obietnicę tytułu")
    info("haczyk = zasada świata?", "tak" if re.match(TL("hook"), low)
         else "sprawdź ręcznie, czy pierwsze zdanie mówi dziwną zasadę jak coś normalnego")
    def to_viewer(s):  # cytaty pomijamy: „ty” do innej postaci to nie zwrot do widza
        s = re.sub(r"[„“\"][^”\"]*[”\"]", " ", s).strip().lower()
        s = re.sub(r"^ci\b", " ", s)  # „Ci, którzy…” na początku zdania
        return [m.group(0) for m in re.finditer(TL("you"), s) if m.group(0) not in TL("you_skip")]
    recorded = os.path.exists(os.path.join(proj, "words.json"))  # lektor nagrany: tekstu już nie zmieniamy
    def rule16(ok, label, value, hint):
        if ok or not recorded: row(ok, label, value, hint)
        else: info(label, f"{value} (lektor już nagrany, zasada od następnego filmu)")
    you = to_viewer(S[0]) + (to_viewer(S[1]) if len(S) > 1 else [])
    rule16(bool(you), "1.–2. zdanie mówi do widza („ty”)", you[:3] or "nie",
           "powiedz zasadę na „ty”: „wystarczy, że potrząśniesz prezentem, i zabiera cię potwór” (§16)")
    endq = [s for s in S[-2:] if s.rstrip().endswith("?") and to_viewer(s)]
    rule16(not endq, "koniec bez pytania do widza", endq or "brak", "film kończy się razem z historią (§16)")
    # §17 (Michał 26.12.2026): lajk tylko jako znak na ekranie, lektor o niego nie prosi i film się nie zatrzymuje
    asks = [] if EN else [x for x in S if re.search(r"\b(lajk\w*|stop, pauza)\b", x.lower())]
    rule16(not asks, "lektor nie prosi o lajka", asks[:2] or "tak", "wytnij pauzę i prośbę; kciuk pojawia się tylko na ekranie (§17)")
    story_path = os.path.join(proj, "story.json")
    if not asks and os.path.exists(story_path):
        signs = [k.get("t") for sh in json.load(open(story_path, encoding="utf-8")).get("shots", [])
                 for v in sh.get("vfx") or [] for k in (v.get("params") or v).get("keys") or [] if isinstance(k, dict)]
        info("znak lajka na ekranie (raz, bez znaku pauzy)", "tak" if signs.count("lajk") == 1 and "pauza" not in signs
             else f"kciuk ×{signs.count('lajk')}, pauza ×{signs.count('pauza')}; ma być 1 i 0 (§17)")
    info("klatka 0", "obejrzyj ją: czy bez dźwięku widać rzecz, która JUŻ idzie źle? (§16)")
    long_ = [(i + 1, n) for i, n in enumerate(L) if n > 14]
    row(not long_, "zdania ≤ 14 słów", long_[:6] or "wszystkie", "podziel długie zdania (jedno zdanie = jedno ujęcie)")
    row(L[-1] <= 10, "ostatnie zdanie ≤ 10 słów", f"{L[-1]}: {S[-1][:70]}", "finał krótki, potem cięcie")
    cta = re.findall(TL("cta"), low)
    row(not cta, "bez wezwań (subskrybuj, łapka…)", cta or "brak", "short po prostu się kończy")
    refs = re.findall(REF_RE, low)
    row(not refs, "samodzielny (bez „w poprzednim filmie”)", [r[0] for r in refs][:4] or "brak", "każdy film ma działać sam, bez znajomości innych")
    tail = " ".join(S[-4:]).lower()
    moral = re.findall(TL("moral"), tail)
    row(not moral, "finał bez morału", moral or "brak", "pokaż, nie tłumacz; wytnij zdanie z morałem")
    CLICHE = TL("cliche")
    cl = [c for c in CLICHE if c in low]
    row(not cl, "bez klisz AI", cl or "brak", "zamień na konkretną scenę")
    sad = re.findall(TL("sad"), low)
    row(not sad, "bez wyciskania łez", sad or "brak", "YouTube: treści „off-putting” tracą monetyzację")
    # zasiane szczegóły: słowa z pierwszych 20 % wracające w ostatnich 15 %
    n = len(W); head = {STEM(w) for w in W[: max(1, n // 5)] if len(w) >= 5 and w.lower() not in STOP}
    back = sorted({w.lower() for w in W[int(n * 0.85):] if len(w) >= 5 and STEM(w) in head and w.lower() not in STOP})
    row(bool(back), "szczegół z początku wraca w finale", back[:6] or "nic", "zasiej przedmiot/zdanie/ksywkę na początku")
    # powracający gag: zdanie lub słowo powtórzone >= 3 razy
    reps = {}
    for w in W:
        if len(w) >= 4 and w.lower() not in STOP: reps[w.lower()] = reps.get(w.lower(), 0) + 1
    gag = sorted([w for w, c in reps.items() if c >= 3 and w not in TL("gag_skip")], key=lambda w: -reps[w])[:5]
    info("powtarzane słowa (gag?)", ", ".join(f"{w}×{reps[w]}" for w in gag) or "brak; rozważ powracający żart")
    turn = next((i for i, s in enumerate(S) if re.match(TL("turn"), s.lower())), None)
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
    vague = re.match(TL("vague"), t.lower())
    row(not vague, "tytuł konkretny (zasada, nie mgła)", t[:40], "hity mówiły zasadę świata wprost, np. „W moim mieście w niedzielę nie wolno się ruszać”")
    if os.path.exists(script_path):
        GENERIC = STOP | set(TL("generic_title").split())
        tw = {STEM(w) for w in words(t) if len(w) >= 4 and w.lower() not in GENERIC}
        fw = {STEM(w) for w in words(" ".join(S[:2])) if len(w) >= 4}
        common = sorted(tw & fw)
        row(bool(common), "tytuł = to, co słychać w 1.–2. zdaniu", common or "nic wspólnego",
            "pierwsze sekundy mają dowieźć obietnicę tytułu (to samo słowo/zasada)")
    # hashtagi (Michał 21.12.2026): bez #shorts, 3–5 tematycznych, żeby film trafiał do ludzi szukających tematu
    tags_h = re.findall(r"#(\w+)", d)
    SHORTS = {"shorts", "short", "youtubeshorts", "shortsvideo", "shortvideo", "ytshorts"}
    GENERIC_H = SHORTS | TL("generic_h") | {"fyp", "viral", "foryou", "foryoupage", "kostkahistorii"}
    bad = [h for h in tags_h if h.lower() in SHORTS] + [x for x in yt.get("tags", []) if x.strip().lower().lstrip("#") in SHORTS]
    row(not bad, "bez #shorts w opisie i tagach", bad or "brak", "usuń #shorts; YouTube sam rozpozna Shorta, a miejsce zajmij hashtagiem z tematu")
    row(3 <= len(tags_h) <= 5, "3–5 hashtagów w opisie", ["#" + h for h in tags_h])
    story_txt = (t + " " + d.split("#")[0] + " " + (" ".join(S) if os.path.exists(script_path) else "")).lower()
    topical = [h for h in tags_h if h.lower() not in GENERIC_H and any(STEM(w) == STEM(h.lower()) or w.startswith(h.lower()[:5]) for w in words(story_txt) if len(w) >= 4)]
    row(len(topical) >= 2, "co najmniej 2 hashtagi z tematu filmu", ["#" + h for h in topical] or "brak",
        "hashtagi z rzeczy, miejsca i emocji z historii (np. #drzwi #zima #tata), nie same ogólne #animacja")
    row(bool(re.search(TL("ai"), d)), "opis mówi o użyciu AI", "tak" if re.search(TL("ai"), d) else "nie")
    ylang = (yt.get("language") or "").strip().lower()
    row(ylang == LANG or (not ylang and LANG == "pl"), "pole \"language\" w youtube.json = język filmu", f"{ylang or 'brak'} (film: {LANG})",
        f'dopisz "language": "{LANG}" (YouTube dostaje z niego język filmu i lektora)')
    if EN:
        pl_yt = len(PL_LETTERS.findall(t + d + " ".join(yt.get("tags", []))))
        row(pl_yt == 0, "tytuł, opis i tagi po angielsku", pl_yt or "tak", "angielski film = angielski tytuł, opis, hashtagi i tagi")
    first = d.split("\n")[0]
    row(20 <= len(first) <= 220, "1. linia opisu = haczyk (20–220 zn.)", f"{len(first)} zn.")
    row(5 <= len(yt.get("tags", [])) <= 12, "5–12 tagów (bez „shorts”)", len(yt.get("tags", [])))
    # podobieństwo do innych tytułów (szablonowość)
    others = []
    for f in glob.glob(os.path.join(projects_dir, "*", "youtube.json")):
        if os.path.dirname(f) == proj: continue
        if lang_of(os.path.dirname(f)) != LANG: continue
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
