"""Technologie "Universitaetsstiftungen" und die Universitaets-Kompanien. Wird von build_mod.py aufgerufen.

Universitaeten sind staatlich finanzierte Gebaeude und koennen keiner Kompanie gehoeren. Die Stiftungen
setzen deshalb eine ausgebaute Universitaet voraus und verdienen mit Verlag und passender Industrie.
"""
import os
import shutil

TECH = "pf_university_endowments"
TECH_DATA = {"category": "society", "era": "era_2", "needs": ["academia"]}
UNIVERSITY_LEVEL = 3
GENERIC = "company_pf_university"
ICONS = "gfx/interface/icons/company_icons/"
BASE_BONUS = {"state_education_access_wealth_add": 0.005, "country_weekly_innovation_max_add": 15}
GENERIC_BONUS = {"state_education_access_wealth_add": 0.005, "country_weekly_innovation_max_add": 10}
SOCIETY = "country_society_tech_research_speed_mult"
PRODUCTION = "country_production_tech_research_speed_mult"
MILITARY = "country_military_tech_research_speed_mult"
GENERAL = "country_tech_research_speed_mult"

# Profil: Forschungsbonus plus ein eigener Zusatzbonus (beides nur bei voller Prosperitaet).
PROFILES = {
    "humanities": {SOCIETY: 0.05, "country_prestige_mult": 0.05},
    "law": {SOCIETY: 0.05, "country_bureaucracy_mult": 0.05},
    "religion": {SOCIETY: 0.05, "country_authority_mult": 0.05},
    "world": {SOCIETY: 0.05, "country_influence_mult": 0.05},
    "medicine": {SOCIETY: 0.05, "state_mortality_mult": -0.05},
    "science": {GENERAL: 0.03, "country_tech_spread_mult": 0.1},
    "technical": {PRODUCTION: 0.05, "building_construction_sector_throughput_add": 0.05},
    "mining": {PRODUCTION: 0.05, "building_group_bg_mining_throughput_add": 0.05},
    "maritime": {PRODUCTION: 0.05, "building_shipyard_throughput_add": 0.1},
    "agriculture": {PRODUCTION: 0.05, "building_group_bg_agriculture_throughput_add": 0.05},
    "military": {MILITARY: 0.05, "unit_morale_recovery_mult": 0.1},
}

# Kuerzel, Region, fruehestes Jahr, Gebaeude, Erweiterungen, Profil, Name deutsch, Name englisch
FAMOUS = [
    # Nordamerika
    ("harvard", "STATE_MASSACHUSETTS", None, ["paper_mill", "art_academy"], ["textile_mill"], "law",
     "Harvard-Universität", "Harvard University"),
    ("mit", "STATE_MASSACHUSETTS", 1861, ["tooling_workshop", "chemical_plant"],
     ["electrics_industry", "motor_industry"], "technical",
     "Massachusetts Institute of Technology", "Massachusetts Institute of Technology"),
    ("toronto", "STATE_ONTARIO", None, ["paper_mill", "food_industry"], ["chemical_plant"], "medicine",
     "Universität Toronto", "University of Toronto"),
    ("mexico", "STATE_MEXICO", 1910, ["paper_mill", "lead_mine"], ["sulfur_mine"], "mining",
     "Nationaluniversität Mexiko", "National University of Mexico"),
    # Britische Inseln
    ("oxford", "STATE_HOME_COUNTIES", None, ["paper_mill", "art_academy"], ["textile_mill"], "humanities",
     "Universität Oxford", "University of Oxford"),
    ("cambridge", "STATE_EAST_ANGLIA", None, ["paper_mill", "glassworks", "chemical_plant"],
     ["electrics_industry"], "science", "Universität Cambridge", "University of Cambridge"),
    ("edinburgh", "STATE_LOWLANDS", None, ["paper_mill", "chemical_plant", "food_industry"], ["glassworks"],
     "medicine", "Universität Edinburgh", "University of Edinburgh"),
    # Mitteleuropa
    ("humboldt", "STATE_BRANDENBURG", None, ["paper_mill", "chemical_plant"], ["electrics_industry"], "science",
     "Humboldt-Universität zu Berlin", "Humboldt University of Berlin"),
    ("heidelberg", "STATE_BADEN", None, ["paper_mill", "chemical_plant"], ["vineyard"], "medicine",
     "Universität Heidelberg", "Heidelberg University"),
    ("tum", "STATE_BAVARIA", 1868, ["paper_mill", "electrics_industry", "motor_industry"], ["tooling_workshop"],
     "technical", "Technische Universität München", "Technical University of Munich"),
    ("eth", "STATE_EAST_SWITZERLAND", 1855, ["paper_mill", "tooling_workshop"], ["electrics_industry"],
     "technical", "ETH Zürich", "ETH Zurich"),
    ("vienna", "STATE_AUSTRIA", None, ["paper_mill", "chemical_plant"], ["glassworks"], "medicine",
     "Universität Wien", "University of Vienna"),
    ("krakow", "STATE_WEST_GALICIA", None, ["paper_mill", "lead_mine"], ["chemical_plant"], "science",
     "Jagiellonen-Universität Krakau", "Jagiellonian University"),
    # West- und Suedeuropa
    ("sorbonne", "STATE_ILE_DE_FRANCE", None, ["paper_mill", "art_academy"], ["glassworks"], "world",
     "Sorbonne", "Sorbonne"),
    ("leiden", "STATE_HOLLAND", None, ["paper_mill", "glassworks"], ["food_industry"], "law",
     "Universität Leiden", "Leiden University"),
    ("delft", "STATE_HOLLAND", 1842, ["shipyard", "tooling_workshop"], ["glassworks"], "maritime",
     "Technische Hochschule Delft", "Delft Royal Academy"),
    ("leuven", "STATE_FLANDERS", None, ["paper_mill", "art_academy"], ["food_industry"], "humanities",
     "Universität Löwen", "University of Leuven"),
    ("bologna", "STATE_ROMAGNA", None, ["paper_mill", "food_industry"], ["textile_mill"], "law",
     "Universität Bologna", "University of Bologna"),
    ("milan", "STATE_LOMBARDY", 1863, ["textile_mill", "tooling_workshop"], ["motor_industry", "chemical_plant"],
     "technical", "Polytechnikum Mailand", "Polytechnic of Milan"),
    ("salamanca", "STATE_LEON", None, ["paper_mill", "art_academy"], ["vineyard"], "humanities",
     "Universität Salamanca", "University of Salamanca"),
    ("coimbra", "STATE_BEIRA", None, ["paper_mill", "vineyard"], ["textile_mill"], "law",
     "Universität Coimbra", "University of Coimbra"),
    # Nordeuropa
    ("uppsala", "STATE_SVEALAND", None, ["paper_mill", "furniture_manufactory"], ["chemical_plant"], "science",
     "Universität Uppsala", "Uppsala University"),
    ("kth", "STATE_SVEALAND", None, ["iron_mine", "tooling_workshop"], ["steel_mill"], "mining",
     "Königliche Technische Hochschule Stockholm", "KTH Royal Institute of Technology"),
    ("copenhagen", "STATE_ZEALAND", None, ["paper_mill", "food_industry"], ["livestock_ranch"], "agriculture",
     "Universität Kopenhagen", "University of Copenhagen"),
    ("christiania", "STATE_EASTERN_NORWAY", None, ["paper_mill", "shipyard"], ["fishing_wharf"], "maritime",
     "Königliche Friedrichs-Universität Christiania", "Royal Frederick University"),
    # Osteuropa
    ("moscow", "STATE_MOSCOW", None, ["paper_mill", "steel_mill"], ["chemical_plant"], "military",
     "Universität Moskau", "Moscow University"),
    ("petersburg", "STATE_INGRIA", None, ["paper_mill", "chemical_plant"], ["arms_industry"], "science",
     "Universität Sankt Petersburg", "Saint Petersburg University"),
    # Naher Osten und Afrika
    ("istanbul", "STATE_EASTERN_THRACE", 1863, ["paper_mill", "textile_mill"], ["glassworks"], "law",
     "Darülfünun Istanbul", "Istanbul Darülfünun"),
    ("tehran", "STATE_IRAKAJEMI", 1851, ["paper_mill", "arms_industry"], ["artillery_foundry"], "military",
     "Dar al-Fonun", "Dar al-Fonun"),
    ("alazhar", "STATE_LOWER_EGYPT", None, ["paper_mill", "textile_mill"], ["furniture_manufactory"], "religion",
     "Al-Azhar-Universität", "Al-Azhar University"),
    ("capetown", "STATE_CAPE_COLONY", None, ["paper_mill", "iron_mine"], ["gold_mine", "vineyard"], "mining",
     "South African College", "South African College"),
    # Asien und Ozeanien
    ("calcutta", "STATE_WEST_BENGAL", 1857, ["paper_mill", "textile_mill"], ["tea_plantation"], "law",
     "Universität Kalkutta", "University of Calcutta"),
    ("peking", "STATE_BEIJING", 1898, ["paper_mill", "art_academy"], ["textile_mill"], "humanities",
     "Peking-Universität", "Peking University"),
    ("tokyo", "STATE_KANTO", 1877, ["paper_mill", "shipyard"], ["electrics_industry"], "maritime",
     "Kaiserliche Universität Tokio", "Imperial University of Tokyo"),
    ("sydney", "STATE_NEW_SOUTH_WALES", 1850, ["paper_mill", "livestock_ranch"], ["gold_mine"], "agriculture",
     "Universität Sydney", "University of Sydney"),
    # Suedamerika
    ("buenosaires", "STATE_BUENOS_AIRES", None, ["paper_mill", "livestock_ranch"], ["food_industry"],
     "agriculture", "Universität Buenos Aires", "University of Buenos Aires"),
    ("santiago", "STATE_SANTIAGO", 1842, ["paper_mill", "copper_mine"], ["sulfur_mine"], "mining",
     "Universität Chile", "University of Chile"),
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


def famous_available():
    """Gehoert dem Land eine Region, deren beruehmte Universitaet schon gegruendet ist?"""
    years = {}
    for f in FAMOUS:
        years[f[1]] = min(years.get(f[1], 0 if f[2] is None else f[2]), f[2] or 0)
    checks = ""
    for year in sorted(set(years.values())):
        regions = "".join(f"\t\t\t\t\t\t\tstate_region = s:{r}\n" for r, y in years.items() if y == year)
        date = f"\t\t\t\t\tgame_date >= {year}.1.1\n" if year else ""
        checks += (f"\t\t\t\tAND = {{\n{date}\t\t\t\t\tany_scope_state = {{\n\t\t\t\t\t\tOR = {{\n{regions}"
                   "\t\t\t\t\t\t}\n\t\t\t\t\t}\n\t\t\t\t}\n")
    return f"\tpotential = {{\n\t\tNOT = {{\n\t\t\tOR = {{\n{checks}\t\t\t}}\n\t\t}}\n\t}}\n\n"


def university(region=None):
    where = f"\t\t\tstate_region = s:{region}\n" if region else ""
    return ("\t\tany_scope_state = {\n" + where +
            "\t\t\tany_scope_building = {\n\t\t\t\tis_building_type = building_university\n"
            f"\t\t\t\tlevel >= {UNIVERSITY_LEVEL}\n\t\t\t}}\n\t\t}}\n")


def company(own, head, works, extensions, potential, extra, values, target, weight):
    emblem = "generic" if own == GENERIC else own[len(GENERIC) + 1:]
    return (f"{own} = {{\n"
            f'\ticon = "{ICONS}pf_uni_{emblem}.dds"\n'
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


def copy_icons(out):
    """Eigene Wappen (erzeugt von make_university_icons.py) in die Mod kopieren."""
    source = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wappen")
    target = os.path.join(out, *ICONS.strip("/").split("/"))
    os.makedirs(target, exist_ok=True)
    for short in ["generic"] + [f[0] for f in FAMOUS]:
        shutil.copyfile(os.path.join(source, f"pf_uni_{short}.dds"), os.path.join(target, f"pf_uni_{short}.dds"))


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

    # Eine Stiftung je Land. Wer eine beruehmte Universitaet gruenden kann, bekommt die allgemeine nicht.
    companies = ["# Automatisch erzeugt von universities.py\n"]
    companies.append(company(
        GENERIC,
        # Fester Name: die Namensmuster des Spiels haengen "Producers", "Inc." u. ae. an.
        "\tflavored_company = no\n",
        ["paper_mill", "art_academy"], ["textile_mill", "glassworks"],
        famous_available(),
        university(), GENERIC_BONUS, "is_capital = yes", 1))
    for short, region, year, works, extensions, profile, _, _ in FAMOUS:
        extra = (f"\t\tgame_date >= {year}.1.1\n" if year else "") + university(region)
        companies.append(company(
            key(short), f"\tflavored_company = yes\n\n\tpreferred_headquarters = {{ {region} }}\n",
            works, extensions,
            f"\tpotential = {{\n\t\tany_scope_state = {{\n\t\t\tstate_region = s:{region}\n\t\t}}\n\t}}\n\n",
            extra, dict(BASE_BONUS, **PROFILES[profile]), f"state_region = s:{region}", 3))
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
        texts.update({key(f[0]): (f[6], f[7]) for f in FAMOUS})
        body = "".join(f' {name}: "{pair[index]}"\n' for name, pair in texts.items())
        write(f"localization/{language}/pf_universities_l_{language}.yml", f"l_{language}:\n{body}")
