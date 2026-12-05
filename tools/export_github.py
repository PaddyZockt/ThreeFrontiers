"""Stellt den Inhalt des GitHub-Repositorys zusammen. Vorher: python -B tools/build_variants.py --release

Nur die hier genannten Dateien gelangen ins Repository (keine Notizen, kein Logo).
"""
import os
import shutil

DEV = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPLOAD = os.path.join(os.path.dirname(DEV), "ThreeFrontiers")
REPO = os.path.expanduser("~/Documents/GitHub/ThreeFrontiers")
TOOLS = ["upload.py", "build_mod.py", "build_variants.py", "texts.py", "universities.py", "science.py", "make_university_icons.py", "check_mod.py", "export_github.py", "make_previews.py",
         "make_thumbnail_merged.py", "make_thumbnail_techres.py", "make_banners.py", "thumbnail.png", "thumbnail_techres.png", "github_readme.md"]

os.makedirs(os.path.join(REPO, "tools"), exist_ok=True)
os.makedirs(os.path.join(REPO, "release"), exist_ok=True)
for name in (".metadata", "common", "events", "gfx", "gui", "localization"):
    shutil.rmtree(os.path.join(REPO, name), ignore_errors=True)
    shutil.copytree(os.path.join(UPLOAD, name), os.path.join(REPO, name))
shutil.copyfile(os.path.join(UPLOAD, "thumbnail.png"), os.path.join(REPO, "thumbnail.png"))
shutil.rmtree(os.path.join(REPO, "techres"), ignore_errors=True)
shutil.copytree(UPLOAD + "TechRes", os.path.join(REPO, "techres"))
for name in TOOLS:
    shutil.copyfile(os.path.join(DEV, "tools", name), os.path.join(REPO, "tools", name))
for name in os.listdir(os.path.join(DEV, "release")):
    if name in ("workshop_beschreibung.txt", "workshop_beschreibung_de.txt", "workshop_beschreibung_techres.txt",
                "workshop_beschreibung_techres_de.txt") or name.startswith("patchnotes_"):
        shutil.copyfile(os.path.join(DEV, "release", name), os.path.join(REPO, "release", name))
shutil.copyfile(os.path.join(DEV, "tools", "github_readme.md"), os.path.join(REPO, "README.md"))
shutil.copytree(os.path.join(DEV, "tools", "wappen"), os.path.join(REPO, "tools", "wappen"), dirs_exist_ok=True)
# Banner der Workshop-Seite: die Beschreibungen verweisen auf diese Adressen
shutil.copytree(os.path.join(DEV, "release", "banner"), os.path.join(REPO, "images"), dirs_exist_ok=True)
with open(os.path.join(REPO, ".gitignore"), "w", newline="\n") as handle:
    handle.write("__pycache__/\ntools/logo_local.png\n")
print("Repository-Inhalt:", REPO)
