"""Technologie "Universitaetsstiftungen" und die Universitaets-Kompanien. Wird von build_mod.py aufgerufen.

Universitaeten sind staatlich finanzierte Gebaeude und koennen keiner Kompanie gehoeren. Die Stiftungen
setzen deshalb eine ausgebaute Universitaet voraus und verdienen mit Verlag und passender Industrie.
"""

TECH = "pf_university_endowments"
TECH_DATA = {"category": "society", "era": "era_2", "needs": ["academia"]}
UNIVERSITY_LEVEL = 3
GENERIC = "company_pf_university"
ICONS = "gfx/interface/icons/company_icons/"
BASE_BONUS = {"state_education_access_wealth_add": 0.005, "country_weekly_innovation_max_add": 5}
GENERIC_BONUS = {"state_education_access_wealth_add": 0.005, "country_weekly_innovation_max_add": 3}
SOCIETY = "country_society_tech_research_speed_mult"
PRODUCTION = "country_production_tech_research_speed_mult"
MILITARY = "country_military_tech_research_speed_mult"
GENERAL = "country_tech_research_speed_mult"

# Kuerzel, Region, fruehestes Jahr, Gebaeude, Erweiterungen, Schwerpunkt, Bonus, Name deutsch, Name englisch
FAMOUS = [
    ("harvard", "STATE_MASSACHUSETTS", None, ["paper_mill", "art_academy"], ["textile_mill"],
     SOCIETY, 0.05, "Harvard-Universität", "Harvard University"),
    ("oxford", "STATE_HOME_COUNTIES", None, ["paper_mill", "art_academy"], ["textile_mill"],
     SOCIETY, 0.05, "Universität Oxford", "University of Oxford"),
    ("humboldt", "STATE_BRANDENBURG", None, ["paper_mill", "chemical_plant"], ["electrics_industry"],
     GENERAL, 0.03, "Humboldt-Universität zu Berlin", "Humboldt University of Berlin"),
    ("tum", "STATE_BAVARIA", 1868, ["paper_mill", "electrics_industry", "motor_industry"], ["tooling_workshop"],
     PRODUCTION, 0.05, "Technische Universität München", "Technical University of Munich"),
    ("sorbonne", "STATE_ILE_DE_FRANCE", None, ["paper_mill", "art_academy"], ["glassworks"],
     SOCIETY, 0.05, "Sorbonne", "Sorbonne"),
    ("eth", "STATE_EAST_SWITZERLAND", 1855, ["paper_mill", "tooling_workshop"], ["electrics_industry"],
     PRODUCTION, 0.05, "ETH Zürich", "ETH Zurich"),
    ("vienna", "STATE_AUSTRIA", None, ["paper_mill", "chemical_plant"], ["glassworks"],
     SOCIETY, 0.05, "Universität Wien", "University of Vienna"),
    ("moscow", "STATE_MOSCOW", None, ["paper_mill", "steel_mill"], ["chemical_plant"],
     MILITARY, 0.05, "Universität Moskau", "Moscow University"),
    ("tokyo", "STATE_KANTO", 1877, ["paper_mill", "shipyard"], ["electrics_industry"],
     PRODUCTION, 0.05, "Kaiserliche Universität Tokio", "Imperial University of Tokyo"),
    ("peking", "STATE_BEIJING", 1898, ["paper_mill", "art_academy"], ["textile_mill"],
     SOCIETY, 0.05, "Peking-Universität", "Peking University"),
]


def key(short):
    return f"{GENERIC}_{short}"


def buildings(names):
    return "".join(f"\t\tbuilding_{n}\n" for n in names)


def bonus(values):
    return "".join(f"\t\t{name} = {value}\n" for name, value in values.items())


def possible(own, extra=""):
    others = [k for k in [GENERIC] + [key(f[0]) for f in FAMOUS] if k != own]
    return (f"\tpossible = {{\n\t\thas_technology_researched = {TECH}\n{extra}"
            "\t\tNOR = {\n" + "".join(f"\t\t\thas_company = company_type:{k}\n" for k in others) + "\t\t}\n\t}\n")


def university(region=None):
    where = f"\t\t\tstate_region = s:{region}\n" if region else ""
    return ("\t\tany_scope_state = {\n" + where +
            "\t\t\tany_scope_building = {\n\t\t\t\tis_building_type = building_university\n"
            f"\t\t\t\tlevel >= {UNIVERSITY_LEVEL}\n\t\t\t}}\n\t\t}}\n")


def company(own, head, works, extensions, potential, extra, values, target, weight):
    return (f"{own} = {{\n"
            f'\ticon = "{ICONS}basic_paper.dds"\n'
            f'\tbackground = "{ICONS}company_backgrounds/comp_illu_manufacturing_light.dds"\n\n'
            "\tcategory = academic_owned\n\n" + head +
            "\n\tbuilding_types = {\n" + buildings(works) + "\t}\n\n"
            "\textension_building_types = {\n" + buildings(extensions) + "\t}\n\n"
            "\tpossible_prestige_goods = {\n\t}\n\n" + potential +
            possible(own, extra) + "\n"
            "\tprosperity_modifier = {\n" + bonus(values) + "\t}\n\n"
            "\tai_will_do = {\n\t\talways = yes\n\t}\n\n"
            "\tai_construction_targets = {\n\t\tbuilding_university = {\n"
            f"\t\t\tlevel = {UNIVERSITY_LEVEL}\n\t\t\tstate_trigger = {{ {target} }}\n\t\t}}\n\t}}\n\n"
            f"\tai_weight = {{\n\t\tvalue = {weight}\n\t}}\n}}\n")


def build(write):
    write("common/technology/technologies/pf_technologies.txt", f"""# Automatisch erzeugt von universities.py
{TECH} = {{
	era = {TECH_DATA["era"]}
	texture = "gfx/interface/icons/invention_icons/academia.dds"
	category = {TECH_DATA["category"]}

	modifier = {{
		country_max_companies_add = 1
	}}

	unlocking_technologies = {{
		{" ".join(TECH_DATA["needs"])}
	}}

	ai_weight = {{
		value = 2
	}}
}}
""")

    # Eine Stiftung je Land. Wer eine beruehmte Region besitzt, bekommt statt der allgemeinen die beruehmte.
    famous_regions = "".join(f"\t\t\t\tstate_region = s:{f[1]}\n" for f in FAMOUS)
    companies = ["# Automatisch erzeugt von universities.py\n"]
    companies.append(company(
        GENERIC,
        # Fester Name: die Namensmuster des Spiels haengen "Producers", "Inc." u. ae. an.
        "\tflavored_company = no\n",
        ["paper_mill", "art_academy"], ["textile_mill", "glassworks"],
        "\tpotential = {\n\t\tNOT = {\n\t\t\tany_scope_state = {\n\t\t\t\tOR = {\n" +
        famous_regions.replace("\t\t\t\t", "\t\t\t\t\t") + "\t\t\t\t}\n\t\t\t}\n\t\t}\n\t}\n\n",
        university(), GENERIC_BONUS, "is_capital = yes", 1))
    for short, region, year, works, extensions, focus, amount, _, _ in FAMOUS:
        extra = (f"\t\tgame_date >= {year}.1.1\n" if year else "") + university(region)
        companies.append(company(
            key(short), f"\tflavored_company = yes\n\n\tpreferred_headquarters = {{ {region} }}\n",
            works, extensions,
            f"\tpotential = {{\n\t\tany_scope_state = {{\n\t\t\tstate_region = s:{region}\n\t\t}}\n\t}}\n\n",
            extra, dict(BASE_BONUS, **{focus: amount}), f"state_region = s:{region}", 3))
    write("common/company_types/pf_universities.txt", "\n".join(companies))

    for index, language in enumerate(("german", "english")):
        texts = {
            TECH: ("Universitätsstiftungen", "University Endowments"),
            TECH + "_desc": (
                "Stiftungen machen aus Universitäten eigenständige Träger mit eigenem Vermögen. Schaltet die "
                "Universitäts-Kompanien frei (höchstens eine je Land) und gibt einen zusätzlichen Kompanieplatz.",
                "Endowments turn universities into independent bodies with assets of their own. Unlocks the "
                "university companies (at most one per country) and grants one additional company slot."),
            GENERIC: ("Nationale Universitätsstiftung", "National University Foundation"),
        }
        texts.update({key(f[0]): (f[7], f[8]) for f in FAMOUS})
        body = "".join(f' {name}: "{pair[index]}"\n' for name, pair in texts.items())
        write(f"localization/{language}/pf_universities_l_{language}.yml", f"l_{language}:\n{body}")
