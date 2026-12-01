"""Lesbare Texte der Mod. Englisch ist die Hauptsprache, Deutsch die Uebersetzung.

Jeder Eintrag: Schluessel: (englisch, deutsch). Wird nach dem Erzeugen ueber die Texte gelegt.
Zeilenumbruch im Spiel: \\n
"""

SHARE = "[GetPlayer.MakeScope.ScriptValue('pf_side_share')|%1]"

TEXTS = {
    # ------------------------------------------------------------ Name der Mod
    "PF_WINDOW_TITLE": ("Three Frontiers", "Three Frontiers"),
    "pf_welcome.1.t": ("Welcome to #gold_value Three Frontiers#!", "Willkommen bei #gold_value Three Frontiers#!"),
    "pf_main_penalty_1": ("Three Frontiers: one side slot", "Three Frontiers: ein Nebenslot"),
    "pf_main_penalty_2": ("Three Frontiers: two side slots", "Three Frontiers: zwei Nebenslots"),

    # ------------------------------------------------------------ Forschungsbaum
    "PF_SELECT_TT": (
        "Work on this technology on the side. You get one side slot per category.\\nEach week it receives 25% of your innovation, more or less depending on bonuses. Every running side slot slows your main research by 15% and cuts tech spread in its category.",
        "Diese Technologie nebenbei erforschen. Je Kategorie hast du einen Nebenslot.\\nJede Woche bekommt sie 25 % deiner Innovation, mit Boni oder Abzügen mehr oder weniger. Jeder laufende Nebenslot bremst deine Hauptforschung um 15 % und senkt die Technologieverbreitung in seiner Kategorie."),
    "PF_SELECTED_TT": (
        "This is in your side slot. Click to remove it.\\nThe slot waits while your main research is in the same category, or while you research nothing.",
        "Liegt in deinem Nebenslot. Klick, um sie zu entfernen.\\nDer Slot wartet, solange deine Hauptforschung in derselben Kategorie läuft oder du gar nichts erforschst."),

    # ------------------------------------------------------------ Fenster
    "pf_research_sgui_tooltip": ("See what your side slots are working on", "Zeigt, woran deine Nebenslots arbeiten"),
    "PF_WINDOW_SUBTITLE": ("Your side slots", "Deine Nebenslots"),
    "PF_WINDOW_SUMMARY": (
        f"Each side slot receives #G {SHARE}#! of your innovation.\\nResearch speed bonuses count as well.\\nEach running slot slows your main research by #N 15%#!.",
        f"Jeder Nebenslot bekommt #G {SHARE}#! deiner Innovation.\\nBoni auf die Forschungsgeschwindigkeit zählen mit.\\nJeder laufende Slot bremst deine Hauptforschung um #N 15 %#!."),
    "PF_WINDOW_EMPTY": ("Nobody is working here.", "Hier arbeitet gerade niemand."),
    "PF_WINDOW_MAIN": ("Your main research is working here.", "Hier läuft gerade deine Hauptforschung."),
    "PF_WINDOW_PICK": ("Choose technology", "Technologie wählen"),
    "PF_AUTO_TT": (
        "When on, an empty slot picks its own technology: a random one from the oldest era you have not finished.",
        "Ist sie an, sucht sich ein freier Slot selbst etwas: eine zufällige Technologie aus der ältesten Epoche, die dir noch fehlt."),

    # ------------------------------------------------------------ Hinweis
    "alert_pf_free_slot_alert_name": ("A side slot is idle", "Ein Nebenslot liegt brach"),
    "alert_pf_free_slot_alert_desc": (
        "There is something to research, but at least one side slot has no assignment.",
        "Es gäbe etwas zu erforschen, aber mindestens ein Nebenslot hat keinen Auftrag."),
    "alert_pf_free_slot_alert_hint": (
        "Choose a technology in the tech tree, or switch automation on.",
        "Wähle im Forschungsbaum eine Technologie oder schalte die Automatik ein."),

    # ------------------------------------------------------------ Willkommen
    "pf_welcome.1.d": (
        "Your scholars no longer have to wait in line. While your main research runs, the other two fields can make progress on the side. You will find them behind the new symbol in the sidebar.\\nThere you can also set a research budget. It costs money every week and speeds up your side slots. The rest is yours to discover.",
        "Deine Gelehrten müssen nicht länger Schlange stehen. Während die Hauptforschung läuft, kommen die beiden anderen Gebiete nebenher voran. Du findest sie hinter dem neuen Symbol in der Seitenleiste.\\nDort legst du auch den Forschungsetat fest. Er kostet jede Woche Geld und beschleunigt deine Nebenslots. Den Rest findest du selbst heraus."),
    "pf_welcome.1.a": ("Three fields at once? Gladly.", "Drei Gebiete auf einmal? Gern."),

    # ------------------------------------------------------------ Etat
    "country_pf_side_slot_add_desc": (
        "Extra share of your innovation that goes to each side slot.",
        "Zusätzlicher Anteil deiner Innovation, der in jeden Nebenslot fließt."),
    "setting_pf_budget_costs_full_desc": ("Everyone pays the full price.", "Alle zahlen den vollen Preis."),
    "setting_pf_budget_costs_ai_half": ("Cheaper for the AI", "Günstiger für die KI"),
    "setting_pf_budget_costs_ai_half_desc": (
        "Players pay in full. AI countries pay half.", "Spieler zahlen voll, KI-Länder die Hälfte."),
    "setting_pf_budget_costs_all_half_desc": ("Everyone pays half.", "Alle zahlen nur die Hälfte."),
    "pf_budget_events.1.t": ("The research money has run out", "Das Forschungsgeld ist aufgebraucht"),
    "pf_budget_events.1.d": (
        "The reserves are gone and the state is living on borrowed money. The treasury has struck out the research budget: no bonus, no cost.\\nOnce the loans are paid off, you can set it again.",
        "Die Rücklagen sind weg, der Staat lebt von geliehenem Geld. Das Schatzamt hat den Forschungsetat gestrichen: kein Bonus, keine Kosten.\\nSobald die Kredite abbezahlt sind, kannst du ihn wieder festlegen."),
    "pf_budget_events.1.a": ("Then the scholars will have to make do.", "Dann müssen die Gelehrten eben sparen."),
    "PF_BUDGET_LOCKED": ("#N Locked while the country is in debt.#!", "#N Gesperrt, solange das Land Schulden macht.#!"),

    # ------------------------------------------------------------ Ereignis 1: Lehrplaene
    "pf_research.1.t": ("Quarrel over the curriculum", "Streit um den Lehrplan"),
    "pf_research.1.d": (
        "Teachers want more natural science, the clergy want more scripture, and parents mostly want their children home for the harvest. Someone has to decide what our schools will teach.",
        "Die Lehrer wollen mehr Naturkunde, die Geistlichen mehr Schrift, und die Eltern vor allem ihre Kinder zur Ernte daheim. Jemand muss entscheiden, was an unseren Schulen gelehrt wird."),
    "pf_research.1.a": ("Teach what the age requires.", "Gelehrt wird, was die Zeit verlangt."),
    "pf_research.1.b": ("Reform, whatever the state church says.", "Reform, was immer die Staatskirche sagt."),
    "pf_research.1.c": ("What served our fathers will serve their sons.", "Was den Vätern genügte, genügt den Söhnen."),
    "pf_research.1.e": ("Draw up a state curriculum and pay for it.", "Ein staatlicher Lehrplan, aus der Staatskasse bezahlt."),

    # ------------------------------------------------------------ Ereignis 2: Zensur
    "pf_research.2.t": ("The censor in the study", "Der Zensor im Studierzimmer"),
    "pf_research.2.d": (
        "A scholar has published an inquiry into how our society really lives. It is being read aloud in coffee houses, and several influential gentlemen would like it to stop.",
        "Ein Gelehrter hat untersucht, wie unsere Gesellschaft wirklich lebt. In den Kaffeehäusern wird daraus vorgelesen, und einige einflussreiche Herren möchten, dass das aufhört."),
    "pf_research.2.a": ("Let the man work.", "Lasst den Mann arbeiten."),
    "pf_research.2.b": ("Look the other way, censorship or not.", "Wir sehen weg, Zensur hin oder her."),
    "pf_research.2.c": ("From now on, someone reads over their shoulders.", "Von nun an liest jemand mit."),
    "pf_research.2.e": ("Print it and let them argue.", "Druckt es, und sollen sie streiten."),

    # ------------------------------------------------------------ Ereignis 3: Abwanderung
    "pf_research.3.t": ("Packed trunks", "Gepackte Koffer"),
    "pf_research.3.d": (
        "Universities abroad are offering better salaries and warmer lecture halls. Several of our best people have already asked about steamer fares.",
        "Im Ausland locken Universitäten mit besseren Gehältern und geheizten Hörsälen. Einige unserer besten Köpfe haben sich schon nach Schiffspassagen erkundigt."),
    "pf_research.3.a": ("Match the offer.", "Wir bieten mit."),
    "pf_research.3.c": ("Wish them a safe journey.", "Gute Reise."),

    # ------------------------------------------------------------ Ereignis 4: Akademie
    "pf_research.4.t": ("A house for science", "Ein Haus für die Wissenschaft"),
    "pf_research.4.d": (
        "Our generous research budget has not gone unnoticed. A circle of scholars proposes a permanent foundation, with a library, a hall and a considerable bill.",
        "Unser großzügiger Forschungsetat ist nicht unbemerkt geblieben. Ein Kreis von Gelehrten schlägt eine feste Stiftung vor, mit Bibliothek, Festsaal und stattlicher Rechnung."),
    "pf_research.4.a": ("It shall bear the crown's name.", "Sie soll den Namen der Krone tragen."),
    "pf_research.4.b": ("Let the citizens found it together.", "Die Bürger sollen sie gemeinsam gründen."),
    "pf_research.4.c": ("The old rooms will do.", "Die alten Räume reichen."),

    # ------------------------------------------------------------ Ereignis 5: Geldgeber
    "pf_research.5.t": ("Gentlemen with chequebooks", "Herren mit Scheckbuch"),
    "pf_research.5.d": (
        "Our work on new methods of production has caught the eye of people who own factories. They would like to help, and to have a say.",
        "Unsere Arbeit an neuen Fertigungsmethoden ist den Fabrikbesitzern aufgefallen. Sie möchten gern helfen und dann auch mitreden."),
    "pf_research.5.a": ("Their money is welcome.", "Ihr Geld ist willkommen."),
    "pf_research.5.b": ("The plan provides. The state pays.", "Der Plan sieht es vor, der Staat zahlt."),
    "pf_research.5.c": ("No, thank you.", "Nein, danke."),

    # ------------------------------------------------------------ Ereignis 6: Krieg
    "pf_research.6.t": ("The call-up reaches the laboratory", "Der Gestellungsbefehl erreicht das Labor"),
    "pf_research.6.d": (
        "The army needs men, and the generals have noticed how many healthy young ones spend their days among books and glassware.",
        "Die Armee braucht Männer, und den Generälen ist aufgefallen, wie viele gesunde junge Leute ihre Tage zwischen Büchern und Glaskolben verbringen."),
    "pf_research.6.a": ("Everyone serves.", "Jeder dient."),
    "pf_research.6.c": ("They serve better where they are.", "Dort, wo sie sind, nützen sie mehr."),

    # ------------------------------------------------------------ Ereignis 7: Entdeckung
    "pf_research.7.t": ("A happy accident", "Ein glücklicher Zufall"),
    "pf_research.7.d": (
        "Two of our research groups share a corridor. Over a spoiled experiment and a pot of coffee, they have found something neither was looking for.",
        "Zwei unserer Forschungsgruppen teilen sich einen Flur. Bei einem missglückten Versuch und einer Kanne Kaffee sind sie auf etwas gestoßen, das keine von beiden gesucht hat."),
    "pf_research.7.a": ("Put it to use at once.", "Sofort nutzen."),
    "pf_research.7.b": ("Give it the time it deserves.", "Dem Fund Zeit geben."),
    "pf_research.7.c": ("Note it down. There is no money for it.", "Notiert es. Dafür ist kein Geld da."),
    "PF_BOOST_TT": (
        "Every running side slot gains #G +750#! research progress right away.",
        "Jeder laufende Nebenslot erhält sofort #G +750#! Forschungsfortschritt."),

    # ------------------------------------------------------------ Namen der befristeten Wirkungen
    "pf_ev_curriculum_reform": ("New curriculum", "Neuer Lehrplan"),
    "pf_ev_curriculum_reform_church": ("Contested curriculum", "Umkämpfter Lehrplan"),
    "pf_ev_curriculum_old": ("Old textbooks", "Alte Schulbücher"),
    "pf_ev_free_lab": ("Free inquiry", "Freie Forschung"),
    "pf_ev_free_lab_censored": ("Quietly tolerated research", "Stillschweigend geduldet"),
    "pf_ev_controlled_lab": ("Research under watch", "Forschung unter Aufsicht"),
    "pf_ev_scholars_stay": ("Scholars who stayed", "Gebliebene Gelehrte"),
    "pf_ev_brain_drain": ("Scholars who left", "Abgewanderte Gelehrte"),
    "pf_ev_academy_declined": ("Foundation turned down", "Abgesagte Stiftung"),
    "pf_ev_sponsors": ("Factory money", "Geld aus den Fabriken"),
    "pf_ev_sponsors_refused": ("Snubbed backers", "Verprellte Geldgeber"),
    "pf_ev_state_program": ("State research programme", "Staatliches Forschungsprogramm"),
    "pf_ev_drafted": ("Researchers in uniform", "Forscher in Uniform"),
    "pf_ev_spared": ("Exempt from service", "Vom Dienst befreit"),
    "pf_ev_lasting_find": ("A fruitful find", "Ein ergiebiger Fund"),
}
