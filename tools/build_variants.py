"""Baut die geteilte Fassung: Hauptmod ohne Tech & Res und den Zusatz fuer Tech & Res.

    python -B tools/build_variants.py             Testfassungen  mod/TF_Test_Basis und mod/TF_Test_TechRes
    python -B tools/build_variants.py --release   Upload-Ordner  mod/ThreeFrontiers und mod/ThreeFrontiersTechRes

Der Zusatz enthaelt genau die Dateien, die sich mit Tech & Res unterscheiden. Er wird nach der Hauptmod
geladen; eine Datei mit gleichem Pfad ersetzt dann die der Hauptmod.
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

RELEASE = "--release" in sys.argv
VERSION = "1.2.1"
TOOLS = os.path.dirname(os.path.abspath(__file__))
MODS = os.path.expanduser(r"~\Documents\Paradox Interactive\Victoria 3\mod")
GAME = r"D:\Steam\steamapps\common\Victoria 3\game"
WORKSHOP = r"D:\Steam\steamapps\workshop\content\529340"
FOLDERS = ("common", "events", "gfx", "gui", "localization")
TARGET_BASE = os.path.join(MODS, "ThreeFrontiers" if RELEASE else "TF_Test_Basis")
TARGET_PATCH = os.path.join(MODS, "ThreeFrontiersTechRes" if RELEASE else "TF_Test_TechRes")
CMF = {"rel_type": "dependency", "id": "com.github.Victoria-3-Modding-Co-op.Community-Mod-Framework",
       "display_name": "Community Mod Framework", "resource_type": "mod", "version": "1.*"}
TECHRES = {"rel_type": "dependency", "id": "tech.res", "display_name": "[1.15] Tech & Res",
           "resource_type": "mod", "version": "1.*"}


def generate(folder, *flags):
    subprocess.run([sys.executable, "-B", os.path.join(TOOLS, "build_mod.py"), "--release", f"--out={folder}", *flags],
                   check=True, stdout=subprocess.DEVNULL)


def files(root):
    result = {}
    for name in FOLDERS:
        for path in glob.glob(os.path.join(root, name, "**", "*"), recursive=True):
            if os.path.isfile(path):
                with open(path, "rb") as handle:
                    result[os.path.relpath(path, root).replace("\\", "/")] = handle.read()
    return result


def store(target, content, metadata):
    assert os.path.dirname(target) == MODS and os.path.basename(target).startswith(("ThreeFrontiers", "TF_Test_"))
    for name in FOLDERS + (".metadata",):
        shutil.rmtree(os.path.join(target, name), ignore_errors=True)
    for relative, data in content.items():
        path = os.path.join(target, relative)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as handle:
            handle.write(data)
    os.makedirs(os.path.join(target, ".metadata"), exist_ok=True)
    with open(os.path.join(target, ".metadata", "metadata.json"), "w", encoding="utf-8", newline="\n") as handle:
        json.dump(metadata, handle, indent=2)
    picture = "thumbnail_techres.png" if "techres" in metadata["id"] else "thumbnail.png"
    for path in (os.path.join(target, ".metadata", "thumbnail.png"), os.path.join(target, "thumbnail.png")):
        shutil.copyfile(os.path.join(TOOLS, picture), path)


def metadata(name, mod_id, description, relationships):
    return {"name": name, "id": mod_id, "version": VERSION, "picture": "thumbnail.png", "game_id": "victoria3",
            "supported_game_version": "1.15.*", "short_description": description,
            "tags": ["Technologies", "Gameplay"], "relationships": relationships,
            "game_custom_data": {"multiplayer_synchronized": True}}


# ---------------------------------------------------------------- Pruefung gegen die Spieldaten
def code(content, folder=""):
    return "\n".join(re.sub(r"#[^\n]*", "", data.decode("utf-8-sig")) for name, data in content.items()
                     if name.startswith(folder) and name.endswith(".txt"))


def database(sources, folder):
    found = set()
    for root in sources:
        for path in glob.glob(os.path.join(root, "common", folder, "*.txt")):
            with open(path, encoding="utf-8-sig", errors="replace") as handle:
                found |= set(re.findall(r"^(?:[A-Z_]+:)?([A-Za-z0-9_\-]+)\s*=\s*\{",
                                        re.sub(r"#[^\n]*", "", handle.read()), re.M))
    return found


def check(label, content, sources):
    text = code(content)
    problems = {}
    techs = database(sources, r"technology\technologies")
    techs |= set(re.findall(r"^([\w\-]+) = \{", code(content, "common/technology/"), re.M))
    owned = set(re.findall(r"^\t\t(building_\w+)$", code(content, "common/company_types/"), re.M))
    problems["unbekannte Gebaeude"] = owned - database(sources, "buildings")
    regions = set(re.findall(r"s:(STATE_\w+)", code(content, "common/company_types/")))
    known_regions = set()
    for path in glob.glob(os.path.join(GAME, "map_data", "state_regions", "*.txt")):
        with open(path, encoding="utf-8-sig", errors="replace") as handle:
            known_regions |= set(re.findall(r"^(STATE_\w+)\s*=", handle.read(), re.M))
    problems["unbekannte Regionen"] = regions - known_regions
    used = set(re.findall(r"(?:has_technology_researched|is_researching_technology) = ([\w\-]+)", text))
    used |= set(re.findall(r"(?:\btechnology|\bTECH) = ([\w\-]+)", text))
    problems["unbekannte Technologien"] = used - techs - {"any", "$TECH$", "scope"}
    problems["unbekannte Gesetze"] = set(re.findall(r"law_type:(\w+)", text)) - database(sources, "laws")
    injected = set(re.findall(r"^INJECT:(\w+)", text, re.M))
    known = database(sources, "laws") | database(sources, "static_modifiers")
    problems["INJECT ohne Ziel"] = injected - known
    defined = set(re.findall(r"^(pf_[\w\-]+) = \{", text, re.M))
    calls = set(re.findall(r"\b(pf_[a-z_]+) = yes", text))
    problems["fehlende Effekte oder Trigger"] = calls - defined
    for name, data in content.items():
        if name.endswith((".txt", ".gui")):
            body = re.sub(r'"[^"\n]*"', '""', data.decode("utf-8-sig"))
            body = re.sub(r"#[^\n]*", "", body)
            if body.count("{") != body.count("}"):
                problems.setdefault("Klammern", set()).add(name)
    for language in ("english", "german"):
        loc = "".join(data.decode("utf-8-sig") for name, data in content.items()
                      if name.endswith(f"_l_{language}.yml"))
        keys = set(re.findall(r"localization_key = (\w[\w\-]*)", text))
        problems["fehlende Texte " + language] = {k for k in keys if not re.search(rf"^ {re.escape(k)}:", loc, re.M)}
    icons = set(re.findall(r'"(gfx/[^"]+\.dds)"', text))
    problems["fehlende Grafiken"] = {i for i in icons if i not in content
                                    and not any(os.path.isfile(os.path.join(r, i)) for r in sources)}
    bad = {k: sorted(v)[:8] for k, v in problems.items() if v}
    print(f"{label}: {len(content)} Dateien, {len(used - {'any', '$TECH$', 'scope'})} Technologien, "
          f"Probleme: {bad or 'keine'}")
    return not bad


with tempfile.TemporaryDirectory() as temp:
    generate(os.path.join(temp, "basis"), "--basis")
    generate(os.path.join(temp, "voll"))
    base, full = files(os.path.join(temp, "basis")), files(os.path.join(temp, "voll"))

assert not set(base) - set(full), f"Dateien nur in der Hauptmod: {sorted(set(base) - set(full))}"
patch = {name: data for name, data in full.items() if base.get(name) != data}

cmf = [GAME, os.path.join(WORKSHOP, "3385002128")]
ok = check("Hauptmod ohne Tech & Res", base, cmf)
ok &= check("Hauptmod mit Zusatz", {**base, **patch}, cmf + [os.path.join(WORKSHOP, "3472248460")])
assert ok, "Pruefung fehlgeschlagen, nichts geschrieben"
assert {**base, **patch} == full
# Der Zusatz darf nur Technologielisten und deren Texte enthalten
allowed = ("common/scripted_effects/", "common/scripted_triggers/", "common/customizable_localization/", "localization/")
assert all(name.startswith(allowed) for name in patch), sorted(patch)

suffix, test = ("", "") if RELEASE else ("_test", " (Test)")
store(TARGET_BASE, base, metadata(
    "[1.15] Three Frontiers" + test, "three_frontiers" + suffix,
    "Research on the side: extra slots per tech category, a research budget and events.", [CMF]))
store(TARGET_PATCH, patch, metadata(
    "[1.15] Three Frontiers - Tech & Res" + test, "three_frontiers_techres" + suffix,
    "Adds all Tech & Res technologies to the side slots.",
    [CMF, TECHRES, {"rel_type": "dependency", "id": "three_frontiers" + suffix,
                    "display_name": "[1.15] Three Frontiers" + test, "resource_type": "mod", "version": "1.*"}]))
print("Hauptmod:", TARGET_BASE)
print("Zusatz:  ", TARGET_PATCH, f"({len(patch)} Dateien)")
for name in sorted(patch):
    if "localization/" not in name or "/english/" in name:
        print("   ", name)
