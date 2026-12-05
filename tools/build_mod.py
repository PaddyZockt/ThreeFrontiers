"""Erzeugt die Mod "Three Frontiers" aus den installierten Spieldateien.

Nach Updates von Victoria 3, Tech & Res oder Kuromi's AI erneut ausfuehren.
"""
import glob
import json
import os
import re

GAME = r"D:\Steam\steamapps\common\Victoria 3\game"
WORKSHOP = r"D:\Steam\steamapps\workshop\content\529340"
# "python build_mod.py --release" baut den sauberen Upload-Ordner, sonst die Entwicklungsfassung
import shutil
import sys

RELEASE = "--release" in sys.argv
# "--basis" baut die Fassung ohne Tech & Res; "--out=ORDNER" lenkt die Ausgabe um (siehe build_variants.py)
VANILLA = "--basis" in sys.argv
CUSTOM_OUT = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--out=")), None)
EVENT_ICON = "gfx/interface/icons/event_icons/event_newspaper.dds"  # aus dem Grundspiel, in beiden Fassungen
VERSION = "1.2.1"  # Patchnotes: release/patchnotes_<Version>.txt
OUT = os.path.expanduser(r"~\Documents\Paradox Interactive\Victoria 3\mod" + "\\"
                         + ("ThreeFrontiers" if RELEASE else "Parallelforschung"))
if CUSTOM_OUT:
    OUT = CUSTOM_OUT
elif RELEASE:
    sys.exit("Upload-Ordner nur noch ueber tools/build_variants.py --release bauen")
if RELEASE and not CUSTOM_OUT:
    # Nur im Upload-Ordner: alte erzeugte Dateien vollstaendig ersetzen
    assert os.path.basename(OUT) == "ThreeFrontiers"
    for folder in (".metadata", "common", "events", "gfx", "gui", "localization"):
        shutil.rmtree(os.path.join(OUT, folder), ignore_errors=True)

# Reihenfolge wie im Playset
SOURCES = [GAME, WORKSHOP + r"\3385002128", WORKSHOP + r"\3472248460", WORKSHOP + r"\3227982912"]
if VANILLA:
    SOURCES = [GAME, WORKSHOP + r"\3385002128"]
CATEGORIES = ["production", "military", "society"]

SIDE_SHARE = 0.25          # Anteil der Innovation je Nebenslot
MAIN_PENALTY = 0.15        # Abzug im Hauptslot je aktivem Nebenslot
SPREAD_PENALTY = 0.5       # Verbreitung in der Kategorie eines aktiven Nebenslots
STEPS = [2 ** n for n in range(15, -1, -1)]


def strip_comments(text):
    return re.sub(r"#[^\n]*", "", text)


def blocks(text):
    """Liefert (prefix, key, inhalt) fuer alle Bloecke auf oberster Ebene."""
    pos = 0
    head = re.compile(r"(?:([A-Z_]+):)?([A-Za-z0-9_\-]+)\s*=\s*\{")
    while True:
        m = head.search(text, pos)
        if not m:
            return
        depth, i = 1, m.end()
        while depth:
            if i >= len(text):
                raise ValueError("Klammer nicht geschlossen bei " + m.group(2))
            depth += {"{": 1, "}": -1}.get(text[i], 0)
            i += 1
        yield m.group(1), m.group(2), text[m.end():i - 1]
        pos = i


def load_techs():
    techs = {}
    for root in SOURCES:
        for path in sorted(glob.glob(root + r"\common\technology\technologies\*.txt")):
            with open(path, encoding="utf-8-sig", errors="replace") as handle:
                text = strip_comments(handle.read())
            for prefix, key, body in blocks(text):
                fields = dict(re.findall(r"\b(category|era|can_research)\s*=\s*([A-Za-z0-9_]+)", body))
                needs = re.search(r"\bunlocking_technologies\s*=\s*\{([^}]*)\}", body)
                needs = needs.group(1).split() if needs else []
                if prefix and "INJECT" in prefix:
                    if key in techs:
                        techs[key].update(fields)
                        techs[key]["needs"] = sorted(set(techs[key]["needs"] + needs))
                else:
                    techs[key] = dict(fields, needs=needs)
    return techs


def write(relative, content):
    content = content.replace("@EVENT_ICON@", EVENT_ICON)
    if relative.endswith((".txt", ".gui", ".yml")):
        code = strip_comments(content) if not relative.endswith(".yml") else ""
        code = re.sub(r'"[^"\n]*"', '""', code)
        assert code.count("{") == code.count("}"), "Klammern unausgeglichen: " + relative
    path = os.path.join(OUT, relative)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    encoding = "utf-8" if relative.endswith(".json") else "utf-8-sig"
    with open(path, "w", encoding=encoding, newline="\n") as handle:
        handle.write(content)


def chain(entries, indent="\t"):
    """Baut eine if / else_if Kette aus (bedingung, effekt)."""
    out = []
    for index, (condition, effect) in enumerate(entries):
        word = "if" if index == 0 else "else_if"
        out.append(f"{indent}{word} = {{ limit = {{ {condition} }} {effect} }}")
    return "\n".join(out)


techs = load_techs()
# Die eigene Technologie zaehlt wie jede andere: auch sie kann in einem Nebenslot erforscht werden
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import universities
techs[universities.TECH] = dict(universities.TECH_DATA)
researchable = {k: v for k, v in techs.items()
                if v.get("category") in CATEGORIES and v.get("can_research") != "no"}
by_cat = {c: sorted(k for k, v in researchable.items() if v["category"] == c) for c in CATEGORIES}
proto = by_cat
all_proto = [(k, c) for c in CATEGORIES for k in proto[c]]
for c in CATEGORIES:
    assert proto[c], "Keine Technologien fuer " + c

# ---------------------------------------------------------------- Trigger
triggers = ["# Automatisch erzeugt von build_mod.py"]
for c in CATEGORIES:
    lines = "\n".join(f"\t\tis_researching_technology = {k}" for k in by_cat[c])
    triggers.append(f"pf_main_is_{c} = {{\n\tOR = {{\n{lines}\n\t}}\n}}")
    triggers.append(
        f"pf_slot_{c}_active = {{\n\thas_variable = pf_slot_{c}\n"
        f"\thas_variable = pf_main\n\tis_researching_technology = any\n\tNOT = {{ var:pf_main = flag:{c} }}\n}}")
selected = "\n".join(
    f"\t\tAND = {{ has_variable = pf_slot_{c} var:pf_slot_{c} = scope:tech }}" for c in CATEGORIES)
triggers.append(f"pf_tech_is_selected = {{\n\tOR = {{\n{selected}\n\t}}\n}}")
write("common/scripted_triggers/pf_triggers.txt", "\n\n".join(triggers) + "\n")

# ---------------------------------------------------------------- Effekte
effects = ["# Automatisch erzeugt von build_mod.py"]

effects.append("""pf_set_main = {
	if = {
		limit = { has_variable = pf_main }
		remove_variable = pf_main
	}
	if = {
		limit = { is_researching_technology = any }
		if = {
			limit = { pf_main_is_production = yes }
			set_variable = { name = pf_main value = flag:production }
		}
		else_if = {
			limit = { pf_main_is_military = yes }
			set_variable = { name = pf_main value = flag:military }
		}
		else = {
			set_variable = { name = pf_main value = flag:society }
		}
	}
}""")

effects.append("""pf_toggle = {
	if = {
		limit = { has_variable = pf_slot_$CAT$ var:pf_slot_$CAT$ = flag:$TECH$ }
		remove_variable = pf_slot_$CAT$
	}
	else = {
		set_variable = { name = pf_slot_$CAT$ value = flag:$TECH$ }
	}
}""")

effects.append("pf_toggle_slot = {\n" + chain(
    [(f"scope:tech = flag:{k}", f"pf_toggle = {{ TECH = {k} CAT = {c} }}") for k, c in all_proto]
) + "\n\tpf_update = yes\n}")

for c in CATEGORIES:
    effects.append(f"pf_cleanup_{c} = {{\n\tif = {{\n\t\tlimit = {{ has_variable = pf_slot_{c} }}\n" + chain(
        [(f"var:pf_slot_{c} = flag:{k} has_technology_researched = {k}",
          f"remove_variable = pf_slot_{c}") for k in proto[c]], "\t\t") + "\n\t}\n}")

effects.append("pf_cleanup_all = {\n" + "".join(f"\tpf_cleanup_{c} = yes\n" for c in CATEGORIES) + "}")

update = ["pf_update = {", "\tpf_set_main = yes"]
update.append("\tset_variable = { name = pf_count value = 0 }")
for c in CATEGORIES:
    update.append(
        f"\tif = {{ limit = {{ pf_slot_{c}_active = yes }} change_variable = {{ name = pf_count add = 1 }} }}")


def keep_modifier(name, wanted):
    return (f"\tif = {{ limit = {{ {wanted} NOT = {{ has_modifier = {name} }} }} "
            f"add_modifier = {{ name = {name} }} }}\n"
            f"\telse_if = {{ limit = {{ has_modifier = {name} NOT = {{ {wanted} }} }} "
            f"remove_modifier = {name} }}")


for c in CATEGORIES:
    update.append(keep_modifier(f"pf_spread_{c}", f"pf_slot_{c}_active = yes"))
update.append(keep_modifier("pf_main_penalty_1", "var:pf_count = 1"))
update.append(keep_modifier("pf_main_penalty_2", "var:pf_count >= 2"))
update.append(
    "\tif = {\n\t\tlimit = { has_variable = pf_budget OR = { NOT = { has_variable = pf_budget_slots } "
    "NOT = { var:pf_budget_slots = var:pf_count } } }\n"
    "\t\tset_variable = { name = pf_budget_slots value = var:pf_count }\n"
    "\t\tpf_budget_apply = yes\n\t}")
update.append("\tremove_variable = pf_count\n}")
effects.append("\n".join(update))

add = ["pf_add_progress = {"]
for step in STEPS:
    add.append(
        f"\tif = {{\n\t\tlimit = {{ var:pf_amount >= {step} NOT = {{ has_technology_researched = $TECH$ }} }}\n"
        f"\t\tadd_technology_progress = {{ progress = {step} technology = $TECH$ }}\n"
        f"\t\tchange_variable = {{ name = pf_amount subtract = {step} }}\n\t}}")
add.append("}")
effects.append("\n".join(add))

for c in CATEGORIES:
    effects.append(
        f"pf_grant_{c} = {{\n\tif = {{\n\t\tlimit = {{ pf_slot_{c}_active = yes }}\n"
        f"\t\tset_variable = {{ name = pf_amount value = pf_tick_progress_{c} }}\n"
        f"\t\tif = {{ limit = {{ has_variable = pf_rest_{c} }} change_variable = {{ name = pf_amount add = var:pf_rest_{c} }} }}\n" + chain(
            [(f"var:pf_slot_{c} = flag:{k}", f"pf_add_progress = {{ TECH = {k} }}") for k in proto[c]],
            "\t\t")
        + "\n\t\tif = { limit = { var:pf_amount < 1 } set_variable = { name = pf_rest_"
        + c + " value = var:pf_amount } }"
        + "\n\t\tremove_variable = pf_amount\n\t}\n}")



def era_number(key):
    return int(researchable[key]["era"].split("_")[1])


def available(key):
    """Trigger: Technologie ist fuer das Land jetzt erforschbar."""
    needs = "".join(f" has_technology_researched = {n}" for n in researchable[key]["needs"] if n in techs)
    return f"NOT = {{ has_technology_researched = {key} }}{needs}"


def clause(key):
    """Wie available(), mit AND nur wenn es mehr als eine Bedingung gibt."""
    condition = available(key)
    return f"AND = {{ {condition} }}" if "has_technology_researched = " in condition.split("}", 1)[1] else condition


# Die KI waehlt zufaellig aus der fruehesten Epoche, in der etwas erforschbar ist
for c in CATEGORIES:
    pick = [f"pf_ai_pick_{c} = {{",
            f"\tif = {{\n\t\tlimit = {{ NOT = {{ has_variable = pf_slot_{c} }} NOT = {{ AND = {{ has_variable = pf_main var:pf_main = flag:{c} }} }} }}"]
    for index, era in enumerate(sorted({era_number(k) for k in by_cat[c]})):
        keys = [k for k in by_cat[c] if era_number(k) == era]
        any_of = "\n".join(f"\t\t\t\t{clause(k)}" for k in keys)
        pick.append(f"\t\t{'if' if index == 0 else 'else_if'} = {{\n"
                    f"\t\t\tlimit = {{ OR = {{\n{any_of}\n\t\t\t}} }}\n\t\t\trandom_list = {{")
        for k in keys:
            pick.append(f"\t\t\t\t1 = {{ trigger = {{ {available(k)} }} "
                        f"set_variable = {{ name = pf_slot_{c} value = flag:{k} }} }}")
        pick.append("\t\t\t}\n\t\t}")
    pick.append("\t}\n}")
    effects.append("\n".join(pick))

free = ["# Automatisch erzeugt von build_mod.py"]
for c in CATEGORIES:
    options = "\n".join(f"\t\t{clause(k)}" for k in by_cat[c])
    free.append(f"pf_slot_{c}_free = {{\n\tNOT = {{ has_variable = pf_slot_{c} }}\n"
                f"\tNOT = {{ pf_main_is_{c} = yes }}\n\tNOT = {{ has_variable = pf_auto_{c} }}\n\tOR = {{\n{options}\n\t}}\n}}")
write("common/scripted_triggers/pf_alert_triggers.txt", "\n\n".join(free) + "\n")
write("common/alert_types/pf_alerts.txt", """pf_free_slot_alert = {
	script_context = player_country
	texture = "gfx/interface/icons/alert_icons/has_no_research.dds"

	valid = {
		is_researching_technology = any
		OR = {
""" + "".join(f"\t\t\tpf_slot_{c}_free = yes\n" for c in CATEGORIES) + """		}
	}

	type = alert
	color = green
}
""")

effects.append("pf_month = {\n\tpf_dev_init = yes\n\tpf_set_main = yes\n\tpf_cleanup_all = yes\n" +
               "\tif = { limit = { has_variable = pf_budget } pf_budget_apply = yes }\n" +
               "\tif = {\n\t\tlimit = { is_ai = yes is_researching_technology = any }\n" +
               "".join(f"\t\tpf_ai_pick_{c} = yes\n" for c in CATEGORIES) +
               "\t}\n}")

wants_pick = " ".join(
    f"AND = {{ has_variable = pf_auto_{c} NOT = {{ has_variable = pf_slot_{c} }} }}" for c in CATEGORIES)
effects.append("pf_tick = {\n\tpf_budget_check_debt = yes\n\tpf_update = yes\n" +
               "\tif = {\n\t\tlimit = { is_ai = no is_researching_technology = any OR = { " + wants_pick + " } }\n" +
               "".join(f"\t\tif = {{ limit = {{ has_variable = pf_auto_{c} }} pf_ai_pick_{c} = yes }}\n"
                       for c in CATEGORIES) +
               "\t\tpf_update = yes\n\t}\n" +
               "".join(f"\tpf_grant_{c} = yes\n" for c in CATEGORIES) + "}")
write("common/scripted_effects/pf_effects.txt", "\n\n".join(effects) + "\n")

# ---------------------------------------------------------------- Werte, Modifikatoren, Ereignisse
values = []
for c in CATEGORIES:
    values.append(f"""pf_weekly_progress_{c} = {{
	value = country_innovation
	max = modifier:country_weekly_innovation_max_add # Obergrenze des Spiels samt aller Boni
	multiply = pf_side_share
	multiply = 1.0833 # vier Takte je 30 Tage
	multiply = pf_speed_{c}
}}

# Forschungsgeschwindigkeit wie bei der Hauptforschung, aber ohne die eigene Bremse
pf_speed_{c} = {{
	value = 1
	add = modifier:country_tech_research_speed_mult
	add = modifier:country_{c}_tech_research_speed_mult
	if = {{ limit = {{ has_modifier = pf_main_penalty_1 }} add = {MAIN_PENALTY:.2f} }}
	if = {{ limit = {{ has_modifier = pf_main_penalty_2 }} add = {MAIN_PENALTY * 2:.2f} }}
	min = 0
}}""")
values.append(f"""pf_side_share = {{
	value = {SIDE_SHARE}
	add = modifier:country_pf_side_slot_add
}}""")
write("common/script_values/pf_values.txt", "\n\n".join(values) + "\n")
write("common/script_values/pf_tick_values.txt",
      "# Spieler: ein Wochentakt. KI: ein Takt je Monat mit der Menge von vier Wochen.\n" + "\n\n".join(
          f"pf_tick_progress_{c} = {{\n\tvalue = pf_weekly_progress_{c}\n"
          f"\tif = {{\n\t\tlimit = {{ is_ai = yes }}\n\t\tmultiply = 4\n\t}}\n}}" for c in CATEGORIES) + "\n")

icon = "gfx/interface/icons/timed_modifier_icons/modifier_lightbulb_positive.dds"
mods = []
for count in (1, 2):
    mods.append(f"pf_main_penalty_{count} = {{\n\ticon = {icon}\n"
                f"\tcountry_tech_research_speed_mult = -{MAIN_PENALTY * count:.2f}\n}}")
for c in CATEGORIES:
    mods.append(f"pf_spread_{c} = {{\n\ticon = {icon}\n"
                f"\tcountry_{c}_tech_spread_mult = -{SPREAD_PENALTY}\n}}")
write("common/static_modifiers/pf_modifiers.txt", "\n\n".join(mods) + "\n")

has_slot = " ".join(f"has_variable = pf_slot_{c} has_variable = pf_auto_{c}" for c in CATEGORIES)
has_slot += " has_variable = pf_budget"
write("common/on_actions/pf_on_actions.txt", f"""# Jedes Land plant monatlich vier Wochentakte fuer sich selbst.
# Die Variable pf_planned (laeuft nach 25 Tagen ab) verhindert jede Mehrfachplanung.
on_monthly_pulse_country = {{
	on_actions = {{ pf_plan_month }}
}}

pf_plan_month = {{
	trigger = {{
		NOT = {{ has_variable = pf_planned }}
		OR = {{ {has_slot} AND = {{ is_ai = yes is_researching_technology = any }} }}
	}}
	effect = {{
		set_variable = {{ name = pf_planned days = 25 }}
		pf_month = yes
		pf_tick = yes
		# Nur Spieler bekommen die weiteren Wochentakte
		if = {{
			limit = {{ is_ai = no }}
			trigger_event = {{ on_action = pf_week_tick days = 7 }}
			trigger_event = {{ on_action = pf_week_tick days = 14 }}
			trigger_event = {{ on_action = pf_week_tick days = 21 }}
		}}
	}}
}}

pf_week_tick = {{
	trigger = {{ is_ai = no OR = {{ {has_slot} }} }}
	effect = {{ pf_tick = yes }}
}}

# Alter Name aus 0.14-0.22: bleibt leer, damit vorgemerkte Ereignisse alter Spielstaende nichts tun
pf_weekly = {{
}}

on_research_technology_started = {{
	on_actions = {{ pf_on_change }}
}}

on_acquired_technology = {{
	on_actions = {{ pf_on_change }}
}}

pf_on_change = {{
	trigger = {{ OR = {{ {has_slot} }} }}
	effect = {{
		pf_cleanup_all = yes
		pf_update = yes
	}}
}}
""")

write("common/scripted_guis/pf_sguis.txt", """pf_select_sgui = {
	scope = country
	saved_scopes = { tech }
	is_shown = { NOT = { pf_tech_is_selected = yes } }
	effect = { pf_toggle_slot = yes }
}

pf_selected_sgui = {
	scope = country
	saved_scopes = { tech }
	is_shown = { pf_tech_is_selected = yes }
	effect = { pf_toggle_slot = yes }
}
""" + "".join(f"""
pf_selected_{c}_sgui = {{
	scope = country
	saved_scopes = {{ tech }}
	is_shown = {{ has_variable = pf_slot_{c} var:pf_slot_{c} = scope:tech }}
}}
""" for c in CATEGORIES))

# ---------------------------------------------------------------- Oberflaeche
with open(GAME + r"\gui\tech_tree.gui", encoding="utf-8-sig") as handle:
    vanilla = handle.read()
start = vanilla.index("type technology = widget")
depth, i = 0, vanilla.index("{", start)
while True:
    if vanilla[i] == "#":
        i = vanilla.index("\n", i)
    depth += {"{": 1, "}": -1}.get(vanilla[i], 0)
    i += 1
    if depth == 0:
        break
widget = vanilla[start:i]
assert "@" not in strip_comments(widget), "tech_tree.gui nutzt lokale Variablen"

SCOPE = "GuiScope.SetRoot(GetPlayer.MakeScope).AddScope('tech', MakeScopeFlag(TechTreeItem.GetKey)).End"


def button(sgui, tooltip, extra, width, content):
    shown = f"GetScriptedGui('{sgui}').IsShown({SCOPE})"
    if extra:
        shown = f"And({extra}, {shown})"
    return f"""
		button = {{
			name = "{sgui}_button"
			using = default_button
			size = {{ {width} 42 }}
			parentanchor = top|right
			position = {{ 0 -24 }}
			visible = "[{shown}]"
			onclick = "[GetScriptedGui('{sgui}').Execute({SCOPE})]"
			tooltip = "{tooltip}"
{content}
		}}
"""


def label(text, extra=""):
    return f"""
			textbox = {{{extra}
				size = {{ 100% 100% }}
				align = center|nobaseline
				text = "{text}"
			}}"""


card_state = "".join(
    label(f"PF_CARD_{c}", f"""
				visible = "[GetScriptedGui('pf_selected_{c}_sgui').IsShown({SCOPE})]\"""")
    for c in CATEGORIES)

buttons = (button("pf_select_sgui", "PF_SELECT_TT", "IsValid(Technology.Research(GetPlayer.Self))",
                  190, label("PF_SELECT"))
           + button("pf_selected_sgui", "PF_SELECTED_TT", "", 320, card_state))
widget = widget[:-1].rstrip() + "\n" + buttons + "\t}"
write("gui/00_pf_technology.gui",
      "# Kopie von 'type technology' aus tech_tree.gui, ergaenzt um die Nebenslot-Knoepfe\n"
      "types pf_technology_types\n{\n\t" + widget + "\n}\n")

# ---------------------------------------------------------------- Universitaets-Kompanien
universities.build(write)
universities.copy_icons(OUT)

# ---------------------------------------------------------------- Texte
TEXTS = {
    "german": {
        "PF_SELECT": "Nebenslot",
        "PF_SELECT_TT": "Diese Technologie nebenbei erforschen (ein Nebenslot je Kategorie). "
                        "Er erhält wöchentlich mindestens 25 % deiner Innovation. Pro aktivem Nebenslot sinkt die "
                        "Hauptforschung um 15 %, die Verbreitung dieser Kategorie wird verringert.",
        "PF_SELECTED_TT": "Im Nebenslot vorgemerkt. Klicken zum Entfernen. Der Slot pausiert, solange die "
                          "Hauptforschung in derselben Kategorie läuft oder nichts erforscht wird.",
        "pf_main_penalty_1": "Parallelforschung: ein Nebenslot",
        "pf_main_penalty_2": "Parallelforschung: zwei Nebenslots",
        "pf_spread_production": "Nebenslot Produktion",
        "pf_spread_military": "Nebenslot Militär",
        "pf_spread_society": "Nebenslot Gesellschaft",
    },
    "english": {
        "PF_SELECT": "Side slot",
        "PF_SELECT_TT": "Research this technology on the side (one side slot per category). It gains at least 25% of "
                        "your innovation every week. Each active side slot slows main research by 15% and "
                        "reduces tech spread in its category.",
        "PF_SELECTED_TT": "Assigned to a side slot. Click to remove. The slot pauses while main research is "
                          "in the same category or nothing is being researched.",
        "pf_main_penalty_1": "Parallel research: one side slot",
        "pf_main_penalty_2": "Parallel research: two side slots",
        "pf_spread_production": "Production side slot",
        "pf_spread_military": "Military side slot",
        "pf_spread_society": "Society side slot",
    },
}
for language, texts in TEXTS.items():
    body = "".join(f' {key}: "{value}"\n' for key, value in texts.items())
    write(f"localization/{language}/pf_l_{language}.yml", f"l_{language}:\n{body}")

# ---------------------------------------------------------------- Info im Tooltip der Technik-Schaltflaeche
custom = ["# Automatisch erzeugt von build_mod.py"]
for c in CATEGORIES:
    entries = [f"\ttext = {{\n\t\ttrigger = {{ NOT = {{ has_variable = pf_slot_{c} }} }}\n"
               f"\t\tlocalization_key = PF_EMPTY\n\t}}"]
    entries += [f"\ttext = {{\n\t\ttrigger = {{ has_variable = pf_slot_{c} var:pf_slot_{c} = flag:{k} }}\n"
                f"\t\tlocalization_key = pf_line_{k}\n\t}}" for k in proto[c]]
    custom.append(f"pf_slot_{c}_line = {{\n\ttype = country\n" + "\n".join(entries) + "\n}")

    states = [
        (f"pf_slot_{c}_active = yes", f"PF_ACTIVE_{c}"),
        (f"has_variable = pf_slot_{c}", "PF_PAUSED"),
        (f"pf_main_is_{c} = yes", "PF_MAIN"),
        ("always = yes", "PF_NONE"),
    ]
    entries, earlier = [], []
    for condition, key in states:
        full = " ".join([f"NOT = {{ {e} }}" for e in earlier] + [condition])
        entries.append(f"\ttext = {{\n\t\ttrigger = {{ {full} }}\n\t\tlocalization_key = {key}\n\t}}")
        earlier.append(condition)
    custom.append(f"pf_slot_{c}_state = {{\n\ttype = country\n" + "\n".join(entries) + "\n}")
    # Leerer Slot im Fenster: die Kategorie der Hauptforschung ist nicht ungenutzt
    custom.append(
        f"pf_slot_{c}_empty = {{\n\ttype = country\n"
        f"\ttext = {{\n\t\ttrigger = {{ pf_main_is_{c} = yes }}\n\t\tlocalization_key = PF_WINDOW_MAIN\n\t}}\n"
        f"\ttext = {{\n\t\ttrigger = {{ NOT = {{ pf_main_is_{c} = yes }} }}\n"
        f"\t\tlocalization_key = PF_WINDOW_EMPTY\n\t}}\n}}")
write("common/customizable_localization/pf_custom_loc.txt", "\n\n".join(custom) + "\n")

INFO_TEXTS = {
    "german": {
        "title": "Nebenslots", "selected": "Gewählt", "production": "Produktion", "military": "Militär", "society": "Gesellschaft",
        "PF_EMPTY": "frei", "week": "pro Woche",
        "PF_PAUSED": "#N (pausiert)#!", "PF_MAIN": "(Hauptforschung)", "PF_NONE": " ",
    },
    "english": {
        "title": "Side slots", "selected": "Selected", "production": "Production", "military": "Military", "society": "Society",
        "PF_EMPTY": "empty", "week": "per week",
        "PF_PAUSED": "#N (paused)#!", "PF_MAIN": "(main research)", "PF_NONE": " ",
    },
}
for language, texts in INFO_TEXTS.items():
    info = {k: v for k, v in texts.items() if k.startswith("PF_")}
    for c in CATEGORIES:
        info[f"PF_ACTIVE_{c}"] = (f"#G (+[GetPlayer.MakeScope.ScriptValue('pf_weekly_progress_{c}')|1] "
                                  f"{texts['week']})#!")
    for k, _ in all_proto:
        info[f"pf_line_{k}"] = (
            f"#variable [GetTechnology('{k}').GetNameNoFormatting]#! "
            f"[GetTechnology('{k}').GetProgress(GetPlayer.Self)|0] / "
            f"[GetTechnology('{k}').GetCost(GetPlayer.Self)|0]")
    info["PF_SLOT_INFO"] = f"#header {texts['title']}#!" + "".join(
        f"\\n{texts[c]}: [GetPlayer.GetCustom('pf_slot_{c}_line')] [GetPlayer.GetCustom('pf_slot_{c}_state')]"
        for c in CATEGORIES)
    for c in CATEGORIES:
        info[f"PF_CARD_{c}"] = f"#G {texts['selected']}#! [GetPlayer.GetCustom('pf_slot_{c}_state')]"
    body = "".join(f' {key}: "{value}"\n' for key, value in info.items())
    write(f"localization/{language}/pf_slots_l_{language}.yml", f"l_{language}:\n{body}")

    # Spieltexte ueberschreiben und die Nebenslot-Info anhaengen
    with open(GAME + rf"\localization\{language}\interfaces_l_{language}.yml", encoding="utf-8-sig") as handle:
        interface = handle.read()
    body = ""
    for key in ("RESEARCHING", "NOT_RESEARCHING"):
        original = re.search(rf'^\s*{key}:\d*\s+"(.*)"', interface, re.M).group(1)
        body += f' {key}: "{original}\\n\\n$PF_SLOT_INFO$"\n'
    write(f"localization/replace/{language}/pf_replace_l_{language}.yml", f"l_{language}:\n{body}")

# ---------------------------------------------------------------- Forschungsfenster
BUTTON = "pf_research_sgui"

# Symbol der Schaltflaeche in der Seitenleiste des Community Mod Framework
write("common/ideologies/pf_sidebar.txt", f"""{BUTTON} = {{
	icon = "gfx/interface/main_hud/tech_btn.dds"
	show_in_list = no
	character_ideology = yes
	country_trigger = {{ always = no }}
	interest_group_leader_trigger = {{ always = no }}
	non_interest_group_leader_trigger = {{ always = no }}
	interest_group_leader_weight = {{ value = 0 }}
	non_interest_group_leader_weight = {{ value = 0 }}
}}
""")

register = f"""if = {{
		limit = {{ NOT = {{ is_target_in_global_variable_list = {{ name = custom_button_list_flag target = flag:{BUTTON} }} }} }}
		add_to_global_variable_list = {{ name = custom_button_list_flag target = flag:{BUTTON} }}
	}}"""
write("common/history/global/pf_global.txt", f"GLOBAL = {{\n\t{register}\n}}\n")
# Damit die Schaltflaeche auch in laufenden Spielstaenden erscheint
write("common/on_actions/pf_register_on_actions.txt",
      f"on_monthly_pulse = {{\n\ton_actions = {{ pf_register_button }}\n}}\n\n"
      f"pf_register_button = {{\n\teffect = {{\n\t{register}\n\t}}\n}}\n")

window_sguis = f"""
{BUTTON} = {{
	scope = country
	is_shown = {{ always = yes }}
	is_valid = {{ always = yes }}
	effect = {{ }}
}}
"""
for c in CATEGORIES:
    window_sguis += f"""
pf_clear_{c}_sgui = {{
	scope = country
	is_shown = {{ has_variable = pf_slot_{c} }}
	effect = {{
		remove_variable = pf_slot_{c}
		pf_update = yes
	}}
}}
"""
for c in CATEGORIES:
    window_sguis += f"""
pf_auto_{c}_sgui = {{
	scope = country
	is_shown = {{ has_variable = pf_auto_{c} }}
	effect = {{
		if = {{
			limit = {{ has_variable = pf_auto_{c} }}
			remove_variable = pf_auto_{c}
		}}
		else = {{
			set_variable = pf_auto_{c}
			if = {{
				limit = {{ is_researching_technology = any }}
				pf_set_main = yes
				pf_ai_pick_{c} = yes
			}}
			pf_update = yes
		}}
	}}
}}
"""

# In dieselbe Datei wie die nachweislich funktionierenden Knopf-Skripte
with open(os.path.join(OUT, "common/scripted_guis/pf_sguis.txt"), encoding="utf-8-sig") as handle:
    card_sguis = handle.read()
write("common/scripted_guis/pf_sguis.txt", card_sguis + window_sguis)


# Name, Fortschritt und Schluessel je Slot kommen ueber eigene Texte (funktioniert wie im Tooltip)
loc_blocks = ["# Automatisch erzeugt von build_mod.py"]
for c in CATEGORIES:
    for part in ("key", "name", "progress"):
        entries = [f"\ttext = {{\n\t\ttrigger = {{ NOT = {{ has_variable = pf_slot_{c} }} }}\n"
                   f"\t\tlocalization_key = PF_BLANK\n\t}}"]
        entries += [f"\ttext = {{\n\t\ttrigger = {{ has_variable = pf_slot_{c} var:pf_slot_{c} = flag:{k} }}\n"
                    f"\t\tlocalization_key = pf_{part}_{k}\n\t}}" for k in proto[c]]
        loc_blocks.append(f"pf_slot_{c}_{part} = {{\n\ttype = country\n" + "\n".join(entries) + "\n}")
write("common/customizable_localization/pf_window_custom_loc.txt", "\n\n".join(loc_blocks) + "\n")

CARD_WIDTH = 504


def slot_card(c):
    is_set = f"GetPlayer.MakeScope.Var('pf_slot_{c}').IsSet"
    scope = "GuiScope.SetRoot(GetPlayer.MakeScope).End"
    clear = f"GetScriptedGui('pf_clear_{c}_sgui').Execute({scope})"
    auto_on = f"GetScriptedGui('pf_auto_{c}_sgui').IsShown({scope})"
    auto = f"GetScriptedGui('pf_auto_{c}_sgui').Execute({scope})"
    technology = f"GetTechnology(GetPlayer.GetCustom('pf_slot_{c}_key'))"
    open_tree = f"InformationPanelBar.OpenPanelTab('tech_tree', '{c}')"

    def action(position, visible, onclick, text, tooltip=""):
        hint = f'\n						tooltip = "{tooltip}"' if tooltip else ""
        return f"""
					button = {{
						using = default_button
						position = {{ {position} 116 }}
						size = {{ 238 30 }}
						visible = "[{visible}]"
						onclick = "[{onclick}]"{hint}

						textbox = {{
							size = {{ 100% 100% }}
							align = center|nobaseline
							text = "{text}"
						}}
					}}
"""

    buttons = (action(10, f"Not({auto_on})", auto, "PF_AUTO_OFF", "PF_AUTO_TT")
               + action(10, auto_on, auto, "PF_AUTO_ON", "PF_AUTO_TT")
               + action(256, is_set, clear, "PF_WINDOW_REMOVE")
               + action(256, f"Not({is_set})", open_tree, "PF_WINDOW_PICK"))
    return f"""
				widget = {{
					size = {{ {CARD_WIDTH} 154 }}
					background = {{
						using = entry_bg_simple
					}}

					### Kopfzeile
					widget = {{
						size = {{ {CARD_WIDTH} 30 }}
						background = {{
							using = entry_fancy_header_colored
							using = dark_area
						}}

						textbox = {{
							size = {{ 100% 100% }}
							align = center|nobaseline
							default_format = "#header"
							text = "PF_WINDOW_{c}"
						}}
					}}

					### Belegter Slot
					widget = {{
						visible = "[{is_set}]"
						position = {{ 0 32 }}
						size = {{ {CARD_WIDTH} 82 }}

						widget = {{
							datacontext = "[{technology}]"
							position = {{ 10 2 }}
							size = {{ 78 78 }}

							icon = {{
								size = {{ 78 78 }}
								texture = "gfx/interface/backgrounds/round_frame_dec.dds"
							}}

							icon = {{
								parentanchor = center
								size = {{ 62 62 }}
								texture = "[Technology.GetTexture]"
								tooltipwidget = {{
									FancyTooltip_Technology_Tech_Tree = {{}}
								}}
							}}
						}}

						textbox = {{
							position = {{ 100 0 }}
							size = {{ 394 28 }}
							align = left|nobaseline
							elide = right
							using = fontsize_large
							text = "PF_WINDOW_NAME_{c}"
						}}

						widget = {{
							datacontext = "[{technology}]"
							position = {{ 100 30 }}
							size = {{ 394 24 }}

							default_progressbar_horizontal = {{
								size = {{ 394 24 }}
								blockoverride "values" {{
									max = "[FixedPointToFloat(Technology.GetCost(GetPlayer.Self))]"
									value = "[FixedPointToFloat(Technology.GetProgress(GetPlayer.Self))]"
								}}
							}}

							textbox = {{
								size = {{ 100% 100% }}
								align = center|nobaseline
								text = "PF_WINDOW_PROGRESS_{c}"
							}}
						}}

						textbox = {{
							position = {{ 100 56 }}
							size = {{ 394 24 }}
							align = left|nobaseline
							text = "PF_CARD_STATE_{c}"
						}}
					}}

					### Freier Slot
					widget = {{
						visible = "[Not({is_set})]"
						position = {{ 0 32 }}
						size = {{ {CARD_WIDTH} 82 }}

						textbox = {{
							position = {{ 12 0 }}
							size = {{ 480 82 }}
							align = center|nobaseline
							text = "PF_WINDOW_EMPTY_{c}"
						}}
					}}
{buttons}
				}}
"""


cards = "".join(slot_card(c) for c in CATEGORIES)
# ---------------------------------------------------------------- Boni
write("common/modifier_type_definitions/pf_modifier_types.txt", """country_pf_side_slot_add = {
	script_only = yes
	decimals = 2
	color = good
	percent = yes
	game_data = { ai_value = 0 }
}
""")

# Bildung: Bonus je Institutionsstufe, abhaengig vom Schulgesetz (wird mit der Stufe multipliziert)
SCHOOL_BONUS = {"law_religious_schools": 0.005, "law_private_schools": 0.0075, "law_public_schools": 0.01}


# INJECT ergaenzt den vorhandenen Block (im Spiel bestaetigt): nur die eigene Zeile eintragen
write("common/laws/zz_pf_education.txt", "\n".join(
    f"INJECT:{law} = {{\n\tinstitution_modifier = {{\n\t\tcountry_pf_side_slot_add = {value}\n\t}}\n}}\n"
    for law, value in SCHOOL_BONUS.items()))

# Eigener Entwicklungsbonus nach BIP pro Kopf, Stufe 0 bis 8 (+0,5 Punkte je Stufe).
# Schwellen und Regeln wie das Entwicklungssystem von Tech & Res, aber unabhaengig davon berechnet.
DEV_UP = [0.7, 1.3, 2.5, 4.8, 7, 11.8, 19.8, 29.8]    # Aufstieg aus Stufe 0..7: BIP pro Kopf darueber
DEV_DOWN = [0.6, 1.1, 2.2, 4.4, 6.6, 11, 19, 29]      # Abstieg aus Stufe 1..8: darunter; auch Startstufe


def dev_chain(values):
    out = [f"\tvalue = {values[0][1]}"]
    for index, (level, value) in enumerate(values[1:]):
        word = "if" if index == 0 else "else_if"
        out.append(f"\t{word} = {{ limit = {{ var:pf_dev_level = {level} }} value = {value} }}")
    return "\n".join(out)


write("common/script_values/pf_development_values.txt",
      "pf_gdp_per_head = {\n\tvalue = gdp\n\tdivide = { value = total_population min = 1 }\n}\n\n"
      # Stufe 8 kann nicht steigen, Stufe 0 nicht fallen
      + "pf_dev_up = {\n" + dev_chain([(8, 1000000)] + list(enumerate(DEV_UP))) + "\n}\n\n"
      + "pf_dev_down = {\n" + dev_chain([(0, -1)] + [(n + 1, v) for n, v in enumerate(DEV_DOWN)]) + "\n}\n")
start = "\n".join(
    f"\t\t{'if' if n == 0 else 'else_if'} = {{ limit = {{ pf_gdp_per_head < {v} }} "
    f"set_variable = {{ name = pf_dev_level value = {n} }} }}" for n, v in enumerate(DEV_DOWN))
write("common/scripted_effects/pf_development_effects.txt", f"""# Erste Einstufung eines Landes
pf_dev_init = {{
	if = {{
		limit = {{ NOT = {{ has_variable = pf_dev_level }} }}
{start}
		else = {{ set_variable = {{ name = pf_dev_level value = 8 }} }}
		pf_dev_apply = yes
	}}
}}

# Hoechstens eine Stufe pro Jahr
pf_dev_step = {{
	if = {{
		limit = {{ NOT = {{ has_variable = pf_dev_level }} }}
		pf_dev_init = yes
	}}
	else_if = {{
		limit = {{ pf_gdp_per_head > pf_dev_up }}
		change_variable = {{ name = pf_dev_level add = 1 }}
		pf_dev_apply = yes
	}}
	else_if = {{
		limit = {{ pf_gdp_per_head < pf_dev_down }}
		change_variable = {{ name = pf_dev_level subtract = 1 }}
		pf_dev_apply = yes
	}}
}}

pf_dev_apply = {{
	if = {{ limit = {{ has_modifier = pf_development }} remove_modifier = pf_development }}
	if = {{
		limit = {{ var:pf_dev_level > 0 }}
		add_modifier = {{ name = pf_development multiplier = var:pf_dev_level }}
	}}
}}
""")
write("common/static_modifiers/pf_development_modifiers.txt",
      "pf_development = {\n\ticon = gfx/interface/icons/timed_modifier_icons/modifier_lightbulb_positive.dds\n"
      "\tcountry_pf_side_slot_add = 0.005\n}\n")
write("common/on_actions/pf_development_on_actions.txt",
      "on_yearly_pulse_country = {\n\ton_actions = { pf_development_yearly }\n}\n\n"
      "pf_development_yearly = {\n\teffect = { pf_dev_step = yes }\n}\n")

# Forschungsetat: Stufe -> (Bonus, Anteil am BIP pro Jahr)
BUDGET = {1: (0.01, 0.001), 2: (0.02, 0.0025), 3: (0.03, 0.0045), 4: (0.05, 0.007)}
write("common/static_modifiers/pf_budget_modifiers.txt", "\n".join(
    f"pf_budget_{n} = {{\n\ticon = gfx/interface/icons/timed_modifier_icons/modifier_lightbulb_positive.dds\n"
    f"\tcountry_pf_side_slot_add = {bonus}\n}}\n" for n, (bonus, _) in BUDGET.items())
    + "\npf_budget_cost = {\n\ticon = gfx/interface/icons/timed_modifier_icons/modifier_coins_negative.dds\n"
      "\tcountry_expenses_add = 1\n}\n")
write("common/script_values/pf_budget_values.txt", "\n".join(
    f"pf_budget_cost_{n} = {{\n\tvalue = gdp\n\tmultiply = {share}\n\tdivide = 52\n\tmultiply = pf_budget_rule_factor\n}}\n"
    for n, (_, share) in BUDGET.items())
    + "\npf_budget_rule_factor = {\n\tvalue = 1\n"
      "\tif = { limit = { OR = { has_game_rule = pf_budget_costs_all_half "
      "AND = { has_game_rule = pf_budget_costs_ai_half is_ai = yes } } } multiply = 0.5 }\n}\n"
    + "\npf_budget_factor = {\n\tvalue = 0\n"
    + "".join(f"\tif = {{ limit = {{ pf_slot_{c}_active = yes }} add = 0.5 }}\n" for c in CATEGORIES)
    + "\tmax = 1\n}\n\n"
    + "\n".join(f"pf_budget_now_{n} = {{\n\tvalue = pf_budget_cost_{n}\n\tmultiply = pf_budget_factor\n}}\n"
                for n in BUDGET))

apply = ["pf_budget_apply = {",
         "\tif = { limit = { has_modifier = pf_budget_cost } remove_modifier = pf_budget_cost }"]
for n in BUDGET:
    wanted = f"has_variable = pf_budget var:pf_budget = {n}"
    apply.append(f"\tif = {{ limit = {{ {wanted} NOT = {{ has_modifier = pf_budget_{n} }} }} "
                 f"add_modifier = {{ name = pf_budget_{n} }} }}\n"
                 f"\telse_if = {{ limit = {{ has_modifier = pf_budget_{n} NOT = {{ AND = {{ {wanted} }} }} }} "
                 f"remove_modifier = pf_budget_{n} }}")
    apply.append(f"\tif = {{ limit = {{ {wanted} pf_budget_any_slot = yes }} "
                 f"add_modifier = {{ name = pf_budget_cost multiplier = pf_budget_now_{n} }} }}")
apply.append("}")
write("common/scripted_triggers/pf_budget_triggers.txt", "pf_budget_any_slot = {\n\tOR = {\n"
      + "".join(f"\t\tpf_slot_{c}_active = yes\n" for c in CATEGORIES) + "\t}\n}\n")
# Die KI spart bei Schulden und gibt als Gross- oder Grossmacht etwas mehr aus
apply.append("""
pf_ai_budget = {
	if = {
		limit = { OR = { taking_loans = yes scaled_debt > 0.25 } }
		if = { limit = { has_variable = pf_budget } remove_variable = pf_budget }
	}
	else_if = {
		limit = { scaled_debt < 0.1 country_rank >= rank_value:major_power }
		set_variable = { name = pf_budget value = 2 }
	}
	else_if = {
		limit = { scaled_debt < 0.1 }
		set_variable = { name = pf_budget value = 1 }
	}
	pf_budget_apply = yes
}""")
write("common/scripted_effects/pf_budget_effects.txt", "\n".join(apply) + "\n")
write("common/on_actions/pf_budget_on_actions.txt", """on_half_yearly_pulse_country = {
	on_actions = { pf_ai_budget_pulse }
}

pf_ai_budget_pulse = {
	trigger = { is_ai = yes is_researching_technology = any }
	effect = { pf_ai_budget = yes }
}
""")

budget_sguis, budget_loc = "", []
for n in range(5):
    selected = "NOT = { has_variable = pf_budget }" if n == 0 else f"has_variable = pf_budget var:pf_budget = {n}"
    action = ("if = { limit = { has_variable = pf_budget } remove_variable = pf_budget }" if n == 0
              else f"set_variable = {{ name = pf_budget value = {n} }}")
    budget_sguis += f"""
pf_budget_set_{n}_sgui = {{
	scope = country
	is_valid = {{ {"always = yes" if n == 0 else "NOT = { taking_loans = yes } NOT = { in_default = yes }"} }}
	effect = {{
		{action}
		pf_set_main = yes
		pf_budget_apply = yes
	}}
}}

pf_budget_is_{n}_sgui = {{
	scope = country
	is_shown = {{ {selected} }}
}}
"""
    budget_loc.append(f"\ttext = {{\n\t\ttrigger = {{ {selected} }}\n\t\tlocalization_key = PF_BUDGET_LINE_{n}\n\t}}")
with open(os.path.join(OUT, "common/scripted_guis/pf_sguis.txt"), encoding="utf-8-sig") as handle:
    existing = handle.read()
write("common/scripted_guis/pf_sguis.txt", existing + budget_sguis)
write("common/customizable_localization/pf_budget_custom_loc.txt",
      "pf_budget_line = {\n\ttype = country\n" + "\n".join(budget_loc) + "\n}\n")

COINS = {1: 0, 2: 1, 3: 2, 4: 3, 5: 4}
bar = ""
for button_no, level in COINS.items():
    scope = "GuiScope.SetRoot(GetPlayer.MakeScope).End"
    texture = ["very_low", "low", "medium", "high", "very_high"][level]
    bar += f"""
							blockoverride "texture_{button_no}" {{
								texture = "gfx/interface/budget/budget_set_{texture}.dds"
							}}
							blockoverride "button_{button_no}_click" {{
								onclick = "[GetScriptedGui('pf_budget_set_{level}_sgui').Execute({scope})]"
								enabled = "[GetScriptedGui('pf_budget_set_{level}_sgui').IsValid({scope})]"
							}}
							blockoverride "tooltip_{button_no}" {{
								tooltip = "PF_BUDGET_TT_{level}"
							}}
							blockoverride "is_selected_visibility_{button_no}" {{
								visible = "[GetScriptedGui('pf_budget_is_{level}_sgui').IsShown({scope})]"
							}}"""

budget_card = f"""
				widget = {{
					size = {{ {CARD_WIDTH} 104 }}
					background = {{
						using = entry_bg_simple
					}}

					widget = {{
						size = {{ {CARD_WIDTH} 30 }}
						background = {{
							using = entry_fancy_header_colored
							using = dark_area
						}}

						textbox = {{
							size = {{ 100% 100% }}
							align = center|nobaseline
							default_format = "#header"
							text = "PF_BUDGET_TITLE"
						}}
					}}

					widget = {{
						position = {{ 0 31 }}
						size = {{ {CARD_WIDTH} 44 }}

						set_level_bar = {{
							parentanchor = center{bar}
						}}
					}}

					textbox = {{
						position = {{ 12 76 }}
						size = {{ 480 26 }}
						align = center|nobaseline
						text = "PF_BUDGET_CURRENT"
					}}
				}}
"""

write("gui/pf_research_window.gui", f"""widget = {{
	name = "pf_research_widget"
	size = {{ 100% 100% }}
	layer = layer_ingame_menu
	visible = "[GetMetaPlayer.GetPlayedOrObservedCountry.IsValid]"

	vbox = {{
		parentanchor = top|left
		layoutpolicy_horizontal = expanding
		layoutpolicy_vertical = expanding
		margin_top = 85

		widget = {{
			layoutpolicy_horizontal = expanding
			layoutpolicy_vertical = expanding

			hbox = {{
				layoutpolicy_horizontal = expanding
				layoutpolicy_vertical = expanding

				pf_research_panel = {{}}

				expand = {{}}
			}}
		}}
	}}

	# Ueber den Hinweis geoeffnetes Fenster schliessen, sobald eine Ansicht des Spiels aufgeht
	widget = {{
		state = {{
			trigger_when = "[Or(InformationPanelBar.IsAnyPanelOpen, MapListPanelManager.IsVisible)]"
			on_finish = "[GetVariableSystem.Clear('com_alert_action')]"
		}}
	}}
}}

types pf_research_types
{{
	type pf_research_panel = default_block_window_two_lines {{
		name = "pf_research_panel"
		visible = "[Or(GetVariableSystem.HasValue('com_open_window', '{BUTTON}'), GetVariableSystem.HasValue('com_alert_action', Localize('alert_pf_free_slot_alert_action')))]"

		blockoverride "animation_state_block" {{
			state = {{
				name = _show
				on_start = "[InformationPanelBar.ClosePanel]"
				on_start = "[MapListPanelManager.CloseCurrentPanel]"
				start_sound = {{
					soundeffect = "event:/SFX/UI/SideBar/technology"
				}}
			}}
		}}

		blockoverride "window_header_name" {{
			text = "PF_WINDOW_TITLE"
		}}

		blockoverride "window_header_name_line_two" {{
			text = "PF_WINDOW_SUBTITLE"
		}}

		blockoverride "header_back_button" {{
			onclick = "[GetVariableSystem.Clear('com_open_window')]"
			onclick = "[GetVariableSystem.Clear('com_alert_action')]"
		}}

		blockoverride "header_close_button" {{
			onclick = "[GetVariableSystem.Clear('com_open_window')]"
			onclick = "[GetVariableSystem.Clear('com_alert_action')]"
		}}

		blockoverride "scrollarea_content" {{
			flowcontainer = {{
				direction = vertical
				parentanchor = hcenter
				spacing = 6
				margin = {{ 0 6 }}

				widget = {{
					size = {{ {CARD_WIDTH} 76 }}
					background = {{
						using = paper_bg
					}}

					textbox = {{
						size = {{ 100% 100% }}
						margin = {{ 10 4 }}
						multiline = yes
						align = center|nobaseline
						text = "PF_WINDOW_SUMMARY"
					}}
				}}
{budget_card}{cards}
				button = {{
					using = default_button
					size = {{ 320 32 }}
					parentanchor = hcenter
					onclick = "[InformationPanelBar.OpenPanelCycleTabs('tech_tree', 'production|military|society')]"

					textbox = {{
						size = {{ 100% 100% }}
						align = center|nobaseline
						text = "PF_WINDOW_TREE"
					}}
				}}
			}}
		}}
	}}
}}
""")
write("gui/scripted_widgets/pf_scripted_widgets.txt", "gui/pf_research_window.gui = pf_research_widget\n")

WINDOW_TEXTS = {
    "german": {
        BUTTON: BUTTON,
        BUTTON + "_desc": "Nebenslots",
        BUTTON + "_tooltip": "Übersicht über deine Forschungs-Nebenslots",
        "PF_WINDOW_TITLE": "Parallelforschung", "PF_WINDOW_EMPTY": "Dieser Nebenslot ist frei.",
        "PF_WINDOW_MAIN": "Hier läuft gerade deine Hauptforschung.",
        "PF_WINDOW_REMOVE": "Entfernen", "PF_WINDOW_PICK": "Technologie wählen",
        "PF_WINDOW_SUBTITLE": "Forschungs-Nebenslots",
        "PF_WINDOW_TREE": "Forschungsbaum öffnen",
        "PF_WINDOW_production": "Produktion", "PF_WINDOW_military": "Militär", "PF_WINDOW_society": "Gesellschaft",
    },
    "english": {
        BUTTON: BUTTON,
        BUTTON + "_desc": "Side slots",
        BUTTON + "_tooltip": "Overview of your research side slots",
        "PF_WINDOW_TITLE": "Parallel research", "PF_WINDOW_EMPTY": "This side slot is empty.",
        "PF_WINDOW_MAIN": "Your main research is working here.",
        "PF_WINDOW_REMOVE": "Remove", "PF_WINDOW_PICK": "Pick technology",
        "PF_WINDOW_SUBTITLE": "Research side slots",
        "PF_WINDOW_TREE": "Open tech tree",
        "PF_WINDOW_production": "Production", "PF_WINDOW_military": "Military", "PF_WINDOW_society": "Society",
    },
}
WINDOW_TEXTS["german"].update({
    "alert_pf_free_slot_alert_name": "Forschungs-Nebenslot frei",
    "alert_pf_free_slot_alert_desc": "Mindestens ein Nebenslot ist unbesetzt, obwohl es etwas zu erforschen gibt.",
    "alert_pf_free_slot_alert_hint": "Wähle im Forschungsbaum eine Technologie für den freien Nebenslot.",
    "alert_pf_free_slot_alert_action": "die Nebenslot-Übersicht",
    "pf_free_slot_alert_setting_name": "Freier Forschungs-Nebenslot",
})
WINDOW_TEXTS["english"].update({
    "alert_pf_free_slot_alert_name": "Research side slot empty",
    "alert_pf_free_slot_alert_desc": "At least one side slot is empty although there is something to research.",
    "alert_pf_free_slot_alert_hint": "Pick a technology for the empty side slot in the tech tree.",
    "alert_pf_free_slot_alert_action": "side slots overview",
    "pf_free_slot_alert_setting_name": "Empty research side slot",
})
write("events/pf_events.txt", """namespace = pf_welcome

pf_welcome.1 = {
	type = country_event
	placement = ROOT

	event_image = {
		video = "unspecific_world_fair"
	}

	on_created_soundeffect = "event:/SFX/UI/Alerts/event_appear"
	icon = "@EVENT_ICON@"

	title = pf_welcome.1.t
	desc = pf_welcome.1.d

	duration = 1

	option = {
		name = pf_welcome.1.a
		default_option = yes
		ai_chance = { base = 100 }
	}
}
""")
welcome = "set_variable = pf_welcomed trigger_event = { id = pf_welcome.1 }"
write("common/history/global/pf_welcome_global.txt",
      f"GLOBAL = {{\n\tevery_country = {{\n\t\t{welcome}\n\t}}\n}}\n")
# Fuer laufende Spielstaende: einmalig beim naechsten Monatswechsel
write("common/on_actions/pf_welcome_on_actions.txt",
      "on_monthly_pulse_country = {\n\ton_actions = { pf_show_welcome }\n}\n\n"
      "pf_show_welcome = {\n\ttrigger = { is_ai = no NOT = { has_variable = pf_welcomed } }\n"
      f"\teffect = {{ {welcome} }}\n}}\n")

WINDOW_TEXTS["german"].update({
    "PF_AUTO_OFF": "Automatik: #N aus#!", "PF_AUTO_ON": "Automatik: #G an#!",
    "PF_AUTO_TT": "Ist die Automatik an, wird ein freier Slot selbst mit einer Technologie aus der niedrigsten offenen Epoche belegt.",
    "pf_welcome.1.t": "Willkommen zur #gold_value Parallelforschung#!",
    "pf_welcome.1.d": "Neben deiner Hauptforschung kannst du jetzt in den anderen Kategorien mitforschen. Das Symbol in der Seitenleiste führt zu deinen Nebenslots. Alles Weitere entdeckst du im Spiel.",
    "pf_welcome.1.a": "Drei Dinge gleichzeitig? Her damit!",
})
WINDOW_TEXTS["english"].update({
    "PF_AUTO_OFF": "Automation: #N off#!", "PF_AUTO_ON": "Automation: #G on#!",
    "PF_AUTO_TT": "When on, an empty slot picks a technology from the lowest open era by itself.",
    "pf_welcome.1.t": "Welcome to #gold_value Parallel Research#!",
    "pf_welcome.1.d": "Besides your main research you can now advance the other categories as well. The sidebar symbol leads to your side slots. Discover the rest in game.",
    "pf_welcome.1.a": "Three things at once? Bring it on!",
})
names = {"german": ["Aus", "Niedrig", "Mittel", "Hoch", "Maximal"],
         "english": ["Off", "Low", "Medium", "High", "Maximum"]}
for language, level_names in names.items():
    german = language == "german"
    extra = {
        "country_pf_side_slot_add": "Anteil je Forschungs-Nebenslot" if german else "Share per research side slot",
        "country_pf_side_slot_add_desc": ("Zusätzlicher Anteil deiner Innovation, den jeder Nebenslot erhält."
                                          if german else "Extra share of your innovation each side slot receives."),
        "pf_budget_cost": "Forschungsetat" if german else "Research budget",
        "pf_development": "Forschung nach Entwicklungsstand" if german else "Research by development level",
        "pf_development_desc": ("Höheres BIP pro Kopf bringt mehr für jeden Nebenslot. Höchstens eine Stufe pro Jahr."
                                if german else
                                "Higher GDP per capita gives every side slot more. At most one level per year."),
        "PF_BUDGET_TITLE": "Forschungsetat" if german else "Research budget",
        "PF_BUDGET_CURRENT": "[GetPlayer.GetCustom('pf_budget_line')]",
        "PF_WINDOW_SUMMARY": (
            "Jeder Nebenslot bekommt #G [GetPlayer.MakeScope.ScriptValue('pf_side_share')|%1]#! deiner Innovation.\\n"
            "Boni auf die Forschungsgeschwindigkeit zählen mit.\\n"
            "Die Hauptforschung wird je Slot um #N 15 %#! langsamer."
            if german else
            "Each side slot receives #G [GetPlayer.MakeScope.ScriptValue('pf_side_share')|%1]#! of your innovation.\\n"
            "Research speed bonuses count as well.\\n"
            "Main research is slowed by #N 15%#! per slot."),
        "pf_welcome.1.d": (
            "Neben deiner Hauptforschung kannst du jetzt in den anderen Kategorien mitforschen. Das Symbol in der "
            "Seitenleiste führt zu deinen Nebenslots. Dort stellst du auch den Forschungsetat ein: Er kostet "
            "laufend Geld und beschleunigt die Nebenslots. Alles Weitere entdeckst du im Spiel."
            if german else
            "Besides your main research you can now advance the other categories as well. The sidebar symbol leads "
            "to your side slots. There you also set the research budget: it costs money every week and speeds up "
            "the side slots. Discover the rest in game."),
    }
    for n, name in enumerate(level_names):
        if n == 0:
            line = f"{name}: kein Bonus, keine Kosten" if german else f"{name}: no bonus, no cost"
        else:
            points = int(BUDGET[n][0] * 100)
            cost = f"@money![GetPlayer.MakeScope.ScriptValue('pf_budget_now_{n}')|D0]"
            full = f"@money![GetPlayer.MakeScope.ScriptValue('pf_budget_cost_{n}')|D0]"
            line = (f"{name}: #G +{points} %#! je Nebenslot, #N {cost}#! pro Woche" if german
                    else f"{name}: #G +{points}%#! per side slot, #N {cost}#! per week")
        extra[f"PF_BUDGET_LINE_{n}"] = line
        extra[f"PF_BUDGET_TT_{n}"] = line if n == 0 else "[GetPlayer.GetCustom('pf_budget_lock')]\\n" + line + (
            f"\\nVolle Kosten bei zwei laufenden Nebenslots: {full}. Ein Slot: halb. Keiner: nichts."
            if german else
            f"\\nFull cost with two running side slots: {full}. One slot: half. None: nothing.")
        if n:
            extra[f"pf_budget_{n}"] = (f"Forschungsetat: {name}" if german else f"Research budget: {name}")
    WINDOW_TEXTS[language].update(extra)
for language, texts in WINDOW_TEXTS.items():
    texts["PF_BLANK"] = " "
    for c in CATEGORIES:
        texts[f"PF_CARD_STATE_{c}"] = f"[GetPlayer.GetCustom('pf_slot_{c}_state')]"
        texts[f"PF_WINDOW_EMPTY_{c}"] = f"[GetPlayer.GetCustom('pf_slot_{c}_empty')]"
        texts[f"PF_WINDOW_NAME_{c}"] = f"[GetPlayer.GetCustom('pf_slot_{c}_name')]"
        texts[f"PF_WINDOW_PROGRESS_{c}"] = f"[GetPlayer.GetCustom('pf_slot_{c}_progress')]"
    for k, _ in all_proto:
        texts[f"pf_key_{k}"] = k
        texts[f"pf_name_{k}"] = f"[GetTechnology('{k}').GetNameNoFormatting]"
        texts[f"pf_progress_{k}"] = (f"[GetTechnology('{k}').GetProgress(GetPlayer.Self)|0] / "
                                     f"[GetTechnology('{k}').GetCost(GetPlayer.Self)|0]")
    body = "".join(f' {key}: "{value}"\n' for key, value in texts.items())
    write(f"localization/{language}/pf_window_l_{language}.yml", f"l_{language}:\n{body}")

# ---------------------------------------------------------------- Schuldenregel und Spielregel
write("common/scripted_effects/pf_debt_effects.txt", """pf_budget_check_debt = {
	if = {
		limit = { has_variable = pf_budget OR = { taking_loans = yes in_default = yes } }
		if = {
			limit = { is_ai = no }
			trigger_event = { id = pf_budget_events.1 }
		}
		remove_variable = pf_budget
		pf_budget_apply = yes
	}
}
""")
write("events/pf_budget_events.txt", """namespace = pf_budget_events

pf_budget_events.1 = {
	type = country_event
	placement = ROOT

	event_image = {
		video = "unspecific_world_fair"
	}

	on_created_soundeffect = "event:/SFX/UI/Alerts/event_appear"
	icon = "@EVENT_ICON@"

	title = pf_budget_events.1.t
	desc = pf_budget_events.1.d

	duration = 1

	option = {
		name = pf_budget_events.1.a
		default_option = yes
		ai_chance = { base = 100 }
	}
}
""")
write("common/game_rules/pf_game_rules.txt", """pf_budget_costs = {
	default = pf_budget_costs_full

	pf_budget_costs_full = {
	}

	pf_budget_costs_ai_half = {
	}

	pf_budget_costs_all_half = {
	}
}
""")

RULE_TEXTS = {
    "german": {
        "rule_pf_budget_costs": "Kosten des Forschungsetats",
        "setting_pf_budget_costs_full": "Volle Kosten",
        "setting_pf_budget_costs_full_desc": "Spieler und KI zahlen den vollen Preis.",
        "setting_pf_budget_costs_ai_half": "KI-Entlastung",
        "setting_pf_budget_costs_ai_half_desc": "Spieler zahlen voll, die KI zahlt die Hälfte.",
        "setting_pf_budget_costs_all_half": "Halbe Kosten",
        "setting_pf_budget_costs_all_half_desc": "Spieler und KI zahlen die Hälfte.",
        "pf_budget_events.1.t": "Forschungsetat nicht mehr bezahlbar",
        "pf_budget_events.1.d": "Die Reserven sind aufgebraucht, das Land lebt auf Kredit. Der Forschungsetat wurde auf Aus gestellt: kein Bonus, keine Kosten. Sobald keine Kredite mehr laufen, kannst du ihn wieder einschalten.",
        "pf_budget_events.1.a": "Dann forschen wir eben bescheidener.",
        "PF_BUDGET_LOCKED": "#N Gesperrt, solange das Land Kredite hat.#!",
    },
    "english": {
        "rule_pf_budget_costs": "Research budget costs",
        "setting_pf_budget_costs_full": "Full cost",
        "setting_pf_budget_costs_full_desc": "Players and AI pay the full price.",
        "setting_pf_budget_costs_ai_half": "AI relief",
        "setting_pf_budget_costs_ai_half_desc": "Players pay in full, the AI pays half.",
        "setting_pf_budget_costs_all_half": "Half cost",
        "setting_pf_budget_costs_all_half_desc": "Players and AI pay half.",
        "pf_budget_events.1.t": "Research budget no longer affordable",
        "pf_budget_events.1.d": "The reserves are gone and the country lives on credit. The research budget has been switched off: no bonus, no cost. You can switch it on again once there are no more loans.",
        "pf_budget_events.1.a": "Then we research more modestly.",
        "PF_BUDGET_LOCKED": "#N Locked while the country has loans.#!",
    },
}
for language, texts in RULE_TEXTS.items():
    texts["PF_BLANK_LOCK"] = " "
    body = "".join(f' {key}: "{value}"\n' for key, value in texts.items())
    write(f"localization/{language}/pf_rules_l_{language}.yml", f"l_{language}:\n{body}")
write("common/customizable_localization/pf_lock_custom_loc.txt", """pf_budget_lock = {
	type = country

	text = {
		trigger = { OR = { taking_loans = yes in_default = yes } }
		localization_key = PF_BUDGET_LOCKED
	}
	text = {
		trigger = { NOT = { taking_loans = yes } NOT = { in_default = yes } }
		localization_key = PF_BLANK_LOCK
	}
}
""")

# ---------------------------------------------------------------- Testhilfe
# VORUEBERGEHEND: vor dem Multiplayer auf False stellen und neu erzeugen
TEST_HELP = "--testhilfe" in sys.argv and not RELEASE  # nie im Upload-Ordner
TESTS = [("law_religious_schools", "Religiöse Schulen"), ("law_private_schools", "Private Schulen"),
         ("law_public_schools", "Öffentliche Schulen"), ("law_no_schools", "Keine Schulen")]
test_files = ["common/decisions/pf_test_decisions.txt"] + [
    f"localization/{language}/pf_test_l_{language}.yml" for language in ("german", "english")]
if TEST_HELP:
    decisions = []
    for law, _ in TESTS:
        level = "" if law == "law_no_schools" else (
            "\n\t\tset_institution_investment_level = { institution = institution_schools level = 3 }")
        decisions.append(
            f"pf_test_{law}_decision = {{\n\tis_shown = {{ is_ai = no }}\n"
            f"\twhen_taken = {{\n\t\tactivate_law = law_type:{law}{level}\n\t}}\n"
            f"\tai_chance = {{ value = 0 }}\n}}")
    decisions.append(
        "pf_test_university_decision = {\n\tis_shown = { is_ai = no }\n"
        "\twhen_taken = {\n\t\tadd_technology_researched = academia\n"
        f"\t\tadd_technology_researched = {universities.TECH}\n"
        "\t\tcapital = { create_building = { building = building_university level = 3 } }\n\t}\n"
        "\tai_chance = { value = 0 }\n}")
    write(test_files[0], "\n\n".join(decisions) + "\n")
    for language, path in zip(("german", "english"), test_files[1:]):
        body = "".join(
            f' pf_test_{law}_decision: "TEST: {name}"\n'
            f' pf_test_{law}_decision_desc: "Nur zum Testen der Parallelforschung. Setzt sofort: {name}'
            f'{"" if law == "law_no_schools" else ", Institutionsstufe 3"}."\n'
            for law, name in TESTS)
        body += (' pf_test_university_decision: "TEST: Universitätsstiftung"\n'
                 ' pf_test_university_decision_desc: "Nur zum Testen. Gibt die Technologie und eine '
                 'Universität Stufe 3 in der Hauptstadtregion."\n')
        write(path, f"l_{language}:\n{body}")
else:
    for path in test_files:
        if os.path.exists(os.path.join(OUT, path)):
            os.remove(os.path.join(OUT, path))

FIN = {
    "etat": "has_variable = pf_budget", "etat_kredit": "has_variable = pf_budget taking_loans = yes",
    "etat_pleite": "has_variable = pf_budget in_default = yes",
    "ohne": "NOT = { has_variable = pf_budget }",
    "ohne_kredit": "NOT = { has_variable = pf_budget } taking_loans = yes",
    "ohne_pleite": "NOT = { has_variable = pf_budget } in_default = yes",
}
fin_path = "common/on_actions/pf_test_finance_on_actions.txt"
if False:  # Zaehlung abgeschlossen
    body = "".join(f"\t\tset_global_variable = {{ name = pf_fin_{k} value = 0 }}\n" for k in FIN)
    body += "\t\tevery_country = {\n\t\t\tlimit = { is_ai = yes is_researching_technology = any }\n"
    body += "".join(f"\t\t\tif = {{ limit = {{ {cond} }} change_global_variable = {{ name = pf_fin_{k} add = 1 }} }}\n"
                    for k, cond in FIN.items())
    body += "\t\t}\n"
    write(fin_path, "on_monthly_pulse = {\n\ton_actions = { pf_test_finance }\n}\n\n"
          "pf_test_finance = {\n\ttrigger = { NOT = { has_global_variable = pf_fin_guard } }\n\teffect = {\n"
          "\t\tset_global_variable = { name = pf_fin_guard days = 25 }\n" + body + "\t}\n}\n")
elif os.path.exists(os.path.join(OUT, fin_path)):
    os.remove(os.path.join(OUT, fin_path))

# ---------------------------------------------------------------- Forschungs-Ereignisse
YEAR = 365
LIGHT = "gfx/interface/icons/timed_modifier_icons/modifier_lightbulb_"

# Befristete Modifikatoren: Name -> (positiv, Wirkungen, Texte)
EV_MODS = {
    "pf_ev_curriculum_reform": (True, {"country_pf_side_slot_add": 0.03, "interest_group_ig_devout_approval_add": -2}, "Lehrplanreform", "Curriculum reform"),
    "pf_ev_curriculum_reform_church": (True, {"country_pf_side_slot_add": 0.03, "interest_group_ig_devout_approval_add": -4}, "Umkämpfte Lehrplanreform", "Contested curriculum reform"),
    "pf_ev_curriculum_old": (False, {"country_pf_side_slot_add": -0.01, "interest_group_ig_devout_approval_add": 1}, "Alte Lehrpläne", "Old curricula"),
    "pf_ev_curriculum_state": (True, {"country_pf_side_slot_add": 0.02}, "Staatlicher Lehrplan", "State curriculum"),
    "pf_ev_free_lab": (True, {"country_pf_side_slot_add": 0.03, "interest_group_ig_intelligentsia_approval_add": 2, "interest_group_ig_landowners_approval_add": -2}, "Freie Labore", "Free laboratories"),
    "pf_ev_free_lab_censored": (True, {"country_pf_side_slot_add": 0.03, "interest_group_ig_intelligentsia_approval_add": 2, "interest_group_ig_landowners_approval_add": -3, "interest_group_ig_armed_forces_approval_add": -2}, "Freiraum trotz Zensur", "Freedom despite censorship"),
    "pf_ev_controlled_lab": (False, {"country_pf_side_slot_add": -0.02, "interest_group_ig_landowners_approval_add": 1}, "Überwachte Labore", "Monitored laboratories"),
    "pf_ev_open_debate": (True, {"country_pf_side_slot_add": 0.02, "interest_group_ig_devout_approval_add": -1}, "Offene Debatte", "Open debate"),
    "pf_ev_scholars_stay": (True, {"country_pf_side_slot_add": 0.01}, "Gehaltene Gelehrte", "Scholars retained"),
    "pf_ev_brain_drain": (False, {"country_pf_side_slot_add": -0.03}, "Gelehrtenabwanderung", "Brain drain"),
    "pf_ev_royal_academy": (True, {"country_pf_side_slot_add": 0.04, "interest_group_ig_landowners_approval_add": 1}, "Königliche Akademie", "Royal academy"),
    "pf_ev_civic_foundation": (True, {"country_pf_side_slot_add": 0.04, "interest_group_ig_intelligentsia_approval_add": 1}, "Bürgerstiftung", "Civic foundation"),
    "pf_ev_academy_declined": (False, {"interest_group_ig_intelligentsia_approval_add": -1}, "Abgelehnte Stiftung", "Foundation declined"),
    "pf_ev_sponsors": (True, {"country_pf_side_slot_add": 0.03, "interest_group_ig_industrialists_approval_add": 2, "interest_group_ig_trade_unions_approval_add": -2}, "Industrielle Geldgeber", "Industrial sponsors"),
    "pf_ev_sponsors_refused": (False, {"interest_group_ig_industrialists_approval_add": -2, "interest_group_ig_trade_unions_approval_add": 1}, "Abgewiesene Geldgeber", "Sponsors turned away"),
    "pf_ev_state_program": (True, {"country_pf_side_slot_add": 0.03}, "Staatsprogramm Forschung", "State research programme"),
    "pf_ev_drafted": (False, {"country_pf_side_slot_add": -0.03, "interest_group_ig_armed_forces_approval_add": 2}, "Eingezogene Forscher", "Drafted researchers"),
    "pf_ev_spared": (True, {"country_pf_side_slot_add": 0.02, "interest_group_ig_armed_forces_approval_add": -2}, "Verschonte Forscher", "Spared researchers"),
    "pf_ev_lasting_find": (True, {"country_pf_side_slot_add": 0.015}, "Folgen einer Entdeckung", "Fruits of a discovery"),
}


def number(value):
    return f"{value:g}"


write("common/static_modifiers/pf_event_modifiers.txt", "\n".join(
    f"{name} = {{\n\ticon = {LIGHT}{'positive' if good else 'negative'}.dds\n"
    + "".join(f"\t{k} = {number(v)}\n" for k, v in effects.items()) + "}\n"
    for name, (good, effects, _, _) in EV_MODS.items()))

# Kosten der Ereignisse: Wochen des hoechsten Etats (Stufe 4), gemessen am BIP
write("common/script_values/pf_event_values.txt", "".join(
    f"# {weeks} Wochen des hoechsten Etats\npf_ev_cost_{name} = {{\n\tvalue = gdp\n\tmultiply = {BUDGET[4][1]}\n\tmultiply = -{weeks}\n\tdivide = 52\n}}\n\n"
    for name, weeks in (("small", 3), ("medium", 6), ("large", 12))))

BOOST = 750
boosts = []
for c in CATEGORIES:
    boosts.append(
        f"pf_boost_{c} = {{\n\tif = {{\n\t\tlimit = {{ pf_slot_{c}_active = yes }}\n" + chain(
            [(f"var:pf_slot_{c} = flag:{k}",
              f"add_technology_progress = {{ progress = {BOOST} technology = {k} }}") for k in proto[c]], "\t\t")
        + "\n\t}\n}")
boosts.append("pf_boost_progress = {\n" + "".join(f"\tpf_boost_{c} = yes\n" for c in CATEGORIES)
              + "\tpf_update = yes\n}")
write("common/scripted_effects/pf_boost_effects.txt", "\n\n".join(boosts) + "\n")
write("common/on_actions/pf_boost_on_actions.txt",
      "pf_boost_now = {\n\teffect = { pf_boost_progress = yes }\n}\n")


def mod(name, years):
    return f"add_modifier = {{ name = {name} days = {years * YEAR} }}"


def pay(size):
    return f"add_treasury = pf_ev_cost_{size}"


MONARCHY = "OR = { has_law_or_variant = law_type:law_monarchy has_law_or_variant = law_type:law_social_monarchy }"
CENSORED = "OR = { has_law_or_variant = law_type:law_censorship has_law_or_variant = law_type:law_outlawed_dissent }"
STATE_CHURCH = "has_law_or_variant = law_type:law_state_religion"
COMMAND = "has_law_or_variant = law_type:law_command_economy"
BROKE = "OR = { taking_loans = yes in_default = yes }"


def option(key, effects, ai, trigger="", costly=False):
    cond = f"\n\t\ttrigger = {{ {trigger} }}" if trigger else ""
    poor = f"\n\t\t\tmodifier = {{ trigger = {{ {BROKE} }} add = -{ai} }}" if costly else ""
    body = "".join(f"\n\t\t{e}" for e in effects)
    return f"\toption = {{\n\t\tname = {key}{cond}{body}\n\t\tai_chance = {{\n\t\t\tbase = {ai}{poor}\n\t\t}}\n\t}}\n"


# Nummer: (Gewicht, Bedingung, Video, Antworten, deutsche Texte, englische Texte)
EVENTS = {
    1: (10, "has_institution = institution_schools", "unspecific_politicians_arguing", [
        option("pf_research.1.a", [mod("pf_ev_curriculum_reform", 4)], 50, f"NOT = {{ {STATE_CHURCH} }}"),
        option("pf_research.1.b", [mod("pf_ev_curriculum_reform_church", 4)], 25, STATE_CHURCH),
        option("pf_research.1.c", [mod("pf_ev_curriculum_old", 3)], 30),
        option("pf_research.1.e", [pay("medium"), mod("pf_ev_curriculum_state", 5)], 30,
               "has_law_or_variant = law_type:law_public_schools", True)],
        ["Streit um die Lehrpläne", "Lehrer, Gelehrte und Geistliche streiten, was an unseren Schulen gelehrt werden soll.",
         "Die Lehre wird erneuert.", "Reform, auch gegen die Staatskirche.", "Es bleibt, wie es ist.", "Ein staatlicher Lehrplan, den wir bezahlen."],
        ["Dispute over the curriculum", "Teachers, scholars and clergy argue about what our schools should teach.",
         "Modernise teaching.", "Reform, even against the state church.", "Leave things as they are.", "A state curriculum, paid by us."]),
    2: (10, "pf_slot_society_active = yes", "europenorthamerica_political_extremism", [
        option("pf_research.2.a", [mod("pf_ev_free_lab", 4)], 40, f"NOT = {{ {CENSORED} }}"),
        option("pf_research.2.b", [mod("pf_ev_free_lab_censored", 4)], 20, CENSORED),
        option("pf_research.2.c", [mod("pf_ev_controlled_lab", 3)], 35),
        option("pf_research.2.e", [mod("pf_ev_open_debate", 4)], 40, "has_law_or_variant = law_type:law_protected_speech")],
        ["Zensur im Labor", "Eine Untersuchung zur Gesellschaft sorgt für Aufsehen. Mächtige Kreise verlangen Kontrolle.",
         "Die Forschung bleibt frei.", "Freiraum, trotz unserer Zensur.", "Die Labore werden überwacht.", "Wir führen die Debatte offen."],
        ["Censorship in the laboratory", "A study of society causes a stir. Powerful circles demand control.",
         "Research stays free.", "Room to work, despite our censorship.", "Monitor the laboratories.", "Hold the debate in the open."]),
    3: (10, "OR = { NOT = { has_variable = pf_budget } var:pf_budget < 2 }", "unspecific_signed_contract", [
        option("pf_research.3.a", [pay("medium"), mod("pf_ev_scholars_stay", 3)], 50, "", True),
        option("pf_research.3.c", [mod("pf_ev_brain_drain", 3)], 40)],
        ["Gelehrte wandern ab", "Im Ausland locken besser bezahlte Stellen. Unsere klügsten Köpfe packen ihre Koffer.",
         "Wir bieten ihnen mehr Geld.", "Reisende soll man nicht aufhalten."],
        ["Scholars are leaving", "Better paid positions beckon abroad. Our brightest minds are packing.",
         "Offer them more money.", "Let them go."]),
    4: (10, "has_variable = pf_budget var:pf_budget >= 3", "votp_monarch_holding_court", [
        option("pf_research.4.a", [pay("large"), mod("pf_ev_royal_academy", 5)], 50, MONARCHY, True),
        option("pf_research.4.b", [pay("large"), mod("pf_ev_civic_foundation", 5)], 50, f"NOT = {{ {MONARCHY} }}", True),
        option("pf_research.4.c", [mod("pf_ev_academy_declined", 3)], 40)],
        ["Eine Akademie für das Land", "Unser Forschungsetat weckt Ehrgeiz: Eine große Stiftung soll die Wissenschaft dauerhaft fördern.",
         "Gründet eine Königliche Akademie!", "Gründet eine Bürgerstiftung!", "Dafür fehlt uns der Wille."],
        ["An academy for the nation", "Our research budget stirs ambition: a great foundation could support science for years.",
         "Found a royal academy!", "Found a civic foundation!", "We lack the will for it."]),
    5: (10, "pf_slot_production_active = yes", "europenorthamerica_capitalists_meeting", [
        option("pf_research.5.a", [mod("pf_ev_sponsors", 4)], 50, f"NOT = {{ {COMMAND} }}"),
        option("pf_research.5.b", [pay("medium"), mod("pf_ev_state_program", 4)], 50, COMMAND, True),
        option("pf_research.5.c", [mod("pf_ev_sponsors_refused", 3)], 30)],
        ["Geldgeber für die Werkbank", "Für unsere Forschung in der Produktion stehen neue Mittel in Aussicht.",
         "Wir nehmen das Angebot der Industriellen an.", "Der Staat zahlt das Programm selbst.", "Wir lehnen ab."],
        ["Backers for the workbench", "New means are on offer for our production research.",
         "Accept the industrialists' offer.", "The state funds the programme itself.", "Decline."]),
    6: (10, "pf_slot_military_active = yes is_at_war = yes", "unspecific_ruler_speaking_to_people", [
        option("pf_research.6.a", [mod("pf_ev_drafted", 2)], 40),
        option("pf_research.6.c", [mod("pf_ev_spared", 2)], 40)],
        ["Rüstungsdruck", "Der Krieg verschlingt Männer. Die Generäle verlangen auch die Forscher.",
         "Die Forscher werden eingezogen.", "Die Labore werden verschont."],
        ["The pressure of war", "The war devours men. The generals demand the researchers too.",
         "Draft the researchers.", "Spare the laboratories."]),
    7: (3, "pf_two_slots_active = yes", "europenorthamerica_gold_prospectors", [
        option("pf_research.7.a", [pay("small"), "custom_tooltip = PF_BOOST_TT", "hidden_effect = { trigger_event = { on_action = pf_boost_now } }"], 50, "", True),
        option("pf_research.7.b", [pay("small"), mod("pf_ev_lasting_find", 8)], 50, "", True),
        option("pf_research.7.c", [], 10, BROKE)],
        ["Zufallsentdeckung", "Zwei unserer Forschungsgruppen sind gemeinsam auf etwas Unerwartetes gestoßen.",
         "Sofort auswerten! (Fortschritt für laufende Nebenslots)", "In Ruhe weiterverfolgen.", "Dafür fehlt uns derzeit das Geld."],
        ["A chance discovery", "Two of our research groups have stumbled on something unexpected together.",
         "Exploit it now! (progress for running side slots)", "Pursue it patiently.", "We cannot afford it at present."]),
}

TWO = [("production", "military"), ("production", "society"), ("military", "society")]
possible = ["pf_two_slots_active = {\n\tOR = {\n" + "".join(
    f"\t\tAND = {{ pf_slot_{a}_active = yes pf_slot_{b}_active = yes }}\n" for a, b in TWO) + "\t}\n}"]
for n, (_, condition, _, _, _, _) in EVENTS.items():
    possible.append(f"pf_event_{n}_possible = {{\n\tNOT = {{ has_variable = pf_event_done_{n} }}\n\t{condition}\n}}")
possible.append("pf_any_event_possible = {\n\tOR = {\n" +
                "".join(f"\t\tpf_event_{n}_possible = yes\n" for n in EVENTS) + "\t}\n}")
write("common/scripted_triggers/pf_event_triggers.txt", "\n\n".join(possible) + "\n")

pick = "pf_pick_research_event = {\n\trandom_list = {\n" + "".join(
    f"\t\t{weight} = {{\n\t\t\ttrigger = {{ pf_event_{n}_possible = yes }}\n"
    f"\t\t\tset_variable = pf_event_done_{n}\n\t\t\ttrigger_event = {{ id = pf_research.{n} }}\n\t\t}}\n"
    for n, (weight, _, _, _, _, _) in EVENTS.items()) + "\t}\n}\n"


def pause(years):
    return "random_list = {\n" + "".join(
        f"\t\t\t\t1 = {{ set_variable = {{ name = pf_event_pause days = {y * YEAR} }} }}\n" for y in years) + "\t\t\t}"


# Erstes Ereignis nach 2 bis 4 Jahren, danach fruehestens alle 5 Jahre
pick += ("\npf_research_event_year = {\n\tif = {\n\t\tlimit = { NOT = { has_variable = pf_event_started } }\n"
         f"\t\tset_variable = pf_event_started\n\t\t{pause((2, 3, 4))}\n\t}}\n"
         "\telse_if = {\n\t\tlimit = { NOT = { has_variable = pf_event_pause } pf_any_event_possible = yes }\n"
         "\t\trandom_list = {\n\t\t\t60 = {\n\t\t\t\tpf_pick_research_event = yes\n"
         f"\t\t\t\t{pause((5, 6, 7))}\n\t\t\t}}\n\t\t\t40 = {{ }}\n\t\t}}\n\t}}\n}}\n")
write("common/scripted_effects/pf_event_effects.txt", pick)

write("common/on_actions/pf_event_on_actions.txt", """on_yearly_pulse_country = {
	on_actions = { pf_research_events_pulse }
}

pf_research_events_pulse = {
	trigger = {
		is_researching_technology = any
		OR = { has_variable = pf_slot_production has_variable = pf_slot_military has_variable = pf_slot_society }
	}
	effect = { pf_research_event_year = yes }
}
""")

def with_default(options):
    """Die letzte immer sichtbare Antwort wird zur Standardantwort."""
    index = max(i for i, text in enumerate(options) if "\n\t\ttrigger = " not in text)
    marked = list(options)
    head, rest = marked[index].split("\n", 2)[:2], marked[index].split("\n", 2)[2]
    marked[index] = "\n".join(head + ["\t\tdefault_option = yes", rest])
    return marked


events = "namespace = pf_research\n"
for n, (_, _, video, options, _, _) in EVENTS.items():
    events += (f"\npf_research.{n} = {{\n\ttype = country_event\n\tplacement = ROOT\n\n"
               f"\tevent_image = {{\n\t\tvideo = \"{video}\"\n\t}}\n\n"
               "\ton_created_soundeffect = \"event:/SFX/UI/Alerts/event_appear\"\n"
               f"\ticon = \"{EVENT_ICON}\"\n\n"
               f"\ttitle = pf_research.{n}.t\n\tdesc = pf_research.{n}.d\n\n\tduration = 3\n\n"
               + "".join(with_default(options)) + "}\n")
write("events/pf_research_events.txt", events)

for index, language in enumerate(("german", "english")):
    texts = {}
    for n, entry in EVENTS.items():
        words = entry[4 + index]
        keys = [re.search(r"name = (\S+)", o).group(1) for o in entry[3]]
        assert len(words) == len(keys) + 2, f"Texte passen nicht zu Ereignis {n}"
        texts[f"pf_research.{n}.t"], texts[f"pf_research.{n}.d"] = words[0], words[1]
        texts.update(zip(keys, words[2:]))
    for name, entry in EV_MODS.items():
        texts[name] = entry[2 + index]
    texts["PF_BOOST_TT"] = ("Jeder laufende Nebenslot erhält sofort #G +750#! Forschungsfortschritt."
                            if language == "german" else
                            "Each running side slot immediately gains #G +750#! research progress.")
    body = "".join(f' {key}: "{value}"\n' for key, value in texts.items())
    write(f"localization/{language}/pf_events_l_{language}.yml", f"l_{language}:\n{body}")

event_tests = ["common/decisions/pf_test_event_decisions.txt"] + [
    f"localization/{language}/pf_test_events_l_{language}.yml" for language in ("german", "english")]
if TEST_HELP:
    write(event_tests[0], "\n".join(
        f"pf_test_event_{n}_decision = {{\n\tis_shown = {{ is_ai = no }}\n"
        f"\twhen_taken = {{ trigger_event = {{ id = pf_research.{n} }} }}\n\tai_chance = {{ value = 0 }}\n}}\n"
        for n in EVENTS))
    for index, (language, path) in enumerate(zip(("german", "english"), event_tests[1:])):
        body = "".join(
            f' pf_test_event_{n}_decision: "TEST Ereignis {n}: {entry[4 + index][0]}"\n'
            f' pf_test_event_{n}_decision_desc: "Nur zum Testen: löst das Ereignis sofort aus, ohne Voraussetzungen."\n'
            for n, entry in EVENTS.items())
        write(path, f"l_{language}:\n{body}")
else:
    for path in event_tests:
        if os.path.exists(os.path.join(OUT, path)):
            os.remove(os.path.join(OUT, path))

# ---------------------------------------------------------------- Wissenschaftspreis und Stipendien
import science

science.build(write, TEST_HELP)
if not TEST_HELP and os.path.exists(os.path.join(OUT, "common/decisions/pf_test_science_decisions.txt")):
    os.remove(os.path.join(OUT, "common/decisions/pf_test_science_decisions.txt"))

# ---------------------------------------------------------------- Texte ueberarbeiten und Sprachen
import sys as _sys

_sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_sys.dont_write_bytecode = True
from texts import TEXTS as FINAL_TEXTS

for index, language in enumerate(("english", "german")):
    seen = set()
    for path in glob.glob(os.path.join(OUT, "localization", f"*{language}*", "**", "*.yml"), recursive=True) + \
            glob.glob(os.path.join(OUT, "localization", "replace", language, "*.yml")):
        with open(path, encoding="utf-8-sig") as handle:
            lines = handle.read().split("\n")
        for number_, line in enumerate(lines):
            found = re.match(r" ([\w.\-]+): ", line)
            if found and found.group(1) in FINAL_TEXTS:
                value = FINAL_TEXTS[found.group(1)][index]
                assert '"' not in value, "Anfuehrungszeichen in " + found.group(1)
                lines[number_] = f' {found.group(1)}: "{value}"'
                seen.add(found.group(1))
        write(os.path.relpath(path, OUT).replace("\\", "/"), "\n".join(lines))
    assert not set(FINAL_TEXTS) - seen, f"Unbekannte Schluessel ({language}): {sorted(set(FINAL_TEXTS) - seen)}"

# Alle uebrigen Spielsprachen bekommen die englischen Texte
OTHERS = ["braz_por", "french", "japanese", "korean", "polish", "russian", "simp_chinese", "spanish", "turkish"]
english_files = glob.glob(os.path.join(OUT, "localization", "english", "*.yml"))
assert english_files
for language in OTHERS:
    for path in english_files:
        with open(path, encoding="utf-8-sig") as handle:
            content = handle.read()
        assert content.startswith("l_english:")
        name = os.path.basename(path).replace("_l_english", f"_l_{language}")
        write(f"localization/{language}/{name}", f"l_{language}:" + content[len("l_english:"):])
    # Die zwei ueberschriebenen Spieltexte behalten die Originalsprache, nur der Anhang ist englisch
    source = glob.glob(GAME + rf"\localization\{language}\**\*interfaces_l_{language}.yml", recursive=True)
    assert source, "Spieltexte fehlen fuer " + language
    with open(source[0], encoding="utf-8-sig") as handle:
        interface = handle.read()
    body = ""
    for key in ("RESEARCHING", "NOT_RESEARCHING"):
        original = re.search(rf'^\s*{key}:\d*\s+"(.*)"', interface, re.M).group(1)
        body += f' {key}: "{original}\\n\\n$PF_SLOT_INFO$"\n'
    write(f"localization/replace/{language}/pf_replace_l_{language}.yml", f"l_{language}:\n{body}")

# ---------------------------------------------------------------- Mod-Erkennung (Community Mod Framework)
# Andere Mods koennen damit fragen, ob Three Frontiers laeuft. zz_ = nach der Datei des Frameworks laden.
write("common/scripted_triggers/zz_three_frontiers_detection.txt",
      "REPLACE_OR_CREATE:three_frontiers_is_active_trigger = {\n\talways = yes\n}\n")

if not TEST_HELP:
    for path in glob.glob(os.path.join(OUT, "localization", "*", "pf_test*.yml")):
        os.remove(path)

write(".metadata/metadata.json", json.dumps({
    "name": "[1.15] Three Frontiers" if RELEASE else "Three Frontiers (Entwicklung)",  # Spielversion mitfuehren
    "id": "three_frontiers" if RELEASE else "three_frontiers_dev",
    "version": VERSION if RELEASE else VERSION + "-dev",
    "picture": "thumbnail.png",
    "game_id": "victoria3",
    "supported_game_version": "1.15.*",
    "short_description": "Research on the side: extra slots per tech category, a research budget and events.",
    "tags": ["Technologies", "Gameplay"],
    "relationships": [r for r in [{
        "rel_type": "dependency",
        "id": "com.github.Victoria-3-Modding-Co-op.Community-Mod-Framework",
        "display_name": "Community Mod Framework",
        "resource_type": "mod",
        "version": "1.*",
    }, {
        "rel_type": "dependency",
        "id": "tech.res",
        "display_name": "[1.15] Tech & Res",
        "resource_type": "mod",
        "version": "1.*",
    }] if not (VANILLA and r["id"] == "tech.res")],
    "game_custom_data": {"multiplayer_synchronized": True},
}, indent=2))

# Der Paradox-Launcher laedt fuer den Steam Workshop das Bild im Hauptordner der Mod hoch
for target in (os.path.join(OUT, ".metadata", "thumbnail.png"), os.path.join(OUT, "thumbnail.png")):
    shutil.copyfile(os.path.join(os.path.dirname(os.path.abspath(__file__)), "thumbnail.png"), target)
print("Ziel:", OUT)
print("Technologien gesamt:", len(techs), "| erforschbar:", {c: len(by_cat[c]) for c in CATEGORIES})
print("In der Mod:", {c: len(proto[c]) for c in CATEGORIES})
print("Beispiele:", {c: proto[c][:4] for c in CATEGORIES})
