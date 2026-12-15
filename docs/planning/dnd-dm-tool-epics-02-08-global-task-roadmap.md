# D&D Dungeon Master Tool — globale takenroadmap, epics 2–8

**Datum:** 15 december 2026\
**Status:** conceptbacklog op hoofdlijnen, geen implementatiespecificaties of aangemaakte GitHub-issues.\
**Referenties:** dnd-dm-tool-project-blueprint.md (bijgewerkte omgevingsstrategie), dnd-dm-tool-epic-01-development-foundation.md.

## Werkwijze

- Latere goedgekeurde branchbeslissing: PRs richten zich uitsluitend op permanente `main`/`develop`, nooit op een werkbranch. Afhankelijk werk wacht op prerequisite-merges. Gemergede werkbranches automatisch verwijderen, permanente bases beschermen; menselijke merges blijven verplicht. Zie [ADR 0001](../adr/0001-persistent-pr-bases.md).

- Eerst de volledige roadmap op globaal taakniveau vastleggen. Later per epic/milestone specificaties, acceptatiecriteria, tests, afhankelijkheden en concrete PR's uitwerken.
- De taak-ID's zijn voorlopige referenties. Een taak kan meerdere kleine PR's vereisen (database, backend, frontend); iedere PR houdt het bestaande systeem werkend. Bundel samenhangende PR's in GitHub-milestones; definitieve releaseversie pas op main.
- Tenzij anders aangegeven zijn taken Must Have of noodzakelijke ondersteuning daarvan. Could Haves zijn optioneel en blokkeren 1.0.0 niet.
- Alle taken volgen Epic 1: specification-driven, TDD, strict typing, domeingrenzen, documentatie/ADR's indien relevant, dependencybeleid, onafhankelijke review, menselijke merge en kostenbewuste CI/CD.
- Voor iedere lokale en cloudtaak geldt E01-M01-07: uitsluitend projectaccount `levibroeksma` voor commits en GitHub-operaties, veilige projectspecifieke credentials en fail-closed controle. Bij lokale accountwisseling wordt na afloop `<default-desktop-account>` hersteld. Zie blueprint §5.5; geen aparte implementatietaken in Epics 2–8.
- Local development, afgeschermde deployed development en productie; maximaal twee permanente Neon-branches. Test/acceptatie in deployed development, tijdelijke branches alleen wanneer nodig. Geen productie zonder werkende toegangsbescherming. Geen afzonderlijke staging in MVP.
- UI Engels; responsive en basistoegankelijk. YAGNI, geen ongevraagde abstracties of productfeatures.
- Geen tijdsschattingen, definitieve versienummers of technische keuzes vooruitlopend op Epic 1-proeven.

## Epic 02 — Application Foundation

**Doel:** een deploybare technische applicatiebasis, zonder D&D-functionaliteit.\
**Afhankelijk van:** afgeronde relevante Epic 1-foundation en gevalideerde runtime-/databasekeuzes.

| Milestone | Taak-ID | Globale taak |
|---|---|---|
| Backend foundation | E02-01 | Werk de Rust Worker-entrypoint, moduleregistratie en composition root uit; houd domeinlogica onafhankelijk. |
| Backend foundation | E02-02 | Richt REST/OpenAPI, uniforme foutresponsen, requestvalidatie en typegeneratie voor de frontend in. |
| Data layer | E02-03 | Implementeer de gekozen PostgreSQL-adapter en migratiebasis; standaard UTC-timestamps, transactionele toegang en synthetische fixtures. |
| Data layer | E02-04 | Leg de grenzen van platform-, shared- en tenantdata vast; bereid veilige tenantcontext voor zonder schema-per-tenant te provisionen. |
| Frontend foundation | E02-05 | Initialiseer Vue 3/TypeScript strict, routing, layouts en domeinmodule-structuur. |
| Frontend foundation | E02-06 | Bouw een getypeerde API-client en consistente loading-, error- en empty states. |
| Design system | E02-07 | Leg design tokens, minimale UI-primitives, basisaccessibility en componentdocumentatie vast; bouw just-in-time relevante componenten. |
| Application services | E02-08 | Richt configuratie, veilige logging, health checks en verbruiksmonitoring in; geen gevoelige data in logs. |
| Application services | E02-09 | Valideer de volledige lokale en afgeschermde applicatieketen met contract-, integratie- en smoketests. |

**Resultaat/DoD:** frontend, API en database kunnen samenwerken en worden herhaalbaar getest. Deployed development is afgeschermd; geen publieke databaseapplicatie vóór Epic 3. Geen account-/speldata vooruitlopend op functionele behoefte.

## Epic 03 — Identity & Campaign Management

**Doel:** een veilige, uitnodigingsgebonden omgeving voor DM's en spelers.\
**Afhankelijk van:** Epic 2, validatie van authenticatieprovider en accountbootstrap.

| Milestone | Taak-ID | Globale taak |
|---|---|---|
| Authentication | E03-01 | Valideer Neon Auth en kies de auth-adapter; ontwerp veilige bootstrap van het eerste DM-account. |
| Authentication | E03-02 | Implementeer registratie uitsluitend op uitnodiging, login via e-mail/wachtwoord, verificatie, herstel en sessiebeheer. |
| Authorization | E03-03 | Modelleer accounts, tenants, campagnegebonden rollen en lidmaatschappen, los van toekomstige abonnementsrechten. |
| Authorization | E03-04 | Dwing server-side autorisatie en cross-tenant/cross-campaign isolatie af; test directe API-aanroepen en intrekking van toegang. |
| Campaign management | E03-05 | Implementeer campagne aanmaken, bekijken, wijzigen en archiveren, inclusief rulesetversie en eigenaar. |
| Player management | E03-06 | Implementeer begrensde, intrekbare uitnodigingen via account of link/code en acceptatie door de speler. |
| Player management | E03-07 | Bouw ledenbeheer, verwijdering en de campagnecontext voor DM en spelers; scherm persoonlijke accountgegevens af. |
| Security & abuse prevention | E03-08 | Richt rate limits, misbruikbeperking, veilige sessies en kostenwaarschuwingen in; bescherm ook publieke auth-paden. |
| Security & abuse prevention | E03-09 | Valideer end-to-end login, uitnodiging, campagnerechten en afscherming als productievoorwaarde; bewijs dat onbevoegden geen data kunnen benaderen. |

**Resultaat/DoD:** een DM kan veilig een campagne starten en spelers uitnodigen. Registratie blijft invite-only; geen Google/Apple-login, billing of vrije registratie. Een publieke applicatiedeploy is pas toegestaan nadat de securityvoorwaarden aantoonbaar zijn gehaald.

## Epic 04 — D&D Rules Engine

**Doel:** afzonderlijke, testbare Rust-regelmodule voor 5e (2014), onafhankelijk van Cloudflare, database en UI.\
**Afhankelijk van:** Epic 1 (standaarden) en relevante Epic 2-domeinstructuur; campagne-rulesetcontract uit Epic 3. Pure regellogica kan deels parallel worden ontwikkeld.

| Milestone | Taak-ID | Globale taak |
|---|---|---|
| Ruleset foundation | E04-01 | Valideer de beoogde 2014-regelcontent, bronversies, licenties en attributie; bepaal ondersteunde regelgevallen vóór contentimport. |
| Ruleset foundation | E04-02 | Modelleer versiegebonden regels, getypeerde invoer/uitvoer, domeininvarianten en testfixtures. Houd toekomstige versies mogelijk zonder generieke rules engine. |
| Character calculations | E04-03 | Bereken ability modifiers, proficiency, relevante afgeleide eigenschappen en HP volgens de gekozen regels. |
| Character calculations | E04-04 | Implementeer XP- en milestone-leveling en de relevante level-upberekeningen; laat DM-besluiten expliciet. |
| Spell mechanics | E04-05 | Modelleer de toegestane, versiegebonden spellcontent en een centrale doorzoekbare spellbibliotheek; houd gekozen/voorbereide spells los van definities. |
| Spell mechanics | E04-06 | Implementeer berekening, verbruik en herstel van spell slots en toepasselijke spellvalidaties. |
| Gameplay mechanics | E04-07 | Implementeer damage, healing, statuseffecten, initiative op basis van handmatige worpen en short/long rests. |
| Rule validation & overrides | E04-08 | Richt uniforme regeluitkomsten en gecontroleerde DM-overrides in; lever voldoende informatie voor de audit trail in Epic 5. |
| Rule validation & overrides | E04-09 | Valideer regels en randgevallen met brongebonden tests, inclusief negatieve situaties en native/WASM-compatibiliteit. |

**Resultaat/DoD:** de gekozen 2014-regels zijn aantoonbaar correct binnen de vastgestelde dekking, zelfstandig testbaar en herbruikbaar. Geen 2024-regels, brede homebrew-editor of digitaal dobbelen.

## Epic 05 — Character Management

**Doel:** een volledige handmatig ingevulde digitale character sheet voor gebruik tijdens speelsessies.\
**Afhankelijk van:** Epic 3 (account, campagne en rechten) en relevante Epic 4-regelmodules.

| Milestone | Taak-ID | Globale taak |
|---|---|---|
| Character profile | E05-01 | Modelleer het campagnegebonden personage met eigenaar, basisprofiel, getypeerde 2014-velden en timestamps. |
| Character profile | E05-02 | Bouw handmatige invoer, bewerking en responsive weergave van de volledige character sheet; ook bestaande personages op hogere levels. |
| Character progression | E05-03 | Verbind de sheet met automatische ability/proficiency/HP-berekeningen en regelvalidatie; geen duplicatie van de Rust-regels. |
| Character progression | E05-04 | Implementeer DM-XP-toekenning en level-up via XP of milestone, met toepasselijke correcties. |
| Inventory management | E05-05 | Beheer inventory, uitrusting, wapens, quantities en goud; valideer veranderingen volgens rechten en regels. |
| Gameplay management | E05-06 | Implementeer snel toegankelijke HP-, damage-, healing-, condition- en rest-acties voor gebruik tijdens het spel. |
| Gameplay management | E05-07 | Koppel spellbibliotheek en autocomplete aan bekende/voorbereide spells en resterende spell slots. |
| DM control | E05-08 | Bouw wijzigingshistorie met actor, tijd en oude/nieuwe waarde; verwerk directe spelerswijzigingen zonder voorafgaande goedkeuring. |
| DM control | E05-09 | Implementeer DM-overrides, correcties en terugdraaien als traceerbare nieuwe wijzigingen; voorkom stilzwijgend overschrijven van gelijktijdige updates. |
| DM control | E05-10 | Valideer een volledige speelsessie met digitale sheet en autorisatietests: eigenaar en DM hebben toegang, andere spelers niet. |

**Resultaat/DoD:** papierloze character sheet voor een volledige sessie; DM kan controleren en corrigeren. Geen begeleide builder, cross-campaign transfers of inzage in sheets van andere spelers.

## Epic 06 — Encounter Management

**Doel:** de DM administratief ontlasten tijdens fysieke encounters.\
**Afhankelijk van:** Epics 3–5; een minimale sessieregistratie uit E07-01 is nodig voor koppeling aan de sessiegeschiedenis.

| Milestone | Taak-ID | Globale taak |
|---|---|---|
| Encounter setup | E06-01 | Modelleer en beheer encounters binnen een campagne/sessie; voeg spelers, NPC's en vijanden handmatig toe. |
| Encounter setup | E06-02 | Modelleer duurzame monstertemplates los van encounter-instanties en leg ruleset, herkomst en eigenaarschap vast. |
| Encounter setup | E06-03 | Bouw zoeken/autocomplete en deduplicatie van templates; introduceer gedeelde accountoverstijgende bibliotheek met expliciet gevalideerd publicatie- en rechtenbeleid. |
| Initiative tracker | E06-04 | Registreer fysieke initiatiefworpen, sorteer volgorde, beheer beurt/rondes en sta DM-correcties toe. |
| Combat management | E06-05 | Beheer vijand-HP, damage, healing en conditions; houd tijdelijke encounterstatus los van het originele template. |
| Combat management | E06-06 | Verbind deelnemers met hun actuele character state en hergebruik de Rules Engine en DM-correctiemechanismen. |
| Rewards | E06-07 | Ken XP, goud en voorwerpen toe via Character Management; voorkom dubbele toekenning en registreer wijzigingen. |
| Encounter history | E06-08 | Sluit encounters af en bewaar deelnemers en gebeurtenissen in de sessiegeschiedenis. |
| Encounter history | E06-09 | Valideer een volledige encounter inclusief gedeelde templates, autorisatie, initiative en historische integriteit. |
| Preparation (optioneel) | E06-C01 | Onderzoek vooraf klaarzetten van encounters, vijanden en beloningen met de eigen DM; alleen uitwerken indien de prioriteit wordt verhoogd. |

**Resultaat/DoD:** encounter volledig administratief beheersbaar, met herbruikbare monstertemplates die niet door gevechtsschade veranderen. Geen vooraf gevulde volledige monsterbibliotheek, digitaal dobbelen, beurtnotificaties of geavanceerde battle maps. E06-C01 is Could Have.

## Epic 07 — Session Management

**Doel:** chronologische campagnegeschiedenis en notities beschikbaar maken voor alle bevoegde deelnemers.\
**Afhankelijk van:** Epic 3 (campagnerechten), relevante Epic 5-data en Epic 6-encounters voor de volledige tijdlijn. E07-01 kan eerder worden opgeleverd voor Epic 6.

| Milestone | Taak-ID | Globale taak |
|---|---|---|
| Session lifecycle | E07-01 | Modelleer en beheer minimale sessielifecycle, start/eindtijd, campagnekoppeling; lever interface voor encounterkoppeling. |
| Session lifecycle | E07-02 | Bouw sessieschermen voor aanmaken, starten, afsluiten en eerdere sessies raadplegen. |
| Campaign timeline | E07-03 | Registreer handmatige gebeurtenissen met echte timestamps en koppel encounters/andere relevante gegevens chronologisch. |
| Location management | E07-04 | Registreer en hergebruik campagnelocaties; koppel bezochte locaties aan sessies en gebeurtenissen. Geen kaarten of publieke locatiedeling. |
| Note management | E07-05 | Bouw notitie-invoer door DM en spelers, gekoppeld aan campagne en eventueel sessie. |
| Note management | E07-06 | Implementeer zichtbaarheid: gedeelde notities, afgeschermde DM-notities, DM-inzicht in alle spelersnotities; test directe toegang en verborgen inhoud. |
| Session history | E07-07 | Bouw doorzoekbare sessiegeschiedenis en tijdlijn met consistente autorisatie en UTC-tijdstempels. |
| Session history | E07-08 | Valideer een meerdaagse campagnegeschiedenis en toegang tot spelers-/DM-notities; geen fictieve kalender. |
| Summary (optioneel) | E07-C01 | Onderzoek eenvoudige automatisch samengestelde samenvatting uit geregistreerde gebeurtenissen; alleen bouwen als de baten opwegen tegen inspanning en kosten. |

**Resultaat/DoD:** deelnemers kunnen chronologisch terugvinden wat is gebeurd, met correcte zichtbaarheid. Geen uitgebreide worldbuilding, Leaflet of fictieve tijd. E07-C01 is Could Have.

## Epic 08 — MVP Validation & Release

**Doel:** een betrouwbare, geteste, kostenbewuste eerste officiële release.\
**Afhankelijk van:** alle gekozen Must Haves uit Epics 1–7; start voorbereiding en feedback eerder waar mogelijk.

| Milestone | Taak-ID | Globale taak |
|---|---|---|
| Functional validation | E08-01 | Toets alle Must Haves tegen specificaties en acceptatiecriteria; controleer dat Could Haves de release niet blokkeren. |
| Pilot campaign | E08-02 | Bereid de eigen pilotcampagne voor: accounts op uitnodiging, bestaande character sheets, testscenario's en feedbackproces. |
| Pilot campaign | E08-03 | Draai meerdere echte speelsessies, verzamel DM- en spelersfeedback, registreer en prioriteer bevindingen. |
| Pilot campaign | E08-04 | Los releaseblokkerende bevindingen op met regressietests; herhaal relevante scenario's. |
| Security validation | E08-05 | Valideer authenticatie, session security, tenant-/campagne-isolatie, afgeschermde notities, audit en publieke toegangs-/misbruikbescherming. |
| Performance & cost validation | E08-06 | Vergelijk API/DB/frontendperformance met baselines, test passende concurrency, monitor werkelijk Neon/Cloudflare-verbruik en optimaliseer indien nodig. |
| Release readiness | E08-07 | Controleer backups/herstel, migraties, operationele documentatie, component-/gebruikersinstructies, known limitations en release notes. |
| Official release | E08-08 | Bouw release candidate, voer acceptatie uit in afgeschermde deployed development en rond finale menselijke review/merge naar main en versioning 1.0.0 af. |
| Official release | E08-09 | Verifieer goedgekeurde productie-release met smoke tests, monitoring en herstelplan; geen onnodige DB-deploy of extra permanente omgeving. |
| Pilot campaign (optioneel) | E08-C01 | Voer een tweede, uitgenodigde pilotcampagne uit indien mogelijk; niet vereist voor 1.0.0. |

**Resultaat/DoD:** eigen campagne betrouwbaar gevalideerd tijdens meerdere sessies, alle Must Haves aantoonbaar afgerond, security en budget geaccepteerd, eigenaar heeft release goedgekeurd. Tweede pilot optioneel. Geen abonnementen of billing.

## Uitvoeringsvolgorde en afhankelijkheden op hoofdlijnen

1. Epic 1 (reeds afzonderlijk gedetailleerd): development foundation; E01-M01-07 (projectidentiteit/credentials) vóór eerste commit of GitHub-actie, technische proef en kwaliteitspoorten vóór productontwikkeling.
2. Epic 2: applicatiebasis, contracten, data en UI.
3. Epic 3: identiteit, campagnerechten en uitnodigingen. Publieke productie alleen na aantoonbare beveiliging.
4. Epic 4: rules engine; pure berekeningen mogen parallel aan relevante delen van Epic 3 zodra contracten helder zijn.
5. Epic 5: character management, met rule-integratie per feature.
6. Epic 7/E07-01: minimale sessie-entiteit en interface eerder opleveren zodat Epic 6 encounters direct aan sessies kan koppelen.
7. Epic 6: encounter management; overige Epic 7-taken kunnen volgen of parallel zodra de benodigde encountercontracten bestaan.
8. Epic 8: geïntegreerde validatie en 1.0.0; pilotfeedback, security en benchmarks eerder verzamelen waar mogelijk.

Deze uitzondering op de numerieke epicvolgorde voorkomt tijdelijke dubbele modellen of een circulaire afhankelijkheid. De uiteindelijke GitHub-milestones/releasenummers en taakafhankelijkheden worden per feature vastgesteld. Splits een feature indien nodig in DB, BE en FE PR's, zonder de bestaande applicatie te breken.

## Post-MVP (alleen reserveren, niet verder uitwerken)

- Epic 9 kandidaat: Commercialization & Subscription Management (pricing, openbare registratie, billing, facturen, betalingen, abonnementsrechten).
- Overige backlog uit de blueprint blijft ongewijzigd: begeleide builder, 2024/homebrew, digitaal dobbelen/notificaties, worldbuilding en kaarten, native app, personagetransfers, schema-per-tenant, extra omgevingen, meertaligheid.
- Geen van deze onderdelen wordt nu geïmplementeerd; architectuur alleen uitbreidbaar houden waar dat een actuele noodzaak heeft.

## Handoff

Na review van de globale takenlijst werken we de eerstvolgende milestone verder uit tot issue-specificaties met afzonderlijke acceptatiecriteria, tests, afhankelijkheden en bewijsvereisten. Geen GitHub-repository, milestones of issues zijn door dit document aangemaakt.
