# Nexum Hosting — Hosted Agent Zero

Hostet AI-agent (Agent Zero) — norsk vert, klar på minutter | Nexum (/nb/)
- (/nb/agent.html#underthehood)
- (/nb/#pricing)
- (/nb/agent.html#meetyouragent)
- (/nb/#faq)
- (/nb/about.html)(/)(https://billing.nxm.nu/login)(https://billing.nxm.nu/products/agent-zero)

Nexum Hosting · Agent Zero · *.nxm.nu 

# Din egen AI-agent, klar på minutter. Norsk vert.

Tilgjengelig direkte i nettleseren, på ditt eget tilpassede subdomene. Kjører i isolerte containere med krypterte per-agent-nettverk. Bruk den med TLS (HTTPS) på dittdomene.nxm.nu — provisionert automatisk etter betaling. [Velg en plan](https://nexumhosting.net/nb/#pricing)[Slik fungerer det](/nb/agent.html)
- Automatisk provisjonering 
- Per-agent isolasjon 
- Klarna & kort 
- Norsk operatør 

## Hva du får

Én plan dekker alt. Ingen skjulte gebyrer. 

### Dedikert Agent Zero-instans

Agenten din kjører i et strengt isolert eget miljø med dedikerte ressursgrenser for CPU, RAM og prosesser — ingen nabo-støy. 

### Egen adresse på nxm.nu

Agenten din får sin egen sikre adresse på brukernavn.nxm.nu, med kryptert HTTPS-tilgang håndtert automatisk. 

### Nettverksisolasjon

Hver agent lever på sitt eget private krypterte nettverk. Agenter når ikke hverandre — bare du når din. 

### Agent-kreditt inkludert

Alle planer inkluderer kreditsaldo til modellbruk fra første dag. Top-ups kun med forhåndsdefinerte beløp. 

[Mer om hva agenten kan →](/nb/agent.html#underthehood)

## Velg din plan

Faste priser. Måned for måned. Avslutt når du vil. 

### Small

$16 /mnd CPU (snitt maks) 1.6 RAM (maks) 3200 MB Prosessgrense 600 Inkludert kreditt $10 Drift Alltid på [Velg Small](https://billing.nxm.nu/products/agent-zero/small-agent-zero/checkout)

Mest populær 

### Medium

$21 /mnd CPU (snitt maks) 2 RAM (maks) 3500 MB Prosessgrense 600 Inkludert kreditt $15 Drift Alltid på [Velg Medium](https://billing.nxm.nu/products/agent-zero/medium-agent-zero/checkout)

### Large

$32 /mnd CPU (snitt maks) 2.5 RAM (maks) 4500 MB Prosessgrense 1000 Inkludert kreditt $25 Drift Alltid på [Velg Large](https://billing.nxm.nu/products/agent-zero/large-agent-zero/checkout)

Tilpasset 

### Professional

fra $70 /mnd Ressurser Samme som Large + prioritet Domene Eget domene Tilgang Privat nettverk (valgfritt) Oppsett 24-48 t · $20 gebyr 

Tilpasset oppsett. $70-$300/mnd avhengig av behov. Valgfri dedikert server for team eller brukere med høye behov — $50 oppsettgebyr + kostnader. 

Alle priser i USD. 

## Slik fungerer det

Fire steg. Null manuelt oppsett. 
- 1 

### Velg plan og betal

Klarna eller kort via Stripe i kundeportalen på billing.nxm.nu. Ingen binding. 
- 2 

### Betaling verifiseres

Systemet re-verifiserer fakturaen server-side før noe opprettes. Fail-closed: ingen betaling, ingen agent. 
- 3 

### Agenten provisioneres

Agenten din opprettes i sitt eget isolerte miljø med dedikerte ressurser og subdomene — fullt automatisert. 
- 4 

### Logg inn og kjør

Du får innloggingsdetaljer. Agenten står på brukernavn.nxm.nu. Start, stopp og forny fra portalen. 

Skjermet, ikke eksponert 

Agenten din står aldri direkte eksponert mot internett. Den ligger bak en reverse proxy med kill-switch og to-faktor-autentisering — kun du kan nå agentens web UI, etter innlogging. 

[Se nærmere på hvordan det fungerer →](/nb/agent.html#how)

Hvor raskt er agenten min klar? 

Etter bekreftet betaling starter provisjoneringen automatisk. Betalingen re-verifiseres sikkert, agenten din opprettes i sitt eget isolerte miljø, og innloggingsdetaljene leveres — normalt på 2-3 minutter, helt automatisk. Kan jeg oppgradere eller nedgradere senere? 

Ja. Planene er faste tiers (Small, Medium, Large). Bytte gjøres i kundeportalen; ressursgrensene gjelder ved neste omstart av instansen din. Hvilke betalingsmetoder støttes? 

Klarna, bankkort og PayPal via Stripe — alt håndteres i kundeportalen på billing.nxm.nu. Er det binding? 

Nei. Du betaler måned for måned og kan avslutte når som helst. Hvor kjører agentene? 

I vårt eget sikre datasenter i Europa (Tyskland). Lav latens fra hele Nord-Europa. Hvor isolert er min agent? 

Hver agent kjører i et strengt isolert miljø med minimale systemrettigheter, harde prosessgrenser og sitt eget private krypterte nettverk. Agenter kan ikke nå hverandre — bare du kan nå din egen agent. Hvordan betales modellbruk? 

Alle planer inkluderer kreditsaldo. Top-ups er faste, forhåndsdefinerte beløp. Agenten din kjører på sin egen dedikerte API-nøkkel, med en månedlig kredittgrense — du kan fylle på med mer når du trenger det. Smart modellvalg gjør at kreditten varer lenger: agenten kan kombinere en sterk modell for planlegging med effektive modeller for rutinesteg. Hva skjer hvis jeg ikke fornyer? 

Du får varsler før forfall. Uteblir betalingen, suspenderes agenten etter en kort grace-periode — den slettes ikke med en gang. Etter suspensjon flyttes dataene dine til kald-lager, der de bevares i minst 3 måneder offline med mindre du ber oss om å slette dem. Tidligere kunder kan reaktivere agenten sin. Ta kontakt for å redde eller gjenopprette filene dine. Hva får jeg med Professional? 

Professional er vår tilpassede plan for bedrifter, team og profesjonelle brukere. Du får samme ressurser som Large — men med høyere prioritet på ressurser, slik at agenten din beholder sin del selv når en node er travel. Du kan bruke ditt eget domene i stedet for brukernavn.nxm.nu, og for maksimal sikkerhet kan vi begrense tilgangen slik at agenten kun nås via ditt eget private virtuelle nettverk — ingenting eksponeres offentlig i det hele tatt. Du får også tettere og mer personlig support. Trenger du mer, setter vi opp en dedikert server kun for deg — enkelt-tenant, med plass til flere agenter slik at teammedlemmer eller brukere med høye behov også kan ha hver sin agent. Oppsett gjøres innen 24-48 timer. Professional koster fra $70/mnd (opp mot rundt $300/mnd avhengig av behov) med $20 oppsettgebyr; dedikert server har $50 oppsettgebyr i tillegg til server- og domenekostnader. Interessert? Send e-post til bjorn@nxai.no eller meld @NexumBjorn på Telegram (t.me/NexumBjorn) for et tilbud. Kan jeg leie min egen AI-agent? 

Ja. Nexum Hosting kjører din egen Agent Zero-instans på en ekte Linux-maskin i en isolert container med kryptert nettverk — med egen subdomene, fra $16/mnd. Den er typisk i drift i løpet av få minutter etter verifisert betaling. Er en hostet AI-agent trygg? 

Ja. Agenten din kjører i en isolert, kryptert container på eget privat nettverk, bak tofaktorinnlogging — med en kill-switch som holder web UI og domene låst til du har logget inn. Ingen delt filsystem med andre kunder. 

## Velg en plan[Kom i gang](https://billing.nxm.nu/products/agent-zero)

- (/nb/agent.html#underthehood)
- (/nb/#pricing)
- (/nb/agent.html#meetyouragent)
- (/nb/#faq)
- (/nb/about.html)
- (/nb/about.html)
- (/nb/terms.html)
- (/nb/privacy.html)
- (https://billing.nxm.nu/login)
- (https://t.me/+dyneo8fNnBFiNGM8)
- (https://t.me/NexumBjorn)

Vi bruker ikke sporings-cookies — nettleseren din lagrer bare små lokale innstillinger på dette nettstedet (temavalget ditt og dette varselet). 

[Personvern](/nb/privacy.html)Avslå OK
