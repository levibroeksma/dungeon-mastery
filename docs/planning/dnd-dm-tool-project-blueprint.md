# D&D Dungeon Master Tool — projectblueprint en MVP-roadmap

**Datum:** 15 december 2026\
**Status:** conceptreferentie op basis van de brainstorm; geen definitieve implementatiespecificatie. Omgevingsstrategie vereenvoudigd conform YAGNI.\
**Taal interface:** Engels.\
**Beoogde eerste officiële release:** 1.0.0.

## 1. Productvisie

Bouw een responsive webapplicatie die Dungeon Masters (DM's) administratief ondersteunt bij het leiden van Dungeons & Dragons-campagnes en spelers een volledige digitale character sheet biedt. De applicatie ondersteunt het fysieke spel, maar vervangt het niet: dobbelstenen worden in de MVP fysiek gerold.

Het project dient tevens als portfolio en praktijkexperiment voor autonome, AI-toolonafhankelijke softwareontwikkeling. Codex is waarschijnlijk de eerste ontwikkelagent; de menselijke eigenaar behoudt de finale PR-review en merge.

### Succescriteria
- DM's besteden minder tijd aan administratie tijdens en na sessies.
- Spelers kunnen een complete speelsessie met hun digitale character sheet doorlopen.
- De DM houdt de regie over de campagne, spelregels en correcties.
- De software is onderhoudbaar, testbaar en uitbreidbaar, met zo weinig mogelijk duplicatie en vendor lock-in.
- Infrastructuur en ontwikkelstraat blijven zoveel mogelijk binnen geverifieerde beschikbare plannen en gratis tiers; onnodig creditverbruik wordt voorkomen.
- De eerste release is gevalideerd tijdens meerdere echte speelsessies in de eigen campagne. Een tweede campagne is wenselijk maar niet verplicht.

## 2. Functioneel ontwerp

### 2.1 Identiteit, accounts en campagnes
- Inloggen met e-mail en wachtwoord; e-mailverificatie en wachtwoordherstel.
- Registratie uitsluitend op uitnodiging tijdens MVP; geen vrije registratie.
- Initiële beheerder/DM moet veilig kunnen worden ingericht (exact bootstrapproces nog bepalen).
- Een DM kan campagnes aanmaken, wijzigen, archiveren en spelers toevoegen of verwijderen.
- Uitnodigingen via bestaand account of uitnodigingslink/campagnecode; intrekbare en begrensde uitnodigingen.
- Account, campagnegebonden rol en personage zijn afzonderlijke concepten. Een gebruiker kan DM zijn in de ene campagne en speler in een andere.
- Personages hebben een eigenaar en zijn in de MVP gekoppeld aan één campagne; later is kopiëren of overdragen mogelijk.
- Binnen een campagne worden spelers primair weergegeven via hun personages, niet via persoonlijke accountgegevens.
- De eigenaar en DM hebben toegang tot een character sheet; inzicht in elkaars character sheet en inventory is niet nodig voor MVP.
- Registratie, autorisatie en abonnementsgerechtigdheid blijven afzonderlijk gemodelleerd.

### 2.2 Character management
- Volledige digitale, handmatig ingevulde character sheet voor 5e (2014); ook bestaande personages op hogere levels kunnen ingevoerd worden.
- Ondersteuning van alle beoogde 2014-basisklassen (exacte contentset/licenties en eventuele subklassen nog valideren); geen begeleide builder in MVP.
- Eigenschappen, abilities, skills, proficiencies, klasse, achtergrond, uitrusting, inventory, goud, experience, level, HP, spell slots, spells en statuseffecten.
- Alle tijdens een sessie veranderlijke gegevens zijn aanpasbaar binnen toepasselijke rechten en regels.
- Directe spelerswijzigingen zonder voorafgaande DM-goedkeuring; DM controleert achteraf en kan corrigeren of terugdraaien.
- Wijzigingshistorie met actor, tijdstip, oude en nieuwe toestand; reden indien relevant, in het bijzonder voor overrides. Correcties zijn zelf ook traceerbaar; eerdere historie niet wissen.
- XP-toekenning door DM; zowel XP-leveling als milestone leveling ondersteunen.
- Centrale doorzoekbare spellbibliotheek met autocomplete en informatie over spells; een personage verwijst naar de betreffende regelcontent en beheert de eigen gekozen/voorbereide spreuken en resterende slots.
- Automatische berekeningen en validaties via de regelsysteemmodule; DM kan bewust afwijken.

### 2.3 Rules Engine
- Start met D&D 5e 2014. Leg ruleset en versie per campagne vast.
- Afzonderlijke pure Rust-domeinlogica, onafhankelijk van hosting, transport en opslag.
- Berekeningen: ability modifiers, proficiency, HP, XP/level, spell slots en overige relevante afgeleide eigenschappen.
- Mechanieken: initiative (handmatige worpen), damage, healing, statuseffecten, short/long rests, spellvalidatie.
- Gevalideerde invoer en DM-overrides met audit trail; gebruik regeltests en randgevallen.
- Geen generieke configureerbare rules engine of complete homebrew-editor vooruitlopend op toekomstige behoeften.
- Toekomstige 2024-regels en andere systemen toevoegen zonder generieke campagnelogica te herschrijven.
- Gebruik voor meegeleverde en gedeelde content alleen aantoonbaar toegestane/licentieerbare bronnen. Het bezit van een PDF is geen bevestiging van hergebruikrechten. Bronnen, attributie, versies en exacte contentdekking vóór implementatie controleren.

### 2.4 Encounter management
- DM maakt encounters aan en voegt spelers, NPC's en vijanden toe; vijanden aanvankelijk handmatig invoeren.
- Registreer fysieke initiatiefworpen, sorteer initiatiefvolgorde en beheer huidige beurt en rondes.
- Houd HP, damage, healing en relevante statuseffecten bij.
- Ken XP, goud en voorwerpen toe vanuit een encounter en verwerk dit via dezelfde characterlogica.
- Bewaar afgeronde encounters in de juiste sessiegeschiedenis.
- Uitgebreide voorbereiding van encounters, vijanden, beloningen en notities vooraf is voorlopig Could Have; herprioriteer na gesprek met de DM.

### 2.5 Groeiende gedeelde spelbibliotheek
- Handmatig ingevoerde monsters kunnen als herbruikbaar template worden opgeslagen wanneer deze nog niet bestaan; later selecteerbaar via zoeken/autocomplete.
- Bibliotheek is zowel campagne- als accountoverstijgend. NPC's, wapens en voorwerpen kunnen volgens hetzelfde principe volgen zodra relevant; locaties bevatten mogelijk campagnedetails en worden niet automatisch wereldwijd gedeeld.
- Scheid templategegevens van encounter-instanties: schade aan een individuele vijand mag standaard-HP van het template niet wijzigen.
- Zorg voor eigenaarschap, provenance, ruleset-versie, deduplicatie en toegangscontrole; geen automatische publicatie van geheime campagnenotities of persoonsgegevens.
- **Open ontwerpbeslissing:** hoe generieke gebruikersbijdragen worden gepubliceerd, gecontroleerd, gecorrigeerd en onderscheiden van privévarianten. Voorstel: expliciete bevestiging bij delen, versiebeheer en alleen bevoegde beheerders/makers die templates wijzigen; verifieer licentie en moderatie vóór cross-account publicatie. Geen volledige vooraf gevulde monsterbibliotheek nodig.

### 2.6 Session management
- Sessies aanmaken, starten, afsluiten en historisch raadplegen.
- Chronologische campagnetijdlijn met locaties, encounters en gebeurtenissen.
- Locaties als herkenbare herbruikbare entiteiten modelleren; kaarten en coördinaten later.
- Handmatige notities door DM en spelers, gekoppeld aan campagne/sessie.
- Gedeelde notities voor de party; DM kan eigen notities afschermen en alle spelersnotities inzien. Spelers mogen onderling notities delen. Backend dwingt zichtbaarheid af.
- Zoekbare sessiegeschiedenis. Automatisch gegenereerde samenvatting is optioneel indien eenvoudig, bijvoorbeeld uit geregistreerde gebeurtenissen zonder externe AI-dienst.
- Echte tijdstempels gebruiken; fictieve in-game chronologie/calendermodellen buiten MVP.

## 3. MoSCoW voor 1.0.0

| Prioriteit | Inhoud |
|---|---|
| Must Have | Uitnodigingsgebonden accounts, e-mail/wachtwoord, veilige campagne- en roltoegang; responsive Engelse webapp; volledige handmatige character sheet; 5e 2014-regellogica, XP- en milestone-leveling, spellbibliotheek met autocomplete; updates van HP, spell slots, inventory, goud en statuseffecten; DM-audit/override en correctie; encounters met handmatige initiative en vijanden, rondes, beloningen; groeiende herbruikbare monstertemplates (veilig delen); sessies, chronologie, locaties, notities en historisch inzicht; gevalideerde eigen campagne; technische foundations en securityvoorwaarden. |
| Should Have | Praktische UX voor mobiel en laptop, goede basisaccessibility, betrouwbare logging en inzicht in kosten. Deze zijn ook kwaliteitsaspecten van de Must Haves waar van toepassing. Geen aanvullende onmisbare functie expliciet als Should bevestigd. |
| Could Have | Geautomatiseerde sessiesamenvatting indien eenvoudig; uitgebreidere encountervoorbereiding afhankelijk van feedback DM; tweede pilotcampagne. |
| Won't Have voor 1.0.0 | Digitaal dobbelen, beurtnotificaties, begeleide character builder, 2024-regels, brede homebrew-ondersteuning, interactieve maps/worldbuilding, andere campagnes voor hetzelfde personage, inzage in sheets van andere spelers, meertaligheid, native mobiele app, abonnementen/billing/betaalintegratie, volledige monsterbibliotheek vooraf, fictieve kalender. |

MoSCoW is voorlopig; de DM uit de eigen campagne valideert vooral voorbereiding en daadwerkelijke gebruikswaarde. Een Could Have mag niet stilzwijgend een releasevoorwaarde worden.

## 4. Technische architectuur

### 4.1 Stack en status
| Onderdeel | Keuze / status |
|---|---|
| Repo | Monorepo; talen en domeinmodules duidelijk gescheiden |
| Backend | Rust op Cloudflare Workers (WebAssembly); officiële Rust Workers SDK en Wrangler |
| API-framework | Axum eerder voorgesteld; definitieve keuze na Worker-proef en WASM-compatibiliteit |
| Database | PostgreSQL via een Neon-projectaccount (planlimieten nog te verifiëren) |
| DB-adapter | SQLx eerder voorgesteld; Cloudflare Hyperdrive met tokio-postgres onderzoeken. Definitieve keuze na proof-of-concept |
| Authenticatie | Neon Auth onderzoeken; e-mail/wachtwoord in MVP, achter een duidelijke adapter; accountlimieten en compatibiliteit valideren |
| Frontend | Vue 3, TypeScript strict, responsive, eigen design system |
| Contract | API-first REST/OpenAPI; types genereren waar mogelijk |
| Infrastructuur | Cloudflare, Neon, GitHub Actions, Infrastructure as Code (OpenTofu waar passend), reproduceerbare lokale omgeving met Docker waar nuttig |
| Toekomstig mobiel | Swift/SwiftUI voor iOS als mogelijke route; Rust-library herbruikbaar via geschikte bindings zoals UniFFI, alleen onderzoeken wanneer nodig |

Geen Kubernetes of microservices voor de MVP. Bevestig platformlimieten, runtimegedrag, verbindingen, authenticatie, kosten en exacte tooling in de technische proef; maak geen aanname over contractvoorwaarden of inbegrepen credits.

### 4.2 Architectuur en voorgestelde mappen
Modulaire monoliet met hexagonale principes: domeinregels zijn onafhankelijk van frameworks, providers en databases. Externe koppelingen worden via doelgerichte ports en adapters geïmplementeerd; abstraheer niet speculatief. Afhankelijkheden wijzen richting domeinlogica. Houd per domein doel, publieke interfaces en toegestane afhankelijkheden beknopt gedocumenteerd.

Indicatief (geen definitieve directorynamen):
```text
apps/
  web/
    src/
      domains/         # campaign, identity, character, encounter, session
      design-system/   # atoms, molecules, organisms, tokens
      pages/
      layouts/
      shared/          # daadwerkelijk gedeelde technische utilities
  api/                 # Workers entrypoint, HTTP transport, composition
crates/
  domain/              # domeingerichte modules
  rules/               # onafhankelijke regelsysteemlogica
  adapters/            # concrete externe koppelingen indien nodig
db/
  migrations/
  fixtures/
infra/
docs/
  adr/
  specifications/
tooling/
  agentic/
  checks/
.github/
AGENTS.md
```

Per backenddomein: domeinmodellen en invarianten, use cases, relevante poorten en adapters, zonder globale uitwaaierende mappen met alle controllers/services/repositories. Structuur flexibel houden en niet voor iedere denkbare laag lege mappen aanmaken.

Per frontend: domeinspecifieke componenten dicht bij hun features. Atomic Design alleen in het generieke design system. Een generieke progress bar is gedeeld; een HP-tracker met spellogica hoort bij het character-domein. Pagina's en layouts componeren domeinfeatures. Design tokens voor kleur, typografie en spacing; componentdocumentatie, accessibility en visuele regressietests. Bouwen op basis van concrete behoeften.

### 4.3 Multi-tenant en data
- MVP: gedeelde tenantgebonden tabellen met consequente tenant- en campagnerechten; server leidt tenantcontext af uit geverifieerde identiteit en lidmaatschap, niet uit vertrouwde clientinvoer.
- Scheid logisch globale spelcontent, platformgegevens (accounts, toekomstige abonnementen) en campagnegebonden records.
- Toekomstige optie: afzonderlijke PostgreSQL-schema's per betaald DM-account (workspace/tenant), gedeeld schema voor monsters/spells/etc. Dit kan op Neon of eigen PostgreSQL; nu niet per tenant schema's provisionen.
- Een schema alleen is geen autorisatiegrens. Later schema-routing, rechten, pooling, migraties en tenantisolatie expliciet testen; geen dynamische onbeveiligde schema-identifiers.
- Alle relevante persistente records krijgen consistente echte tijdstempels, UTC als opslagbasis: created_at en updated_at waar toepasselijk; onveranderlijke events een gebeurtenis-/registratietijd. Gebeurtenistijd en systeemregistratie onderscheiden waar relevant.
- Audit trails en sessiegeschiedenis zijn afzonderlijke verantwoordelijkheden.
- Gebruik standaard PostgreSQL-functionaliteit waar mogelijk. Neon-specifieke provisioning in infrastructuur, niet in de domeinlogica.

### 4.4 Security & kosten
- Geen publiek toegankelijke deployment zonder login; database-API's vereisen authenticatie én autorisatie. Afgeschermde deployed development voor integratietests en acceptatie; geen afzonderlijke test- of acceptatiehosting in de MVP.
- Rate limits, begrensde uitnodigingen, misbruikpreventie, veilig sessiebeheer, minimale rechten en secrets buiten repository en agentcontext.
- Test cross-tenant/cross-campaign datalekken, verborgen notities en directe API-aanroepen. Vertrouw niet op verbergen in de frontend.
- Meet infrastructuurverbruik en stel limieten/waarschuwingen vast op basis van beschikbare plannen. Vermijd onnodige calls en cold starts waar mogelijk.
- Back-ups en hersteltests; productiegegevens niet automatisch kopiëren naar agent-/testomgevingen; gebruik synthetische fixtures.

## 5. Agentic development en kwaliteitsbeleid

### 5.1 Proces
AI-toolonafhankelijk: AGENTS.md is centrale ingang, aanvullende rules en skills voor herbruikbare workflows. Codex aanvankelijk; eventuele adapters/config voor Claude Code of andere agents apart. Vergelijk waar nuttig Matt Pocock Engineering en Superpowers; kies coherente workflows en vermijd conflicterende instructies.

Voor iedere feature:
1. Requirements, scope, specificatie en concrete acceptatiecriteria.
2. Technisch ontwerp, afhankelijkheden en klein implementatieplan; ADR bij wezenlijke beslissingen.
3. Verplichte TDD: Red → Green → Refactor.
4. Afzonderlijke reviewfase, automatische checks en bewijs in PR.
5. Agent meldt afwijkingen/buiten-scope findings, maakt na deduplicatie GitHub-issues aan; lost die niet ongevraagd op.
6. Menselijke finale PR-review en merge; agents mergen niet zelfstandig.

Autonoom tussen vastgestelde specificatie en PR waar mogelijk. Escaleer echte ambiguïteit, securityrisico's en wijzigingen buiten scope. Bestaande tests niet afzwakken om foutieve implementatie groen te krijgen. Meet first-pass PR-acceptatie, menselijke correcties, regressies, doorlooptijd en recurring agentfouten; verbeter workflows gericht.

### 5.2 Codeprincipes
- Separation of Concerns, SOLID, KISS, YAGNI, pragmatische DRY.
- Rule of Three: één of twee gelijkwaardige UI-implementaties hoeven niet geabstraheerd; bij derde herhaling verplicht hergebruik om drift te beperken. Beoordeel werkelijk dezelfde verantwoordelijkheid, niet alleen visueel vergelijkbare code.
- Autorisatie, security, centrale regels, API-contracten, typen en gedeelde bedrijfslogica vormen een single source of truth eerder wanneer duplicatie risico introduceert.
- Geen onnodige componenten of generieke frameworks; ontwerp voor verandering, implementeer alleen concrete behoeften.
- Strict typing, duidelijke naamgeving, kleine samenhangende functies, documentatie waar deze begrip en onderhoud ondersteunt. Richtinggevende grenzen voor bestandsgrootte, functiecomplexiteit en cyclomatische complexiteit; nog concrete drempels kiezen. Geen kunstmatige opsplitsing.
- Automatiseer architectuurchecks, verboden afhankelijkheden, circulaire imports, linting, formatting, compile checks en duplicatiesignalering.
- Feature flags gerichte, tijdelijke inzet; defaults veilig, verwijder flags wanneer feature is afgerond.

### 5.3 Supply-chain security
- Dependency minimalism: aantonen dat bestaande code of standaardbibliotheek niet volstaat; motiveer nieuwe dependency in PR.
- Verifieer exacte naam en versie in een vertrouwd registry, vóór installatie (tegen hallucinerende agents en typosquatting).
- Alleen nieuwe/gewijzigde versies van packages en crates die minimaal 48 uur vóór installatie zijn gepubliceerd, incl. transitieve dependencies; controleer ook WASM-compatibiliteit voor Worker-target.
- Pin lockfiles (npm/Cargo) en laat CI dezelfde versies gebruiken. Scan bekende kwetsbaarheden en verdachte wijzigingen; voorkom onnodige install scripts en geef bouwtaken minimale privileges waar uitvoerbaar.
- De 48-uursregel verkleint risico maar bewijst niet dat een package veilig is; definieer gecontroleerde uitzonderingen voor urgente patches, uitsluitend na menselijke goedkeuring (voorstel).
- Technisch afdwingen vóór dependency-installatie, niet uitsluitend nadat code is uitgevoerd. Bewaar resultaat als checkbewijs. Bepaal praktische tooling en registry metadata in Epic 1.

### 5.4 Tests en performance
- Unit-, integratie-, contract-, end-to-end-, security- en performancetests; passende testniveaus per wijziging.
- Pure domeinlogica ruim testen, inclusief randgevallen, invarianten en overrides.
- Automatische benchmarks vanaf dag één; tijdens de MVP stabiele baselines opbouwen (API latency, querygedrag, geheugen, frontend, concurrency en verbruik). Pas daarna significante regressies als blokkerende quality gates.
- Absolute budgets en relatieve regressiedrempels kalibreren; geen arbitraire grenswaarden of noisy CI-blokkades.
- Onafhankelijke review en CI-quality gates vóór merge.

### 5.5 Projectspecifieke GitHub-identiteit en credentials

**Verplichte initiële projectconfiguratie (Epic 1, M01, E01-M01-07).**

- Projectaccount: `levibroeksma`. Alle projectcommits (ook geautomatiseerde) gebruiken de geverifieerde, repository-specifieke Git-identiteit van dit account. GitHub-operaties zoals push, issues en PR's worden uitsluitend met dit account uitgevoerd; commitidentiteit en authenticatie afzonderlijk controleren.
- Desktopaccount buiten dit project: `<default-desktop-account>`. Controleer vóór GitHub-operaties het werkelijk geauthenticeerde account; schakel indien nodig via `gh auth switch -u levibroeksma` over. Na afloop, ook bij fouten of annulering, herstel `<default-desktop-account>` via `gh auth switch -u <default-desktop-account>`. Voorkeur voor geïsoleerde projectspecifieke credentials zonder globale accountwissel; voorkom conflicten met parallelle agents.
- Cloud/Codex: dezelfde projectidentiteit en afgeschermde credentials, beschikbaar in alle benodigde uitvoeringsfasen, met minimale repositoryrechten. Veilig opslaan via bestaande secret-/credentialvoorzieningen; geen tokens in Git, AGENTS.md, gewone configuratie of logs. Valideer daadwerkelijke beschikbaarheid en actor in de gekozen cloudomgeving; geen fallback naar een andere identiteit.
- Handhaaf dit via projectinstructies, lokale Git-configuratie en geteste controles vóór commits en GitHub-acties, plus passende onafhankelijke CI-controles. Bij ontbrekende, afwijkende of niet-verifieerbare identiteit of credentials: blokkeer de betreffende actie en meld de oorzaak. Menselijke PR-review en merge blijven verplicht.
- YAGNI: geen eigen credentialservice of GitHub App vooraf. Exacte commitidentiteit (naam/e-mailadres), credentialtype, accountisolatie, scripts/hooks, controlemechanismen en cloudcompatibiliteit worden pas bij de uitvoering van Epic 1 vastgesteld. Geen credentials in dit ontwerp.

## 6. Vereenvoudigde ontwikkel- en releasestraat, milestones en releases

### 6.1 Omgevingsstrategie (MVP)

| Omgeving | Doel | Database |
|---|---|---|
| Local Development | Lokaal ontwikkelen en snelle tests | Lokale PostgreSQL of fixtures; geen permanente Neon-branch |
| Deployed Development | Afgeschermde integratietests, functionele acceptatie en release candidates | Eén permanente Neon development-branch |
| Production | Uitsluitend goedgekeurde releases | Eén permanente, geïsoleerde Neon production-branch |

Er zijn dus maximaal twee beoogde permanente Neon-branches voor deze applicatie. Provision productie pas wanneer nodig. Tijdelijke testbranches alleen bij aantoonbare noodzaak; ruim ze automatisch op. Testen en acceptatie blijven verplichte procesfasen, maar delen de deployed development-omgeving. Geen aparte T/A/staging-omgevingen in de MVP. Voeg later een extra omgeving toe via Infrastructure as Code wanneer schaal, risico of gebruik daar aanleiding toe geeft. Deployed development blijft afgeschermd; productie wordt pas publiek na de beveiligingsvoorwaarden uit Epic 3. Werk met gescheiden secrets, rechten en synthetische testdata; geen productiedata in development.

### 6.2 Releaseproces

**Goedgekeurd vervolg — 2026-12-15:** [ADR 0001](../adr/0001-persistent-pr-bases.md)
legt permanente PR-bases vast: `main` tijdens bootstrap, daarna `develop` voor
regulier werk en `main` voor releases. Geen tijdelijke werkbranch als PR-base;
afhankelijk werk wacht op menselijke prerequisite-merges. Gemergede werkbranches
worden automatisch verwijderd, terwijl `main`/`develop` tegen verwijderen zijn
beschermd. Instellingen door de eigenaar toepassen en verifiëren; geen auto-merge.

- Epic organiseert ontwikkeldoelen; feature/story specificeert gedrag; task beschrijft afgebakend werk; PR bevat de concrete wijziging. GitHub Milestone groepeert PR's/issues voor één functionele release-eenheid.
- Een feature kan afzonderlijke database-, backend- en frontend-PR's hebben. Iedere PR houdt het bestaande systeem werkend; gebruik backwards-compatible contracten en migraties, feature flags indien nodig.
- Featurebranches → developmentbranch na eigen review → test/acceptatie van volledige milestone in afgeschermde deployed development → menselijke finale merge naar main → definitieve versie en productie-release wanneer van toepassing.
- SemVer: 0.x.y tijdens ontwikkeling; release candidates voor acceptatie; definitieve versie en Git-tag pas in main. 1.0.0 pas na officiële MVP-goedkeuring. Exacte versieafleiding en mapping technische milestones/releasegroepen nog vastleggen.
- Release notes-template: scope/milestone, features, fixes, technische verbeteringen, security, breaking changes, migratie-instructies en bekende beperkingen. Automatiseer vanuit issue/PR-metadata.
- CI/CD moet wijzigingsbewust zijn: documentatie-only geen appdeploy; alleen noodzakelijke builds, tests en deploys; gedeelde contractwijzigingen activeren afhankelijke lagen.
- Database: geen automatische dry-run, Neon-branch of database-deployment enkel omdat een merge plaatsvindt. Bij nieuwe/gewijzigde migraties relevante tests en uitvoering; ook relevante database-integratietests mogen een geïsoleerde branch nodig hebben. Verwijder tijdelijke branches automatisch. Bij releases verifiëren welke migraties daadwerkelijk nog openstaan; sla noodzakelijke migraties niet over.
- Infrastructure as Code en reproduceerbare omgevingen, waar mogelijk onder geverifieerd budget.
- **Proef:** valideer end-to-end Cloudflare Rust Worker → Neon Postgres, lokale tests, tijdelijk geïsoleerde gegevens, selectieve CI, releaseproces en kosten. Native Rust-domeintests én WASM build/Worker-runtime testen. Geen publieke proef zonder bescherming.

## 7. Roadmap: acht epics voor MVP

De milestones hieronder zijn functionele werkpakketten. De exacte GitHub-milestones/releasenummers en losse issues worden na dit document uitgewerkt; geen voltooiingsdatums of schattingen vastgesteld. Epics mogen itereren en overlappen waar afhankelijkheden dit toelaten; security en testbaarheid vanaf start, niet pas aan het eind.

### Epic 1 — Development Foundation
**Doel:** een betrouwbare autonome ontwikkelstraat, nog vóór productfeatures.
- M1 Repository & Architecture: monorepo; frontend- en backendmappenstructuur, ADR's, naamgeving, modulegrenzen; architectuurcontroles en GitHub-templates/branchbeleid; verplichte projectspecifieke GitHub-identiteit en veilige lokale/cloudcredentials (E01-M01-07); Cloudflare/Rust/Neon proeffeature.
- M2 Agentic Development: AGENTS.md, rules, skills, spec-driven workflow, TDD, review en findings.
- M3 Quality & Testing: testinfrastructuur, linting, CI, architectuurgates en benchmarks.
- M4 Supply Chain Security: package/versievalidatie, 48-uursregel, lockfiles, scanning en WASM-checks.
- M5 Infrastructure & Deployment: IaC, local development, één afgeschermde deployed development en productie (twee permanente Neon-branches zodra beide nodig zijn), selectieve migraties/deployments en kostentelemetrie.
- M6 Release Management: milestone-conventies, versioning, release notes, feature flags, handmatige merges.
**DoD:** agent kan de proefopdracht volgens de workflow verwerken, tests en quality gates aantoonbaar doorlopen, zonder ongewenste deploys of onnodig creditverbruik; eigenaar kan veilig reviewen en mergen.

### Epic 2 — Application Foundation
**Doel:** werkende technische basis zonder D&D-specifieke functionaliteit.
- Backend, API-contract, uniforme foutafhandeling.
- Data layer, Neon, databaseadapter en migraties.
- Vue/TypeScript strict, routing, responsive basislayouts.
- Eigen design system, tokens, domeinscheiding, documentatie en componenttests.
- Application services: configuratie, logging, monitoring, API-communicatie.
**DoD:** lagen werken samen; lokale en afgeschermde deployments zijn reproduceerbaar en testbaar. Vooralsnog Engels; basisaccessibility. Geen publieke app totdat toegangscontrole uit Epic 3 functioneert.

### Epic 3 — Identity & Campaign Management
**Doel:** veilige campagneomgeving.
- Authentication (e-mail/wachtwoord, verificatie, herstel, alleen uitnodiging).
- Authorization (rollen, tenant/campagne-isolatie).
- Campaign Management (aanmaken, wijzigen, archiveren).
- Player Management (account, link/code, intrekken).
- Security & Abuse Prevention (rate limits, sessies, kosten).
**DoD:** DM kan veilig een campagne aanmaken en spelers uitnodigen; onbevoegde en cross-tenant toegang wordt geblokkeerd en getest.

### Epic 4 — D&D Rules Engine
**Doel:** onafhankelijke Rust-regelmodule voor D&D 5e 2014.
- Ruleset foundation + versie.
- Character calculations, XP en milestone leveling.
- Spell mechanics en spellbibliotheek.
- Gameplay mechanics (damage/heal/conditions/initiative/rests).
- Rule validation & DM overrides.
**DoD:** geïmplementeerde regels kloppen aantoonbaar volgens gekozen, geverifieerde regels en testgevallen; de pure module is los van Cloudflare en Neon testbaar.

### Epic 5 — Character Management
**Doel:** volledige digitale sheet voor fysieke speelsessies.
- Character profile met eigen invoer.
- Character progression.
- Inventory management.
- Gameplay state (HP, goud, slots, spells via autocomplete, statuseffecten).
- DM control (audit, override, undo/correctie).
**DoD:** speler gebruikt één digitale sheet tijdens gehele sessie; DM kan wijzigingen controleren en corrigeren.

### Epic 6 — Encounter Management
**Doel:** eenvoudige administratieve combatondersteuning.
- Encounter setup met handmatige NPC's/vijanden.
- Initiative tracker met handmatige worp en automatische volgorde.
- Combat management.
- Rewards/XP.
- Encounter history en herbruikbare, accountoverstijgende monstertemplates.
**DoD:** DM kan een volledige encounter beheren; templates zijn bruikbaar in volgende encounters zonder oude encounterstatus te muteren.

### Epic 7 — Session Management
**Doel:** geschiedenis en notities bruikbaar voor hele party.
- Session lifecycle.
- Campaign timeline.
- Location management.
- Note management met visibility.
- Session history/search.
**DoD:** deelnemers kunnen chronologisch sessies raadplegen; verborgen DM-notities zijn niet toegankelijk voor spelers. Echte tijdstempels consistent.

### Epic 8 — MVP Validation & Release
**Doel:** functioneel, veilig en betrouwbaar 1.0.0.
- Functionele validatie tegen acceptatiecriteria.
- Pilot in eigen campagne (meerdere sessies), tweede pilot optioneel.
- Security, rechten en tenant-isolatie valideren.
- Performance en kosten valideren; afgesproken benchmarks.
- Documentatie, herstelprocedures, release notes en officiële 1.0.0-release.
**DoD:** alle Must Haves zijn aantoonbaar afgerond; eigen campagne is succesvol gevalideerd; finale review/merge/release door eigenaar.

## 8. Post-MVP-backlog

- **Commercialization & Subscription Management (kandidaat-epic 9):** openbare product-/pricingpagina, registratiepagina met kosteninformatie, billingpagina, abonnementen, facturen en betaalintegratie. Beoogd goedkoop maandelijks abonnement voor DM die campagnes kan aanmaken; spelers gratis deelname aan uitgenodigde campagnes. Geen betaling of vrij registratieproces in 1.0.0.
- Begeleide character builder.
- Ruleset 2024, andere systemen en homebrew.
- Fysiek spel optioneel aanvullen met digitaal dobbelen en beurtnotificaties (polling/SSE/WebSockets/push/webhook eerst afwegen op behoefte en kosten).
- Worldbuilding (NPC's, verhaallijnen, eigen Leaflet-kaarten, markers en routehistorie), eventueel fictieve tijd.
- Native mobiele app/PWA; eventueel offline ondersteuning en gedeelde Rust-rules library.
- Personages kopiëren/overdragen tussen campagnes.
- Schema-per-tenant, eventueel eigen PostgreSQL-hosting en migratiepad.
- Afzonderlijke staging/test/acceptatiehosting wanneer schaal of risico dit vereist; nu bewust niet bouwen.
- Meertaligheid; eventueel inzage in character sheets van andere partyleden wanneer behoefte blijkt.
- Uitgebreide voorbereidingsfeatures en automatische sessiesamenvatting indien niet geselecteerd als Could Have.

## 9. Open besluiten en aanbevolen eerstvolgende stap
1. Technische proef voor Rust/WASM, Workers-runtime, API-framework, Neon Auth, databaseadapter/Hyperdrive, lokaal testen en kostenbewuste ontwikkel- en releasestraat.
2. Neon- en Cloudflare-planlimieten, rate-limitbeleid en omgevingsprovisioning verifiëren; geen onverwachte uitgaven toestaan.
3. Contentdekking/licentie en publicatiebeleid voor gedeelde gebruikersbibliotheek; voorkomen van duplicaten, onjuiste data en vertrouwelijke content.
4. Eigen Dungeon Master consulteren over echte workflow, vooral encountervoorbereiding, noodzakelijke sheetvelden en MVP-acceptatie.
5. Exacte folderstructuur, modulegrenzen, quality-gate thresholds, auth bootstrap en branching/versioning-ADR uitwerken.
6. Epic 1 milestones opdelen in kleine issues met afhankelijkheden, acceptatiecriteria en Definition of Done; vervolgens oplevervolgorde en releasegroepen bepalen.
7. Projectspecifieke GitHub-identiteit en credentialvoorziening valideren vóór de eerste commit/GitHub-actie; zie §5.5 en E01-M01-07.

Gebruik dit document als referentie voor Codex of andere agents, niet als toestemming om alle epics in één keer te implementeren. Stel per milestone een concrete specificatie vast, houd onbesliste technologiekeuzes open en bouw uitsluitend de overeengekomen scope.
