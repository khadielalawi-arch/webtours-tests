"""Lance CHAQUE test dans son propre processus pytest, un par un, puis resume les resultats.

Usage (venv actif) :
    python run_each.py                       # les 20 tests, un par un
    python run_each.py signup                # seulement les tests dont le nom contient "signup"
    python run_each.py RESVOL_1100 RESVOL_2100

WebTours est demarre UNE seule fois au debut et arrete a la fin (s'il ne tournait pas deja).
Dossier WebTours different :  set WT_HOME=C:\\WebTours

Sorties :
    reports/individual/<test>.html   rapport du test (capture d'ecran en cas d'echec)
    reports/individual/<test>.log    sortie complete de pytest
    reports/resume_tests.md          tableau recapitulatif
    reports/resume_tests.csv         meme tableau, pour Excel
"""
import csv
import os
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

from server import DEFAULT_HOME, WebToursServer

ROOT = os.path.dirname(os.path.abspath(__file__))
REPORTS = os.path.join(ROOT, "reports")
OUT_DIR = os.path.join(REPORTS, "individual")
BASE_URL = os.getenv("WT_URL", "http://127.0.0.1:1080/WebTours")
HOME = os.getenv("WT_HOME", DEFAULT_HOME)

LEGENDE = {
    "PASS": "Le comportement est conforme a l'attendu.",
    "BUG?": "Le test a detecte un ecart avec la specification : a reproduire a la main, puis a declarer dans JIRA.",
    "SELECTEUR": "Element introuvable : a corriger dans wt.py (ce n'est pas un bug de l'application).",
    "ECHEC": "Autre echec : lire le message et le rapport HTML.",
    "ERREUR": "Probleme technique (navigateur, serveur, fixture) : lire le fichier .log.",
}


def pytest(args):
    cmd = [sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "-o", "addopts="] + args
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def resvol_number(node_id):
    m = re.search(r"RESVOL_(\d+)", node_id)
    return int(m.group(1)) if m else 10**9


def collect(filters):
    out = pytest(["--collect-only", "-q", "--no-autostart"]).stdout
    ids = [ln.strip() for ln in out.splitlines() if "::" in ln and ln.startswith("tests")]
    if filters:
        low = [f.lower() for f in filters]
        ids = [i for i in ids if any(f in i.lower() for f in low)]
    return sorted(ids, key=lambda i: (resvol_number(i), i))


def read_result(xml_path):
    """(statut, message, duree) lus dans le rapport JUnit du test."""
    try:
        case = next(ET.parse(xml_path).getroot().iter("testcase"))
    except Exception:
        return "ERREUR", "pas de rapport JUnit (pytest a plante ?)", 0.0
    duree = float(case.get("time") or 0)
    for tag in ("failure", "error"):
        el = case.find(tag)
        if el is None:
            continue
        msg = el.get("message") or (el.text or "")
        msg = msg.strip().splitlines()[0] if msg.strip() else ""
        msg = re.sub(r"^AssertionError:\s*", "", msg)
        if tag == "error":
            return "ERREUR", msg, duree
        if "Element introuvable" in msg:
            return "SELECTEUR", msg, duree
        if msg.startswith("BUG"):
            return "BUG?", msg, duree
        return "ECHEC", msg, duree
    if case.find("skipped") is not None:
        return "ERREUR", "test ignore (skipped)", duree
    return "PASS", "", duree


def write_summary(rows):
    counts = {}
    for _, _, status, _, _ in rows:
        counts[status] = counts.get(status, 0) + 1
    with open(os.path.join(REPORTS, "resume_tests.md"), "w", encoding="utf-8") as f:
        f.write("# Resultats des tests WebTours (un par un)\n\n")
        f.write("| # | Test | Resultat | Duree (s) | Message |\n|---|---|---|---|---|\n")
        for i, name, status, dur, msg in rows:
            f.write(f"| {i} | {name} | {status} | {dur:.1f} | {msg.replace('|', '/')[:200]} |\n")
        f.write("\n**Total : " + ", ".join(f"{n} {s}" for s, n in counts.items()) + "**\n\n")
        f.write("## Legende\n\n")
        for status, text in LEGENDE.items():
            f.write(f"- **{status}** : {text}\n")
    with open(os.path.join(REPORTS, "resume_tests.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["#", "Test", "Resultat", "Duree (s)", "Message"])
        for i, name, status, dur, msg in rows:
            w.writerow([i, name, status, f"{dur:.1f}", msg])
    return counts


def main(filters):
    os.makedirs(OUT_DIR, exist_ok=True)
    ids = collect(filters)
    if not ids:
        print("Aucun test trouve" + (f" pour {filters}" if filters else "")
              + ". Etes-vous dans le dossier du projet, avec (venv) actif ?")
        return 2

    server = WebToursServer(BASE_URL, home=HOME, start_cmd=os.getenv("WT_START_CMD"),
                            log_path=os.path.join(REPORTS, "webtours_server.log"))
    try:
        server.start()
    except RuntimeError as err:
        print(f"\nERREUR DEMARRAGE WEBTOURS\n{err}")
        return 2

    rows = []
    try:
        print(f"\n{len(ids)} test(s) a lancer, un par un.\n")
        for n, node_id in enumerate(ids, 1):
            name = node_id.split("::")[-1]
            safe = re.sub(r"[^\w.-]", "_", name)
            xml = os.path.join(OUT_DIR, safe + ".xml")
            if os.path.exists(xml):
                os.remove(xml)
            t0 = time.time()
            proc = pytest([node_id, "--no-autostart", "-q", f"--junitxml={xml}",
                           f"--html={os.path.join(OUT_DIR, safe + '.html')}",
                           "--self-contained-html"])
            with open(os.path.join(OUT_DIR, safe + ".log"), "w", encoding="utf-8") as log:
                log.write(proc.stdout + "\n" + proc.stderr)
            status, msg, dur = read_result(xml)
            if dur == 0:
                dur = time.time() - t0
            if status == "ERREUR" and not msg:
                msg = (proc.stdout.strip().splitlines() or [""])[-1][:150]
            rows.append((n, name, status, dur, msg))
            print(f"[{n:02d}/{len(ids):02d}] {name[:52]:<52} {status:<9} {dur:5.1f} s  {msg[:90]}")
    finally:
        server.stop()

    counts = write_summary(rows)
    print("\n" + "=" * 70)
    print("BILAN : " + ", ".join(f"{n} {s}" for s, n in counts.items()))
    print("Tableau : reports\\resume_tests.md  (et .csv pour Excel)")
    print("Detail de chaque test : reports\\individual\\")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))