"""Statische Pruefung der erzeugten Mod."""
import glob
import re
import runpy
import sys

root = sys.argv[1]
text = "\n".join(re.sub(r"#[^\n]*", "", open(p, encoding="utf-8-sig").read())
                 for p in glob.glob(root + "/common/**/*.txt", recursive=True))
defined = set(re.findall(r"^(pf_[\w\-]+) = \{", text, re.M))
calls = set(re.findall(r"\b(pf_[a-z_]+) = yes", text)) | set(re.findall(r"\b(pf_toggle|pf_add_progress) = \{", text))
print("fehlende Effekte/Trigger:", sorted(calls - defined))
print("Klammern:", text.count("{"), text.count("}"))

gen = runpy.run_path(root + "/tools/build_mod.py")
techs, ok = gen["techs"], gen["researchable"]
refs = set(re.findall(r"(?:has_technology_researched|is_researching_technology) = ([\w\-]+)", text)) - {"any", "$TECH$"}
print("unbekannte Technologien:", sorted(refs - set(techs)))

# Ist jede Technologie ueber ihre Voraussetzungen erreichbar?
done = {k for k, v in techs.items() if k not in ok}
while True:
    new = {k for k in ok if k not in done and all(n in done for n in ok[k]["needs"] if n in techs)}
    if not new:
        break
    done |= new
print("nicht erreichbar:", sorted(set(ok) - done))
print("unbekannte Voraussetzungen:", sorted({n for v in ok.values() for n in v["needs"] if n not in techs}))
print("nicht erforschbar markiert:", sorted(k for k in techs if k not in ok))

for lang in ("german", "english"):
    loc = "".join(open(p, encoding="utf-8-sig").read() for p in glob.glob(f"{root}/localization/**/*{lang}.yml", recursive=True))
    keys = set(re.findall(r"localization_key = (\w[\w\-]*)", text))
    gui = open(root + "/gui/00_pf_technology.gui", encoding="utf-8-sig").read()
    keys |= set(re.findall(r'(?:text|tooltip) = "(PF_\w+)"', gui))
    print(lang, "fehlende Texte:", sorted(k for k in keys if not re.search(rf"^ {re.escape(k)}:", loc, re.M)))
