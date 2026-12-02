"""Ein Befehl: bauen, pruefen, beide Mods mit SteamCMD in den Workshop laden, GitHub aktualisieren.

    python -B tools/upload.py            alles, mit Rueckfrage vor dem Hochladen
    python -B tools/upload.py --probe    nur bauen, pruefen und zeigen, was hochgeladen wuerde

Das Passwort fragt SteamCMD selbst ab. Es wird hier weder gelesen noch gespeichert. Gemerkt wird nur der
Steam-Anmeldename (steamcmd/anmeldename.txt neben diesem Projekt, nicht im Repository).
"""
import io
import json
import os
import re
import subprocess
import sys
import urllib.request
import zipfile

PROBE = "--probe" in sys.argv
TOOLS = os.path.dirname(os.path.abspath(__file__))
DEV = os.path.dirname(TOOLS)
MODS = os.path.dirname(DEV)
RELEASE = os.path.join(DEV, "release")
REPO = os.path.expanduser("~/Documents/GitHub/ThreeFrontiers")
STEAMCMD_DIR = os.path.expanduser("~/Documents/SteamCMD")
STEAMCMD = os.path.join(STEAMCMD_DIR, "steamcmd.exe")
STEAMCMD_URL = "https://steamcdn-a.akamaihd.net/client/installer/steamcmd.zip"  # offizieller Download von Valve
APP_ID = "529340"
IDS = os.path.join(RELEASE, "workshop_ids.json")
ITEMS = (  # Schluessel, Ordner, Beschreibung, Patchnotes. Der Zusatz zuerst.
    ("techres", "ThreeFrontiersTechRes", "workshop_beschreibung_techres.txt", "patchnotes_techres_{}.txt"),
    ("basis", "ThreeFrontiers", "workshop_beschreibung.txt", "patchnotes_{}.txt"),
)


def stop(message):
    sys.exit("\nAbbruch: " + message)


def run(*command, **options):
    if subprocess.run(command, **options).returncode:
        stop("Befehl fehlgeschlagen: " + " ".join(command[:3]))


def read(path):
    with open(path, encoding="utf-8-sig") as handle:
        return handle.read().strip()


def vdf_text(text):
    # Gerade Anfuehrungszeichen wuerden den Wert in der VDF-Datei beenden
    return text.replace('"', "”").replace("\\", "/")


def vdf_path(path):
    return path.replace("\\", "\\\\")


print("== 1. Bauen und pruefen")
run(sys.executable, "-B", os.path.join(TOOLS, "build_variants.py"), "--release")
with open(IDS, encoding="utf-8") as handle:
    ids = json.load(handle)

jobs = []
for key, folder, description, notes in ITEMS:
    content = os.path.join(MODS, folder)
    with open(os.path.join(content, ".metadata", "metadata.json"), encoding="utf-8") as handle:
        meta = json.load(handle)
    notes = os.path.join(RELEASE, notes.format(meta["version"]))
    if not os.path.isfile(notes):
        stop(f"Patchnotes fehlen: {notes}")
    if any("pf_test" in name for _, _, names in os.walk(content) for name in names):
        stop("Testdateien im Upload-Ordner " + folder)
    text = read(os.path.join(RELEASE, description))
    if len(text.encode("utf-8")) > 8000:
        stop(f"Beschreibung zu lang ({len(text.encode('utf-8'))} Bytes, erlaubt 8000): {description}")
    if ids.get(key, "0") == "0":
        # Nie nur die Hauptmod hochladen: Spielern mit Tech & Res wuerde sonst der Zusatz fehlen
        stop(f"{meta['name']} hat noch keine Workshop-ID.\n"
             f"Einmalig ueber den Launcher anlegen und die ID in {IDS} bei \"{key}\" eintragen.")
    os.makedirs(os.path.join(STEAMCMD_DIR, "auftraege"), exist_ok=True)
    vdf = os.path.join(STEAMCMD_DIR, "auftraege", key + ".vdf")
    with open(vdf, "w", encoding="utf-8", newline="\n") as handle:
        handle.write('"workshopitem"\n{\n'
                     f'\t"appid" "{APP_ID}"\n\t"publishedfileid" "{ids[key]}"\n'
                     f'\t"contentfolder" "{vdf_path(content)}"\n'
                     f'\t"previewfile" "{vdf_path(os.path.join(content, "thumbnail.png"))}"\n'
                     f'\t"description" "{vdf_text(text)}"\n'
                     f'\t"changenote" "{vdf_text(read(notes))}"\n}}\n')
    jobs.append((meta["name"], meta["version"], ids[key], vdf))

if not jobs:
    stop("Nichts hochzuladen.")
print("\n== Wird hochgeladen:")
for name, version, ident, vdf in jobs:
    print(f"   {name} {version}  https://steamcommunity.com/sharedfiles/filedetails/?id={ident}")
if PROBE:
    print("\nProbelauf: nichts hochgeladen. Auftragsdateien:", os.path.dirname(jobs[0][3]))
    sys.exit(0)

running = subprocess.run(["tasklist", "/FI", "IMAGENAME eq victoria3.exe"], capture_output=True, text=True,
                         errors="replace").stdout
if "victoria3.exe" in running:
    stop("Victoria 3 laeuft noch. Erst das Spiel beenden.")
if input("\nJetzt hochladen? Beschreibung und Vorschaubild der Seiten werden ersetzt. (ja/nein) ").strip().lower() != "ja":
    stop("Nicht bestaetigt.")

if not os.path.isfile(STEAMCMD):
    print("\nSteamCMD fehlt. Download von Valve:", STEAMCMD_URL, "->", STEAMCMD_DIR)
    if input("Herunterladen und entpacken? (ja/nein) ").strip().lower() != "ja":
        stop("SteamCMD wird benoetigt.")
    with urllib.request.urlopen(STEAMCMD_URL, timeout=60) as response:
        zipfile.ZipFile(io.BytesIO(response.read())).extractall(STEAMCMD_DIR)
    subprocess.run([STEAMCMD, "+quit"])  # erster Start aktualisiert sich selbst

name_file = os.path.join(STEAMCMD_DIR, "anmeldename.txt")
user = read(name_file) if os.path.isfile(name_file) else input("\nSteam-Anmeldename: ").strip()
if not re.fullmatch(r"[A-Za-z0-9_.\-@]+", user):
    stop("Ungueltiger Anmeldename.")

print("\n== 2. Hochladen (Passwort und Steam Guard fragt SteamCMD selbst ab)")
command = [STEAMCMD, "+login", user]
for _, _, _, vdf in jobs:
    command += ["+workshop_build_item", vdf]
log = os.path.join(STEAMCMD_DIR, "logs", "workshop_log.txt")
before = os.path.getsize(log) if os.path.isfile(log) else 0
if subprocess.run(command + ["+quit"]).returncode:
    stop("SteamCMD meldet einen Fehler (Meldung oben). GitHub wurde nicht geaendert.")
with open(name_file, "w", encoding="utf-8") as handle:
    handle.write(user)

# Erfolg aus SteamCMDs eigenem Protokoll lesen statt nachzufragen: nach SteamCMD nimmt die Konsole
# Eingaben nicht mehr zuverlaessig an
new = b""
if os.path.isfile(log):
    with open(log, "rb") as handle:
        handle.seek(before if os.path.getsize(log) >= before else 0)  # SteamCMD kann das Protokoll neu beginnen
        new = handle.read()
missing = [name for name, _, ident, _ in jobs
           if not re.search(rf"Upload finished for workshop item {ident} : OK\b".encode(), new)]
if missing:
    stop("Kein Erfolg im SteamCMD-Protokoll fuer: " + ", ".join(missing) + f"\n{log}\nGitHub wurde nicht geaendert.")
print("\n== 3. GitHub aktualisieren")
run(sys.executable, "-I", "-B", os.path.join(TOOLS, "export_github.py"))
run("git", "add", "-A", cwd=REPO)
if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=REPO).returncode:
    run("git", "commit", "-q", "-m", "Three Frontiers " + jobs[-1][1], cwd=REPO)
run("git", "push", "-q", cwd=REPO)
print("\nFertig. Bitte beide Workshop-Seiten kurz ansehen.")
