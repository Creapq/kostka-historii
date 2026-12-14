"""Warstwa efektów dźwiękowych (paczka Michała w sfx/, zasady z sfx/usage.md).

Automatycznie:
- cięcie w tej samej scenie -> whoosh (na zmianę whoosh_short / whoosh_quick)
- nowa scena (inne miejsce lub czas) -> transition
- słowo wyróżnione *gwiazdkami* pojawia się w napisie -> pop (na zmianę pop_soft / pop_c / pop_soft_in)
- linia z "alarm" -> riser_fear kończy się na jej starcie (jeśli poprzednia nie była alarmem)
Ręcznie: w linii story "sfx": [{"name": "riser_burst", "at": 0.0, "gain": -3, "lead": true}]
  at = sekundy od startu linii; lead = dźwięk KOŃCZY się w tym punkcie (dla riserów).
"""
import subprocess
import wave
from pathlib import Path

SFX_DIR = Path(__file__).resolve().parent.parent / "sfx"
GAIN = {"whoosh_short": -9, "whoosh_quick": -9, "whoosh_air": -10, "transition": -7, "pop_soft": -8, "pop_c": -9,
        "pop_soft_in": -8, "pop_b": -10, "bell_pop": -9, "riser_fear": -10, "riser": -9, "riser_burst": -8,
        "camera_shutter": -8, "click": -8, "clock_tick": -12, "money": -8, "loading_soft": -12, "loading_anim": -12}


def length(name):
    with wave.open(str(SFX_DIR / f"{name}.wav")) as w:
        return w.getnframes() / w.getframerate()


def events(plan, caption_chunks):
    fps = plan["fps"]
    story = plan["story"]
    ev = []
    prev_scene, prev_alarm = None, False
    whooshes, pops = ["whoosh_short", "whoosh_quick"], ["pop_soft", "pop_c", "pop_soft_in"]
    wi = pi = 0
    for ln in plan["lines"]:
        t0 = ln["start"] / fps
        sc = story["scenes"][ln["scene"]]
        raw = (sc.get("lines") or [{}] * (ln["index"] + 1))[ln["index"]]
        auto = story.get("sfx_auto", True) and raw.get("sfx_auto", True)
        alarm = bool(raw.get("alarm", sc.get("alarm")))
        if auto and prev_scene is not None:
            ps = story["scenes"][prev_scene]
            moved = (sc.get("setting"), sc.get("props")) != (ps.get("setting"), ps.get("props"))
            if ln["scene"] != prev_scene and (moved or sc.get("new_place")):
                ev.append(("transition", t0, None))
            else:
                ev.append((whooshes[wi % 2], t0, None)); wi += 1
        if auto and alarm and not prev_alarm and t0 > 1.0:
            ev.append(("riser_fear", max(0.0, t0 - min(length("riser_fear"), 3.0)), None))
        if auto:
            for a, b, c in caption_chunks(ln["text"], ln["frames"], fps):
                if any(hl for _, hl in c):
                    ev.append((pops[pi % 3], t0 + a, None)); pi += 1
        for s in raw.get("sfx", []):
            at = t0 + float(s.get("at", 0.0))
            if s.get("lead"):
                at -= length(s["name"])
            ev.append((s["name"], max(0.0, at), s.get("gain")))
        prev_scene, prev_alarm = ln["scene"], alarm
    return ev


def build(plan, caption_chunks, out_wav, total_s):
    ev = [e for e in events(plan, caption_chunks) if (SFX_DIR / f"{e[0]}.wav").exists()]
    if not ev:
        return None
    inputs, filt = [], []
    for i, (name, at, gain) in enumerate(ev):
        g = GAIN.get(name, -9) if gain is None else gain
        inputs += ["-i", str(SFX_DIR / f"{name}.wav")]
        ms = int(at * 1000)
        # riser_fear jest długi: przytnij do 3 s z wyciszeniem na wejściu
        trim = "atrim=end=3,afade=t=in:d=1.2," if name == "riser_fear" else ""
        filt.append(f"[{i}:a]{trim}aresample=44100,aformat=channel_layouts=mono,volume={g}dB,adelay={ms}|{ms}[s{i}]")
    mix = "".join(f"[s{i}]" for i in range(len(ev)))
    filt.append(f"{mix}amix=inputs={len(ev)}:normalize=0,apad=whole_dur={total_s:.3f},atrim=end={total_s:.3f}[out]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(filt),
                    "-map", "[out]", "-ac", "1", str(out_wav)], check=True)
    print(f"sfx: {len(ev)} efektów")
    return out_wav
