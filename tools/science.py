"""Wissenschaftspreis und Auslandsstipendien. Wird von build_mod.py aufgerufen."""
import universities

YEAR = 365
PRIZE_FROM = 1901
PRIZE_INNOVATION = 75       # Mindestinnovation fuer eine Nominierung
PRIZE_YEARS = 5             # Dauer des Preisbonus
PRIZE_PAUSE = 10            # so lange gewinnt ein Land nicht erneut
GRANT_YEARS = 5             # Dauer eines Stipendienprogramms, so lange ist kein neues moeglich
GRANT_BONUS = 0.10
ICON = "gfx/interface/icons/timed_modifier_icons/modifier_lightbulb_positive.dds"
CATEGORIES = ("production", "military", "society")

HOST = """NOT = { this = ROOT }
				NOT = { is_country_type = decentralized }
				country_innovation > ROOT.country_innovation
				any_scope_state = { any_scope_building = { is_building_type = building_university } }
				NOT = { has_war_with = ROOT }
				"relations(root)" > relations_threshold:poor"""


def modifier(name, values):
    return f"{name} = {{\n\ticon = {ICON}\n" + "".join(f"\t{k} = {v}\n" for k, v in values.items()) + "}\n"


def event(number, video, body, options):
    return (f"\npf_science.{number} = {{\n\ttype = country_event\n\tplacement = ROOT\n\n"
            f"\tevent_image = {{\n\t\tvideo = \"{video}\"\n\t}}\n\n"
            "\ton_created_soundeffect = \"event:/SFX/UI/Alerts/event_appear\"\n"
            "\ticon = \"@EVENT_ICON@\"\n\n"
            f"\ttitle = pf_science.{number}.t\n\tdesc = pf_science.{number}.d\n\n\tduration = 3\n{body}\n"
            f"{options}}}\n")


def build(write, test_help):
    modifiers = [modifier("pf_science_prize", {"country_prestige_mult": 0.05, "country_weekly_innovation_max_add": 5}),
                 modifier("pf_scholarship_host", {"country_prestige_mult": 0.01})]
    modifiers += [modifier(f"pf_scholarship_{c}", {f"country_{c}_tech_research_speed_mult": GRANT_BONUS})
                  for c in CATEGORIES]
    write("common/static_modifiers/pf_science_modifiers.txt", "\n".join(modifiers))

    # ---------------- Preis: einmal im Jahr genau ein Gewinner, weltweit
    own = "".join(f" has_company = company_type:{k}" for k in
                  [universities.GENERIC] + [universities.key(f[0]) for f in universities.FAMOUS])
    steps = "".join(f"\t\t\t\tmodifier = {{ trigger = {{ country_innovation >= {level} }} add = {add} }}\n"
                    for level, add in ((125, 2), (175, 3), (250, 5), (350, 5)))
    write("common/scripted_effects/pf_science_effects.txt", f"""# Automatisch erzeugt von science.py
pf_science_prize_award = {{
	add_modifier = {{ name = pf_science_prize days = {PRIZE_YEARS * YEAR} }}
	set_variable = {{ name = pf_prize_pause days = {PRIZE_PAUSE * YEAR} }}
	trigger_event = {{ id = pf_science.1 }}
}}

pf_science_prize_draw = {{
	random_country = {{
		limit = {{
			NOT = {{ is_country_type = decentralized }}
			NOT = {{ has_variable = pf_prize_pause }}
			country_innovation >= {PRIZE_INNOVATION}
			any_scope_state = {{ any_scope_building = {{ is_building_type = building_university }} }}
		}}
		weight = {{
			base = 1
{steps}				modifier = {{ trigger = {{ OR = {{{own} }} }} add = 5 }}
		}}
		pf_science_prize_award = yes
	}}
}}
""")
    write("common/on_actions/pf_science_on_actions.txt", f"""on_yearly_pulse = {{
	on_actions = {{ pf_science_prize_pulse }}
}}

pf_science_prize_pulse = {{
	trigger = {{ game_date >= {PRIZE_FROM}.1.1 }}
	effect = {{ pf_science_prize_draw = yes }}
}}
""")

    # ---------------- Stipendien: Entscheidung, danach Wahl der Fachrichtung
    write("common/decisions/pf_scholarship_decisions.txt", f"""pf_scholarship_decision = {{
	is_shown = {{
		has_technology_researched = academia
	}}

	possible = {{
		custom_tooltip = {{
			text = pf_scholarship_pause_tt
			NOT = {{ has_variable = pf_scholarship_pause }}
		}}
		custom_tooltip = {{
			text = pf_scholarship_host_tt
			any_country = {{
				{HOST}
			}}
		}}
	}}

	# Die Sperre greift sofort, nicht erst mit der Antwort im Ereignis. Die Abfrage faengt auch mehrfach
	# abgeschickte Klicks ab, die im Mehrspieler vor der Aktualisierung ankommen.
	when_taken = {{
		if = {{
			limit = {{ NOT = {{ has_variable = pf_scholarship_pause }} }}
			set_variable = {{ name = pf_scholarship_pause days = {GRANT_YEARS * YEAR} }}
			random_country = {{
				limit = {{
					{HOST}
				}}
				save_scope_as = pf_host
			}}
			trigger_event = {{ id = pf_science.2 }}
		}}
	}}

	ai_chance = {{
		value = 5
		if = {{
			limit = {{ OR = {{ taking_loans = yes in_default = yes }} }}
			multiply = 0
		}}
	}}
}}
""")

    grants = ""
    for c in CATEGORIES:
        grants += (f"\toption = {{\n\t\tname = pf_science.2.{c}\n"
                   "\t\tadd_treasury = pf_ev_cost_medium\n"
                   f"\t\tadd_modifier = {{ name = pf_scholarship_{c} days = {GRANT_YEARS * YEAR} }}\n"
                   f"\t\tset_variable = {{ name = pf_scholarship_pause days = {GRANT_YEARS * YEAR} }}\n"
                   "\t\tscope:pf_host ?= {\n"
                   "\t\t\tchange_relations = { country = ROOT value = 10 }\n"
                   f"\t\t\tadd_modifier = {{ name = pf_scholarship_host days = {GRANT_YEARS * YEAR} }}\n\t\t}}\n"
                   "\t\tai_chance = {\n\t\t\tbase = 30\n\t\t}\n\t}\n")
    grants += ("\toption = {\n\t\tname = pf_science.2.cancel\n\t\tdefault_option = yes\n"
               "\t\tremove_variable = pf_scholarship_pause\n"  # abgelehnt: spaeter erneut moeglich
               "\t\tai_chance = {\n\t\t\tbase = 1\n\t\t}\n\t}\n")
    # Der Preis wird schon beim Verleihen vergeben; show_as_tooltip zeigt ihn nur an der Antwort an.
    prize = ("\toption = {\n\t\tname = pf_science.1.a\n\t\tdefault_option = yes\n"
             "\t\tshow_as_tooltip = {\n"
             f"\t\t\tadd_modifier = {{ name = pf_science_prize days = {PRIZE_YEARS * YEAR} }}\n\t\t}}\n\t}}\n")
    write("events/pf_science_events.txt", "namespace = pf_science\n"
          + event(1, "votp_monarch_holding_court", "", prize)
          + event(2, "unspecific_signed_contract", "", grants))

    test = "common/decisions/pf_test_science_decisions.txt"
    if test_help:
        write(test, "pf_test_prize_decision = {\n\tis_shown = { is_ai = no }\n"
                    "\twhen_taken = { pf_science_prize_award = yes }\n\tai_chance = { value = 0 }\n}\n")

    host = "[SCOPE.sCountry('pf_host').GetName]"
    texts = {
        "pf_science.1.t": ("Der Wissenschaftspreis", "The Science Prize"),
        "pf_science.1.d": ("Die internationale Jury hat entschieden: In diesem Jahr geht der Preis an Forscher aus "
                           "unserem Land.", "The international jury has decided: this year the prize goes to "
                                            "researchers from our country."),
        "pf_science.1.a": ("Eine Ehre für die ganze Nation!", "An honour for the whole nation!"),
        "pf_science.2.t": ("Auslandsstipendien", "Scholarships abroad"),
        "pf_science.2.d": (f"Die Hochschulen in {host} sind bereit, unsere Studenten aufzunehmen. In welchem Fach "
                           "sollen sie lernen?",
                           f"The universities of {host} are ready to take in our students. What should they study?"),
        "pf_science.2.production": ("Ingenieurwesen (Produktion)", "Engineering (production)"),
        "pf_science.2.military": ("Kriegswissenschaften (Militär)", "Military science (military)"),
        "pf_science.2.society": ("Staats- und Geisteswissenschaften (Gesellschaft)",
                                 "Politics and humanities (society)"),
        "pf_science.2.cancel": ("Vorerst niemanden entsenden.", "Send nobody for now."),
        "pf_scholarship_decision": ("Auslandsstipendien vergeben", "Grant scholarships abroad"),
        "pf_scholarship_decision_desc": (
            f"Wir schicken Studenten an die Hochschulen eines Landes, das mehr forscht als wir. Sechs Wochen des "
            f"höchsten Forschungsetats bringen {GRANT_YEARS} Jahre schnellere Forschung in einem Fach.",
            f"We send students to the universities of a country that researches more than we do. Six weeks of the "
            f"highest research budget buy {GRANT_YEARS} years of faster research in one field."),
        "pf_scholarship_pause_tt": ("Es läuft kein Stipendienprogramm", "No scholarship programme is running"),
        "pf_scholarship_host_tt": (
            "Ein Land mit Universitäten und höherer Innovation ist uns nicht feindlich gesinnt",
            "A country with universities and higher innovation is not hostile to us"),
        "pf_science_prize": ("Träger des Wissenschaftspreises", "Winner of the Science Prize"),
        "pf_scholarship_host": ("Ausländische Stipendiaten", "Foreign scholarship holders"),
        "pf_scholarship_production": ("Stipendien: Ingenieurwesen", "Scholarships: engineering"),
        "pf_scholarship_military": ("Stipendien: Kriegswissenschaften", "Scholarships: military science"),
        "pf_scholarship_society": ("Stipendien: Gesellschaft", "Scholarships: society"),
    }
    if test_help:
        texts["pf_test_prize_decision"] = ("TEST: Wissenschaftspreis", "TEST: Science Prize")
        texts["pf_test_prize_decision_desc"] = ("Nur zum Testen: verleiht uns den Preis sofort.",
                                                "Testing only: awards us the prize at once.")
    for index, language in enumerate(("german", "english")):
        body = "".join(f' {name}: "{pair[index]}"\n' for name, pair in texts.items())
        write(f"localization/{language}/pf_science_l_{language}.yml", f"l_{language}:\n{body}")
