# Epic 01 — Development Foundation

**Datum:** 15 december 2026\
**Status:** conceptbacklog, klaar voor review; nog geen issues/repository aangemaakt. Omgevingsstrategie vereenvoudigd conform YAGNI.\
**Referentie:** dnd-dm-tool-project-blueprint.md, hoofdstukken 4–7.\
**Doel:** een reproduceerbare, kostenbewuste en veilige ontwikkelstraat waarin AI-agents zelfstandig kleine, geteste wijzigingen kunnen voorbereiden, met menselijke PR-review en merge.

## 1. Afbakening en afspraken

Deze epic levert de ontwikkelstandaarden, architectuurkaders, tooling en een minimale technische proef op. Geen productfeatures, volledige componentbibliotheek, productie-authenticatie, betaalfunctionaliteit, D&D-rules engine of generieke platformarchitectuur. Die vallen onder volgende epics.

- Monorepo, modulaire monoliet, hexagonale backend en domeingerichte frontend met Atomic Design binnen het gedeelde design system.
- Rust op Cloudflare Workers/WASM, Vue 3/TypeScript strict, PostgreSQL bij Neon; precieze API-, DB- en auth-adapters nog valideren.
- AI-toolonafhankelijk; Codex als eerste verwachte agent. Specification-driven en test-driven, Red–Green–Refactor.
- SOLID, KISS, YAGNI, Separation of Concerns, pragmatische DRY. Rule of Three voor herhaalde UI-implementaties; security, contracts en bedrijfsregels eerder centraliseren bij risico op drift.
- Geen agent-merge, geen publieke onbeveiligde app, geen onnodige database- of applicatiedeploys.
- Uitsluitend het GitHub-projectaccount `levibroeksma` voor projectcommits en GitHub-operaties, lokaal én in de cloud. Verplichte initiële configuratie en fail-closed controle volgens E01-M01-07 en blueprint §5.5.
- Voor nieuwe/gewijzigde dependencies: bestaans- en leeftijdscontrole (minimaal 48 uur) vóór installatie, inclusief transitieve dependencies; minimale dependencies.
- Echt gebruikte resources en planning worden gemeten. Geen budgetuitbreiding of betaalde dienst activeren zonder eigenaar.

## 2. Werkwijze en taakindeling

Elk ID is een voorgesteld GitHub-issue, geen daadwerkelijk aangemaakt issue. Gebruik labels epic:01, milestone:m01–m06 en passende scope (docs, backend, frontend, database, infra, ci, security, agentic). Eén issue heeft een begrensd resultaat; bij noodzakelijke splitsing blijft de relatie met de oorspronkelijke issue en milestone behouden.

Elke issue bevat doel, scope, afhankelijkheden, acceptatiecriteria en bewijs. Eerst specificeren; daarna test aantoonbaar laten falen (waar uitvoerbaar, ook scripts en checks), implementeren, testen en reviewen. Voor documentatie- of configuratietaken toetsen aan concrete assertions/checklists in plaats van kunstmatige productietests.

**Gemeenschappelijke DoD voor elke taak:**
- Acceptatiecriteria aantoonbaar afgevinkt met commando/resultaat of controleerbare documentatie.
- Relevante tests en checks groen; geen tests afzwakken om groen te krijgen.
- Geen buiten-scope wijzigingen; bevindingen afzonderlijk geregistreerd en gededupliceerd.
- Nieuwe afhankelijkheden gemotiveerd en conform beleid; geen ongecontroleerde installaties.
- Documentatie en ADR's bijgewerkt waar relevant; geen secrets in Git, logs of PR.
- Bestaande werking intact; contracts/migraties waar nodig compatible.
- PR met bewijs en beperkingen; menselijke review en merge vereist.
- Git-identiteit en GitHub-authenticatie voldoen aan E01-M01-07; nooit terugvallen op een ander account of credentials in bewijs opnemen.

**Prioriteitscodering:** P0 = vereist vóór reguliere agentimplementatie; P1 = vereist voor afronding Epic 1. Beide zijn Must Have binnen deze epic. Volgorde volgt de afhankelijkheden, niet de numerieke milestonevolgorde.

## 3. M01 — Repository & Architecture

### E01-M01-01 — Initialiseer monorepo en veilige bootstrap
**Prioriteit:** P0 | **Afhankelijkheden:** geen; repository moet beschikbaar zijn.\
**Scope:** initieel Git-project, README, AGENTS.md startpunt, gitignore, toolchainbeleid, minimale directorystructuur voor web/API/Rust-domein, db, infra, docs en tooling; nog geen ongecontroleerde frameworkinstallatie.
- [ ] Clonen en initiële lokale setup zijn reproduceerbaar.
- [ ] Secrets, lokale configuratie en gegenereerde artefacten worden uitgesloten; voorbeeldconfig bevat alleen placeholders.
- [ ] Er zijn geen lege toekomstige modules of productfeatures aangemaakt louter voor volledigheid.
**Bewijs:** directoryoverzicht, clean-checkout controle, documentatie.

### E01-M01-02 — Definieer backendgrenzen en Rust-workspace
**Prioriteit:** P0 | **Afhankelijkheden:** M01-01.\
**Scope:** ADR voor domeinen, use cases, ports/adapters, composition root en pure rules-library; Cloudflare-specifieke code uitsluitend in buitenlaag. Ontwerp nu, voeg alleen noodzakelijke minimale workspacebestanden toe.
- [ ] Domeinlaag mag geen Cloudflare-, DB- of HTTP-adapter importeren.
- [ ] Richting van afhankelijkheden en toegestane domeincommunicatie beschreven.
- [ ] Native tests en WASM-build zijn als afzonderlijke doelen voorzien.
**Bewijs:** ADR, afhankelijkheidsdiagram, workspace-skelet.

### E01-M01-03 — Definieer frontendarchitectuur en design system
**Prioriteit:** P0 | **Afhankelijkheden:** M01-01.\
**Scope:** Vue/TS strict, domeinen, generieke design-system primitives (atoms/molecules/organisms), pages/layouts, gedeelde utilities, imports, design tokens. Nog geen volledige bibliotheek.
- [ ] Domeinspecifieke componenten blijven in eigen domein; generieke componenten hebben geen domeinafhankelijkheid.
- [ ] Rule of Three en uitzondering voor semantisch gedeelde logica zijn met voorbeelden beschreven.
- [ ] Richtlijnen voor toegankelijkheid, responsive English UI en visueel testen opgesteld.
**Bewijs:** ADR en voorbeeldstructuur.

### E01-M01-04 — Leg coding standards en data-invarianten vast
**Prioriteit:** P0 | **Afhankelijkheden:** M01-02, M01-03.\
**Scope:** Rust/TS conventions, strict typing, foutafhandeling, functies met één verantwoordelijkheid, documentatie, logging, echte UTC-tijdstempels, tenantcontext en shared/platform/tenant data. Stel richtinggevende complexiteitsgrenzen voor.
- [ ] Eén centrale bron voor conventies, met verwijzingen vanuit AGENTS.md.
- [ ] SOLID/KISS/YAGNI/DRY en Rule of Three zijn expliciet gemaakt.
- [ ] Scheiding van API/domein/DB en centrale contracts/validatie vastgelegd; geen toekomstige schema-per-tenant provisioning.
- [ ] Afspraken over functionele en security-uitzonderingen; geen arbitraire harde LOC-limieten zonder onderbouwing.
**Bewijs:** rules-documenten, ADR voor data/tenantisolatie.

### E01-M01-05 — ADR-register, specificatie- en architectuurtemplates
**Prioriteit:** P0 | **Afhankelijkheden:** M01-01.\
**Scope:** documentatiestructuur, besluitstatussen, templates voor ADR, specificatie/acceptatiecriteria, module-README en architectuurdiagram.
- [ ] Besluit bevat context, opties, argumenten, gevolgen en status.
- [ ] Templates maken voorstel, beslissing en open vraag onderscheidbaar.
- [ ] Blueprint en dit plan kunnen als referentie worden opgenomen zonder duplicatie van de inhoud.
**Bewijs:** templates, voorbeeld-ADR, index.

### E01-M01-06 — GitHub repository- en PR-beleid
**Prioriteit:** P0 | **Afhankelijkheden:** M01-01, M01-05, M01-07.\
**Scope:** issue/PR-templates, branchconventies, labels, milestoneconventie, bescherming van develop/main met verplichte checks, menselijke merge en minimale agentrechten.
- [ ] PR-template bevat spec, scope, tests, dependencies, migratie-impact, security, kosten, feature flags en reviewbewijs.
- [ ] Repositorybeleid laat geen ongeautoriseerde automatische merge of directe push toe waar planinstellingen het ondersteunen.
- [ ] Goedgekeurd vervolg: PR-bases zijn permanent (`main` tijdens bootstrap, daarna `develop` voor regulier werk); geen tijdelijke werkbranch als base. Afhankelijk werk wacht op menselijke merge van prerequisites; zie [ADR 0001](../adr/0001-persistent-pr-bases.md).
- [ ] `delete_branch_on_merge` is ingeschakeld voor gemergede werkbranches; permanente `main`/`develop` zijn beschermd tegen verwijderen. Instellingen en gedrag aantonen; geen auto-merge.
- [ ] Goedgekeurd vervolg: verplichte statuschecks omvatten de bestaande Project identity-check en vereisen een bijgewerkte PR-branch (`strict_required_status_checks_policy: true`). Effectieve ruleset controleren; lokale/CI-success alleen bewijst geen mergeblokkade.
- [ ] Als repository/abonnement bescherming niet technisch toelaat, documenteer blokkade; niet stilzwijgend als afgedwongen markeren.
**Bewijs:** templates en configuratie-/gedragscontrole na repositorycreatie. Beschermingsinstellingen zijn een eigenaarsactie indien rechten ontbreken.

### E01-M01-07 — Project-specific GitHub Identity & Credential Management
**Prioriteit:** P0 | **Afhankelijkheden:** M01-01 (uitsluitend lokale voorbereiding, zonder commits of GitHub-acties).\
**Scope:** verplichte initiële projectconfiguratie volgens blueprint §5.5; vóór eerste commit of GitHub-actie. Nog geen uitwerking van tooling of scripts.
- [ ] Alle commits, inclusief eventuele geautomatiseerde commits, gebruiken de geverifieerde repository-specifieke Git-identiteit van `levibroeksma`; GitHub-acties zijn aantoonbaar geauthenticeerd als hetzelfde account.
- [ ] Lokaal controleert de agent het account vóór GitHub-operaties, wisselt indien nodig met `gh auth switch -u levibroeksma` en herstelt na afloop (ook bij fout/annulering) `<default-desktop-account>` met `gh auth switch -u <default-desktop-account>`. Isoleer projectcredentials waar mogelijk zonder globale wissel; parallelle agents mogen elkaars identiteit niet beïnvloeden.
- [ ] Cloud/Codex heeft in de benodigde uitvoeringsfasen veilige, projectspecifieke credentials met minimale rechten; gevalideerd als `levibroeksma`. Geen credentials in repository, AGENTS.md, gewone configuratie of logs.
- [ ] Bij ontbrekende/onverifieerbare of verkeerde identiteit/credentials blokkeert de actie; geen fallback. Instructies, repositoryconfiguratie, geteste lokale controles en onafhankelijke CI-controles borgen het beleid; menselijke merges blijven verplicht.
- [ ] Exacte commitnaam en geverifieerd e-mailadres, credentialtype en cloudondersteuning worden bij uitvoering vastgesteld; geen eigen credentialservice of GitHub App bouwen zonder concrete noodzaak (YAGNI).
**Bewijs:** later vast te stellen TDD-acceptatietests voor correcte/verkeerde identiteit, herstel en isolatie, cloudvalidatie en controle van commitmetadata zonder credentials te tonen.

### M01 DoD
Repository en documentatiekader zijn ingericht; mens en agent kunnen bepalen waar code thuishoort; grenzen en governance vastgelegd. Projectspecifieke GitHub-identiteit en credentialvoorziening zijn vóór reguliere Git-acties aantoonbaar geconfigureerd. De technische runtimeproef is onderdeel van M05/M06 en sluit M01's voorlopige runtimebesluit af.

## 4. M02 — Agentic Development

### E01-M02-01 — AGENTS.md en generieke instructiehiërarchie
**Prioriteit:** P0 | **Afhankelijkheden:** M01-04, M01-05, M01-07.\
**Scope:** gezamenlijke ingang, regels per scope, korte verwijzingen, toolonafhankelijke procedures; scheid eventuele Codex- en Claude-adapters.
- [ ] Agent kan bepalen welke regels gelden, waar tests staan en wat verboden is.
- [ ] Geen conflicterende dubbele kopieën; instructies verwijzen naar canonieke documenten.
- [ ] YAGNI, scopebewaking, geen merge en de verplichte GitHub-identiteit/credentialcontroles uit E01-M01-07 gelden expliciet.
**Bewijs:** instructies en voorbeeld van taakcontext.

### E01-M02-02 — Selecteer minimale skills/workflows
**Prioriteit:** P0 | **Afhankelijkheden:** M02-01, M04-01.\
**Scope:** vergelijk relevante Matt Pocock Engineering- en Superpowers-werkwijzen; kies of adapteer slechts nodig materiaal. Controleer herkomst, licentie, compatibiliteit en daadwerkelijke beschikbaarheid voordat installatie plaatsvindt.
- [ ] Capability-matrix voor brainstorm/spec, TDD, debugging, review en verificatie.
- [ ] Geen overlappende of tegenstrijdige primaire workflows.
- [ ] Werkwijzen beschikbaar als herbruikbare instructies, ook zonder specifieke AI-provider.
- [ ] Geen onnodige plugininstallatie.
**Bewijs:** keuze-ADR en verwijzingen; externe tools niet als verplicht markeren zonder validatie.

### E01-M02-03 — Specification-driven feature- en taskworkflow
**Prioriteit:** P0 | **Afhankelijkheden:** M01-05, M02-01, M02-02.\
**Scope:** proces van specificatie naar kleine technische issues en PR's, afhankelijkheden, acceptatiecriteria, risico en autonomie.
- [ ] Agent kan een goedgekeurde specificatie in afgebakende werkzaamheden splitsen.
- [ ] Onopgeloste eisen of kosten/security-impact worden geëscaleerd; geen nieuwe requirements verzinnen.
- [ ] Elke task linkt naar feature/milestone en traceerbare criteria.
**Bewijs:** voorbeeldspecificatie en issuebreakdown voor proeffeature.

### E01-M02-04 — TDD, debugging en onafhankelijke review
**Prioriteit:** P0 | **Afhankelijkheden:** M02-02, M02-03.\
**Scope:** Red–Green–Refactor; regressietest bij bugfix; gescheiden implementatie/reviewcontext waar mogelijk; verifieren vóór PR.
- [ ] Voor een voorbeeldwijziging is eerst een falende test aangetoond en daarna een groene test.
- [ ] Review behandelt correctness, architecture, duplicates, security, costs en scope.
- [ ] Bestaande tests niet afzwakken; ontbrekende tooling/uitvoer eerlijk rapporteren.
**Bewijs:** reviewer-checklist en voorbeeld test/reviewlog.

### E01-M02-05 — Finding-workflow en experimentevaluatie
**Prioriteit:** P1 | **Afhankelijkheden:** M01-06, M02-04.\
**Scope:** detectie en registratie van buiten-scope bugs/duplicatie/technische schuld/architectuurafwijkingen; gevoelige securityfinding privé behandelen. Metrieken voor autonome ontwikkeling.
- [ ] Agent zoekt eerst naar bestaande issue; nieuwe finding bevat bewijs, impact en verwijzing, geen ongevraagde fix.
- [ ] Onbeschikbare GitHub-rechten resulteren in lokale conceptfinding, niet in fictieve issue.
- [ ] First-pass acceptatie, menselijke correcties, regressies en doorlooptijd meetbaar zonder personen-/secretdata op te slaan.
**Bewijs:** issue-template, gesimuleerde duplicaat- en findingtest, metric-definities.

### M02 DoD
Een nieuwe agent kan zelfstandig van specifieke opdracht naar testbare PR komen, inclusief afzonderlijke review en findings. De eigenaar blijft finale reviewer/merger.

## 5. M03 — Quality & Testing

### E01-M03-01 — Herhaalbare native test- en lintcommands
**Prioriteit:** P0 | **Afhankelijkheden:** M01-04, M04-02.\
**Scope:** standaard lokale en CI-commands voor Rust en Vue/TS, formatting, lint, typecheck en tests; minimale toolchain.
- [ ] Één gedocumenteerde routine per scope; CI en lokaal gebruiken dezelfde checks.
- [ ] Strict TS; Rust-compile/lint en native domeintests werken.
- [ ] Negatieve fixtures tonen dat falende tests/typing de check laten falen.
**Bewijs:** commandlogs, gecontroleerde negatieve tests.

### E01-M03-02 — Architectuur- en duplicatiechecks
**Prioriteit:** P0 | **Afhankelijkheden:** M01-02, M01-03, M03-01.\
**Scope:** toegestane imports, domeingrenzen, cycli, duplicatiesignalering, complexiteitsbeleid. Houd toolafhankelijkheden minimaal.
- [ ] Verboden afhankelijkheid en cyclus veroorzaken aantoonbaar een falende gate waar technisch uitvoerbaar.
- [ ] Duplicatiecheck signaleert kandidaten; semantische review bepaalt passende abstractie.
- [ ] Regels maken gegenereerde bestanden en fixtures expliciet onderscheidbaar.
**Bewijs:** positieve/negatieve testfixtures, checkresultaten.

### E01-M03-03 — Integratie-, contract- en end-to-end harness
**Prioriteit:** P1 | **Afhankelijkheden:** M03-01, M05-01.\
**Scope:** testlagen en synthetische fixtures; API-contract smoke test, lokale databaseintegratie en minimale browsercheck, geen productfeatures.
- [ ] Testdata reproduceerbaar en niet afkomstig uit productie.
- [ ] Contractafwijking en kapotte integratie worden gedetecteerd.
- [ ] Geen cloudresource nodig voor snelle unitchecks; cloudtests expliciet gescheiden.
**Bewijs:** testmatrix, commandlogs en voorbeeld failures.

### E01-M03-04 — WASM build/runtime kwaliteitscontrole
**Prioriteit:** P1 | **Afhankelijkheden:** M03-01, M04-03, M05-02.\
**Scope:** Worker-target-build, lokale runtime smoke test en geldige bindingsconfiguratie; onderscheid native tests.
- [ ] Pure logica native getest en Worker code voor WASM gebouwd.
- [ ] Incompatibele dependency of ontbrekende binding geeft duidelijk falende check.
- [ ] Geen echte deploy nodig om de standaardcontrole uit te voeren.
**Bewijs:** native/WASM/runtime resultaten.

### E01-M03-05 — Benchmarking en meetbeleid
**Prioriteit:** P1 | **Afhankelijkheden:** M03-01, M05-02.\
**Scope:** benchmark harness en reproduceerbaar meetprotocol voor latency, CPU/memory, frontend en later databasequeries; kostenmetingen in M05.
- [ ] Eerste baseline met omstandigheden en beperkingen vastgelegd.
- [ ] Benchmarks signaleren aanvankelijk; geen arbitraire blokkerende performancegrenzen.
- [ ] Criteria voor stabiele baseline en toekomstige regressiebudgetten beschreven.
**Bewijs:** benchmarkrapport en reproduceerbare opdracht.

### M03 DoD
Relevante checks zijn lokaal en in CI uitvoerbaar, architectuurafwijkingen worden gedetecteerd en benchmarkmethodiek bestaat. Volwaardige producttests volgen per feature.

## 6. M04 — Supply Chain Security

### E01-M04-01 — Dependency policy en bootstrap threat model
**Prioriteit:** P0 | **Afhankelijkheden:** M01-01, M01-04.\
**Scope:** trusted registries, 48-uursregel, transitieve versies, lockfiles, dependency minimalism, scripts/buildcode, registryfouten, toolchain en pluginherkomst.
- [ ] Pre-install check verplicht; geen onbekende package/versie of ontbrekende betrouwbare publicatietijd stilzwijgend accepteren.
- [ ] Vooraf bestaande vertrouwde tooling inventariseren; bootstrap van checktool zelf mag niet buiten beleid plaatsvinden.
- [ ] Noodpatch-uitzondering alleen als expliciet voorgestelde procedure met menselijke goedkeuring, documentatie en risico; geen automatische bypass.
**Bewijs:** policy, threat model, reviewcriteria.

### E01-M04-02 — Implementeer en test pre-install dependencycheck
**Prioriteit:** P0 | **Afhankelijkheden:** M04-01.\
**Scope:** tooling voor npm en Cargo die exacte kandidaatversies en opgeloste lockfile entries valideert vóór download/installatie/uitvoering van packagecode. Onderzoek veilige resolve-only aanpak; gebruik bestaande vertrouwde tools waar mogelijk.
- [ ] Onbestaande naam/versie, te jonge versie, onbetrouwbare herkomst, ontbrekende metadata en onbereikbaar registry blokkeren.
- [ ] Transitive afwijking blokkeert eveneens; tests dekken 47u59m versus 48u.
- [ ] Ongewijzigde, eerder gevalideerde lockfiles blijven reproduceerbaar; geen onnodige her-resolutie.
- [ ] Normale agent- en CI-installatiepaden roepen de gate vooraf aan; directe bypass beperken/zichtbaar maken waar tooling dit toelaat.
- [ ] Als veilige preview/resolutie niet haalbaar blijkt, blokkeer betreffende dependencywijziging en rapporteer het in plaats van eerst te installeren.
**Bewijs:** unit- en negatieve fixtures, commandlogs, controle van bootstrap.

### E01-M04-03 — WASM-compatibiliteit en lockfile governance
**Prioriteit:** P1 | **Afhankelijkheden:** M04-02, M01-02.\
**Scope:** Cargo features/targetcompatibiliteit, versiepinning, lockfiles npm/Cargo, verschil tussen metadata-validatie vóór installatie en echte buildtest daarna.
- [ ] Worker-dependencies worden op relevante targetcompatibiliteit beoordeeld en vervolgens gebouwd na veilige installatie.
- [ ] Onbedoelde lockfiledrift en incompatibele build falen.
- [ ] Directe en transitieve dependencywijzigingen zichtbaar in PR.
**Bewijs:** fixtures, lockfilecheck, WASM buildbewijs later via M03-04.

### E01-M04-04 — Vulnerability, secret en dependency review
**Prioriteit:** P1 | **Afhankelijkheden:** M04-02, M01-06.\
**Scope:** passende dependency- en secretscans, kwetsbaarheidsbeleid, afwijkende install scripts, minimale privileges en periodieke rapportage.
- [ ] Testfinding en synthetische secret worden gedetecteerd; geen echte secrets gebruiken.
- [ ] Severity-/exploitabilitybeleid en uitzonderingprocedure gedocumenteerd; blokkerende gevallen expliciet.
- [ ] Geen claim dat ouder dan 48 uur gelijkstaat aan veilig.
**Bewijs:** scannerresultaten met synthetische cases en policy.

### M04 DoD
Nieuwe dependencies worden vóór uitvoering gevalideerd; lockfiles en scans zijn afdwingbaar in normale workflow, met expliciete beperking waar universele handhaving technisch niet gegarandeerd is. Policy wordt niet door agents omzeild.

## 7. M05 — Infrastructure & Deployment

**MVP-omgevingsmodel:** local development (lokale DB/fixtures, geen permanente Neon-branch), afgeschermde deployed development (één permanente Neon-branch) en production (één permanente Neon-branch, pas provisionen wanneer nodig). Test en acceptatie zijn procesfasen in deployed development, geen afzonderlijke hostingomgevingen. Tijdelijke Neon-branches alleen aantoonbaar noodzakelijk en automatisch opruimen. Later uitbreidbaar via IaC zonder nu staging te provisionen.

### E01-M05-01 — Omgevings- en budgetontwerp
**Prioriteit:** P0 | **Afhankelijkheden:** M01-02, M01-04.\
**Scope:** local development, afgeschermde deployed development en production; een Neon-projectaccount (planlimieten nog te verifiëren) en Cloudflare; inventariseer daadwerkelijke planlimieten, opties voor private preview, provisioning en IaC.
- [ ] Omgevingsmatrix met toegang, secrets, DB, toegestane resources en triggers.
- [ ] Plan maximaal twee permanente Neon-branches (development/productie); lokaal geen permanente cloudbranch; geen aparte T/A/staging-hosting.
- [ ] Test- en acceptatiecontroles vinden plaats in afgeschermde deployed development; productie pas provisionen wanneer nodig.
- [ ] Budgetgrenzen en waarschuwingen op basis van geverifieerde accountinformatie; onbekende waarden staan open.
- [ ] Geen publieke database-app zonder toegangscontrole; geen paid resource zonder eigenaar.
- [ ] IaC-keuze (OpenTofu waar passend), geen Kubernetes.
**Bewijs:** ADR, omgevingsmatrix, budgetoverzicht; wacht op accounttoegang indien vereist.

### E01-M05-02 — Rust/Cloudflare Worker proef
**Prioriteit:** P1 | **Afhankelijkheden:** M01-02, M04-02, M05-01.\
**Scope:** minimaal Worker health endpoint lokaal, testbare use case en WASM-build; evalueer API-framework (Axum of eenvoudiger Worker-router) en runtimebeperkingen. Geen publiek deploy.
- [ ] Health check werkt in lokale Worker-runtime; native domeintest los van Worker.
- [ ] Cloudflare-specifieke dependency blijft buiten pure logic.
- [ ] API-keuze gemotiveerd met haalbaarheid, dependencygrootte en onderhoudbaarheid; documenteer alternatief.
**Bewijs:** tests, buildlogs, ADR.

### E01-M05-03 — Neon/PostgreSQL databaseadapter proef
**Prioriteit:** P1 | **Afhankelijkheden:** M05-01, M05-02, M04-02.\
**Scope:** minimale lokale synthetische DB-read/write via port/adapter; onderzoek Hyperdrive/tokio-postgres tegenover SQLx of relevante optie op WASM. Gebruik echte Neon-branch alleen als nodig en toegestaan.
- [ ] Geen vendor-specifieke API in domeinlaag.
- [ ] Synthetische gegevens veilig lezen/schrijven; transactie- en foutgevallen testen.
- [ ] Runtimecompatibiliteit, connection management, kosten en lokaal testpad aangetoond of expliciet geblokkeerd.
- [ ] Auth-compatibiliteit (Neon Auth) alleen technisch onderzoeken; geen volledige accounts.
**Bewijs:** adapterkeuze-ADR, native en runtime tests, verbruiksmeting bij toegestane remote proef.

### E01-M05-04 — Reproduceerbare lokale omgeving en IaC
**Prioriteit:** P1 | **Afhankelijkheden:** M05-01, M05-02, M05-03.\
**Scope:** Docker voor lokale services indien nuttig, config templates, secrets via geschikte mechanismes, infra-plan/apply scheiding.
- [ ] Clean checkout kan lokale proef draaien zonder productiecredentials.
- [ ] Herhaalbare plannen; remote apply alleen voor goedgekeurde omgeving. IaC kan later een extra omgeving toevoegen, maar maakt die nu niet aan.
- [ ] Deployed development en productie geïsoleerd met gescheiden secrets/rechten; tijdelijke tests afgeschermd. Geen productiegegevens of secrets in agentcontext.
**Bewijs:** clean-checkout test, IaC plan, configuratiecheck.

### E01-M05-05 — Selectieve CI en dependency-aware impactdetectie
**Prioriteit:** P1 | **Afhankelijkheden:** M03-01, M03-02, M04-02, M01-06.\
**Scope:** GitHub Actions met betrouwbare wijzigingsdetectie per frontend/backend/database/shared contracts/tooling/docs; standaard testcommands en securitygates.
- [ ] Testmatrix: docs-only => geen appdeploy of Neon; FE-only => FE-checks; BE-only zonder migratie => relevante BE-checks maar geen migratie; shared contract => beide relevante lagen; migratie => relevante DB-checks.
- [ ] Wijzigingen aan CI/policy activeren eigen checks; onbekende impact faalt veilig of draait relevante controles, zonder onnodige remote resources.
- [ ] Required checks hebben eenduidige status ook als jobs bewust overslaan; geen bypass via path filters.
- [ ] Builds, tests en deployments zijn aparte besluiten (niet iedere merge deployt).
**Bewijs:** gesimuleerde change sets en CI-logs.

### E01-M05-06 — Databasebranching en migratiebeleid
**Prioriteit:** P1 | **Afhankelijkheden:** M05-03, M05-05.\
**Scope:** migratiecontrole, tijdelijke Neon-branches op werkelijk benodigde databaseproeven, synthetische fixtures, cleanup en releasecontrole van pending migraties.
- [ ] Geen database dry-run, branch of deployment door merge alleen; ook geen bij docs/FE-only. Geen extra permanente test-/acceptatiebranches.
- [ ] Nieuwe/gewijzigde migraties testen; voor noodzakelijke database-integratietests expliciet geïsoleerde lokale of remote DB gebruiken.
- [ ] Pending migraties per doelomgeving worden bij toepasselijke release gecontroleerd/uitgevoerd; herhaalde run veroorzaakt geen dubbele migraties.
- [ ] Tijdelijke branches na succes, fout en annulering opruimen; voorstel voor TTL/reconciliatie van achterblijvende branches.
- [ ] Geen productiegegevens als fixture; geen automatische destructieve migraties zonder review.
**Bewijs:** testmatrix, lokale migratiefixture, remote cleanupbewijs indien toegestaan.

### E01-M05-07 — Veilige deployment, verbruiksbewaking en herstel
**Prioriteit:** P1 | **Afhankelijkheden:** M05-04, M05-05, M05-06, M04-04.\
**Scope:** afgeschermde deployment, logging zonder geheimen, kostenmetingen, backup/herstelprocedure en rollback/forward-fix richtlijn.
- [ ] Alleen gewijzigde, release-goedgekeurde componenten deployen; geen onnodige dry-run.
- [ ] Niet-geautoriseerde bezoeker komt niet bij proef of DB; geef bewijs van afscherming.
- [ ] Resources/credits zichtbaar; alarmen en limieten waar ondersteund; geen betaalopschaling automatisch.
- [ ] Hersteltest met synthetische data; migratieherstel apart beoordelen van approllback.
**Bewijs:** afgeschermde smoke test of expliciet lokaal alternatief zolang account ontbreekt, meting, herstelrunbook.

### M05 DoD
Gevalideerde Worker→Postgres-verbinding, reproduceerbare omgevingen, selectieve CI/CD en geteste branch-/migratielevenscyclus. Geen publieke proef en geen onnodige kosten. Ontbrekende cloudtoegang blokkeert alleen het remote bewijs, niet het lokale werk; milestone blijft dan formeel open.

## 8. M06 — Release Management

### E01-M06-01 — Milestone- en branching-ADR
**Prioriteit:** P1 | **Afhankelijkheden:** M01-06, M02-03.\
**Scope:** featurebranches → develop → test en acceptatie in afgeschermde deployed development → main; PR's per DB/BE/FE, releasegroep per GitHub milestone, kleine backwards-compatible wijzigingen en één menselijke eigenaar van merges.
- [ ] Definieer wat een milestone gereed maakt, wanneer release-PR opent en hoe meerdere scope-PR's worden gebundeld.
- [ ] Onvolledige feature of milestone kan niet onbedoeld in productie komen.
- [ ] Bij overlappende milestones expliciet bepalen welke commits een release bevat; geen blind vertrouwen op issue-labels.
- [ ] Neem de goedgekeurde [branch lifecycle-beslissing](../adr/0001-persistent-pr-bases.md) over: permanente PR-bases, sequentiële prerequisites en automatische verwijdering van gemergede werkbranches. `develop` blijft bestaan na een release-PR naar `main`; geen stacked PR-bases.
**Bewijs:** ADR en voorbeeldscenario met drie PR's.

### E01-M06-02 — Automatische versioning en release notes
**Prioriteit:** P1 | **Afhankelijkheden:** M06-01, M05-05.\
**Scope:** SemVer 0.x.y voor prereleaseontwikkeling, RC's voor acceptatie, definitieve versie/tag pas op main; eerste officiële release 1.0.0 na Epic 8. Release notes-template en automatisch metadata verzamelen.
- [ ] Proefdraaien op testfixtures; geen tag vóór main.
- [ ] Herhaalde releasejob idempotent; inconsistent milestone/versie blokkeert.
- [ ] Template bevat scope, features, fixes, techniek, security, breaking changes, migraties en beperkingen.
- [ ] Exacte versieafleiding en uitzonderingen vastgesteld in ADR; geen officiële 1.0.0-tag in deze epic.
**Bewijs:** versie- en release-note fixtures, gesimuleerde workflow.

### E01-M06-03 — Minimal feature flags
**Prioriteit:** P1 | **Afhankelijkheden:** M05-02, M06-01.\
**Scope:** eenvoudige veilige defaults/config voor één proeffeature, geen externe flagdienst. Backend zorgt waar relevant dat verborgen feature niet via directe API-call toegankelijk is.
- [ ] Flag off/on getest en verifieerbaar in acceptatie.
- [ ] Eigenaar, doel en verwijdermoment geregistreerd; flags zijn geen vervanging voor autorisatie.
- [ ] Geen onnodige flag-infrastructuur.
**Bewijs:** tests en voorbeeldconfig.

### E01-M06-04 — Volledige technische proef en eindvalidatie Epic 1
**Prioriteit:** P1 | **Afhankelijkheden:** M02-05, M03-03, M03-04, M03-05, M04-04, M05-07, M06-02, M06-03.\
**Scope:** één minimale synthetische proeffeature, opgesplitst in composable DB-, backend- en frontendwijzigingen; bijvoorbeeld een afgeschermde development-only status/record-pagina. Geen echte D&D-data. Hergebruik proeven uit M05.
- [ ] Spec, TDD, review en menselijke merges zichtbaar; afzonderlijke PR's houden applicatie werkend.
- [ ] Deeltaken worden in één milestone gebundeld en integraal getest.
- [ ] Positieve en negatieve dependency/CI-tests, architectuurgates en flagtests aantoonbaar.
- [ ] Validatie bevestigt dat docs-only en no-migration scenario geen onnodig Neon-verbruik/deploy veroorzaken.
- [ ] Afscherming, kosten, branchcleanup, release candidate en gesimuleerde versie/release-notes gecontroleerd.
- [ ] Verwijder tijdelijke proefdata/infra waar niet nodig; maak eindrapport met open risico's, geen publieke release.
**Bewijs:** geïntegreerde acceptatiechecklist, PR-links na repositorycreatie, logs, metrics en besluiten.

### M06 DoD
De complete workflow levert een gecontroleerde 0.x-releaseproef (of een gesimuleerde release bij ontbrekende rechten) op, met definities van release-eenheden, versioning, feature flags en menselijke controle. Geen echte 1.0.0.

## 9. Aanbevolen uitvoeringsvolgorde

1. **Bootstrap en ontwerp:** M01-01 (lokale voorbereiding zonder commit/GitHub-actie) → M01-07 (identiteit/credentials vóór eerste commit of GitHub-actie) → M01-02 t/m M01-06 (interne afhankelijkheden volgen), M05-01.
2. **Veilige dependencies vóór installaties:** M04-01 → M04-02.
3. **Agentic basis:** M02-01 → M02-02 → M02-03 → M02-04; M02-05.
4. **Technische checks en spikes:** M03-01/02, M04-03/04, M05-02/03/04; daarna M03-03/04/05.
5. **CI/deployment:** M05-05 → M05-06 → M05-07.
6. **Release:** M06-01 → M06-02/03 → M06-04.

Onafhankelijke taken mogen parallel zodra prerequisites gereed zijn, maar alleen met duidelijk gescheiden wijzigingsscope. M04 vóór package-installaties, zelfs wanneer dat M01/M03 vertraagt. Geen cyclische prerequisites; deps verwijzen naar taken binnen deze epic (korte IDs Mxx-yy).

### Releasegroepen en planning
De zes milestones zijn de overeengekomen inhoudelijke groepen. Niet iedere groep hoeft onmiddellijk naar een publiek endpoint te deployen; alleen complete, geaccepteerde groepen kunnen een definitieve main-versie krijgen. Definitieve releasevolgorde en commitafbakening bepalen in M06-01, inclusief eventuele prereleasegroepen om cross-milestone dependencies veilig af te handelen. Geen vaste datums of uren geschat vóór repository, tooling en accounts zijn beoordeeld.

## 10. Nog te beslissen vóór daadwerkelijke uitvoering

- Repositorynaam, eigenaar, zichtbaarheid en toegangsrechten; geen GitHub-actie gestart. Verplicht projectaccount staat vast: `levibroeksma`; exacte geverifieerde commitidentiteit, credentialvoorziening en cloudcompatibiliteit bepalen in M01-07.
- Exacte planlimieten Cloudflare/Neon, beschikbare CI-minuten, budgetalerts, afscherming van deployed development en moment van productieprovisioning. Extra omgeving pas bij aantoonbare behoefte.
- Definitieve apparaat-/toolchainversies, package-manager en bootstrapmethode na policyvalidatie.
- Concrete API-, database- en auth-adapterkeuzes pas na proeven; Neon Auth is kandidaat.
- Grenzen voor architectuur/complexiteit, vulnerability gates, stabiele performancebaselines.
- Mapping tussen werkpakketten/GitHub-milestones en definitieve releaseversies; geen onvolledige features publiek.
- Eventuele gecontroleerde nooduitzondering op de 48-uursregel, uitsluitend na eigenaarbesluit.

## 11. Epic 1 — eindacceptatie

- [ ] Alle zes milestones voldoen aan hun DoD; geen open P0/P1-blokkades.
- [ ] Repository/documentatie geven mensen en agents heldere modulegrenzen en standaarden.
- [ ] E01-M01-07 is afgerond: projectidentiteit en GitHub-authenticatie zijn lokaal en in cloud aantoonbaar geborgd; verkeerd account blokkeert en desktopaccount wordt bij wisselen hersteld.
- [ ] Dependencycheck is bewezen vóór installatie, inclusief transitieve versies en fail-closed gevallen.
- [ ] Autonome workflow levert kleine, onafhankelijke, geteste PR's met bewijs; eigenaar reviewt en merget.
- [ ] Cloudflare/Rust/WASM/Neon proef is technisch aangetoond binnen afgesproken kosten en beveiliging.
- [ ] Selectieve CI/CD voorkomt onnodige migratietests, branchcreatie en deployments; noodzakelijke checks blijven actief.
- [ ] Alleen local development, deployed development en production zijn voorzien, met maximaal twee permanente Neon-branches; geen aparte T/A/staging-hosting. Test en acceptatie zijn aantoonbaar behouden.
- [ ] Versioning en releasesimulatie functioneren; geen publieke app of officiële 1.0.0.
- [ ] Open ontwerpbeslissingen zijn opgelost of expliciet overgedragen naar de juiste epic.
- [ ] Pas na acceptatie starten reguliere productfeatures uit Epic 2 en volgende epics.

**Handoff:** wanneer de repository beschikbaar is, neem dit document samen met de blueprint op als planning; laat de eigenaar de scope goedkeuren, maak vervolgens de GitHub-milestones en issues met deze IDs en volg de afhankelijkheden. Start met M01-01 als lokale voorbereiding, gevolgd door M01-07 vóór eerste commit of GitHub-actie; implementeer niet de volledige applicatie.
