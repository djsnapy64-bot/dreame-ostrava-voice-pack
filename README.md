# Ostravský hlasový balíček pro Dreame / Mi Robot Vacuum-Mop 2 Ultra

Vlastní český hlasový balíček pro robotický vysavač s mopem, nahrazující
anglické hlasové hlášky vysavače ostravským/slezským slangem.

## ⚠️ Upozornění

**Tento balíček je napsaný v těžkém ostravském/slezském nářečí a obsahuje
vulgarismy a hrubou mluvu.** Je to komediální/osobní projekt, ne oficiální
lokalizace. Pokud ti doma vulgární hlášky vadí (děti, citlivější uši v
domácnosti), tenhle balíček není pro tebe – instaluj na vlastní riziko a
uvážení. Ukázka stylu:

> *„Kaj je kurva koš na prach? Dejte mi ho tam, bo nemam kam srat ten bordel."*
> *„Baterka v piči, valim se nabit. Jak se našťavim, budu fachčit dal."*

## Pro jaké zařízení je to určené

- **Model:** Mi Robot Vacuum-Mop 2 Ultra
- **Interní MIoT model:** `dreame.vacuum.p2150a`
- Balíček byl vytvořený a otestovaný **přesně na tomto modelu**. Jiné modely
  Dreame/Xiaomi vysavačů mají jiný seznam zvukových ID a jiné MIoT mapování –
  tenhle balíček by u nich mohl buď nefungovat, nebo (pokud přijme instalaci)
  přehrávat špatné/nesedící hlášky pro daný kontext. Seznam 101 ID v tomto
  repozitáři (viz [`phrases.csv`](phrases.csv)) odpovídá přesně zvukovým
  souborům, které tento model skutečně používá (ověřeno stažením a rozbalením
  originálního balíčku z Xiaomi CDN pro tento konkrétní model).

## Co je v repozitáři

| Soubor/složka | Obsah |
|---|---|
| `audio/ostravaCZ.tar.gz` | Hotový balíček – 101 × `.ogg` (Ogg Vorbis, ~16 kHz, loudness-normalizováno na -14 LUFS) |
| `phrases.csv` | Kompletní seznam všech 101 ID a jejich český/ostravský text (2 ID jsou nehlasové tóny zapnutí/vypnutí) |
| `scripts/install_voice.py` | Skript pro nahrání balíčku do vysavače |
| `scripts/test_sound.py` | Skript pro přehrání zkušebního zvuku po instalaci |

MD5 balíčku: `e9bda1e1b54c93bea11527865dd841f3` (1 635 716 bajtů)

## Jak vznikl

1. Stažen originální oficiální anglický hlasový balíček pro `dreame.vacuum.p2150a`
   z Xiaomi CDN, aby se zjistilo přesné formátování archivu (gzipovaný tar,
   ploché `<id>.ogg` soubory) a přesný seznam 101 ID, která tento model používá.
2. Text všech 101 hlášek přepsán do ostravského nářečí (autorská úprava).
3. Audio vygenerováno přes ElevenLabs TTS (`eleven_multilingual_v2`).
4. Converze a loudness-normalizace přes `ffmpeg` (`loudnorm=I=-14:LRA=1:TP=-1`, 16 kHz mono OGG).
5. Zabaleno do `tar.gz` se stejnou strukturou jako originál.
6. Nahráno do vysavače přes `python-miio` (viz níže) – **ne** přes oficiální
   appku, protože Xiaomi pro tento model češtinu vůbec nenabízí.

## Instalace

### 1. Získej lokální token a IP vysavače

Token lze získat buď přes [Xiaomi Cloud Tokens Extractor](https://github.com/PiotrMachowski/Xiaomi-cloud-tokens-extractor)
(aktivně udržovaný, na rozdíl od staršího `micloud`), nebo z modifikované appky
Mi Home. IP adresu vysavače zjistíš např. v seznamu zařízení na routeru.

### 2. Nainstaluj python-miio

```bash
pip install python-miio
```

(Pozn.: na Windows může být potřeba `pip install "click==8.1.7"` kvůli
nekompatibilitě novějších verzí `click` s `python-miio 0.5.12`.)

### 3. Zpřístupni soubor `ostravaCZ.tar.gz` na síti

Vysavač si balíček stáhne sám přes HTTP, takže ho potřebuje odněkud stáhnout.
Nejjednodušší je spustit jednoduchý HTTP server ve složce se souborem, na
stejné síti jako vysavač:

```bash
cd audio
python -m http.server 8000
```

Soubor pak bude dostupný na `http://<IP_tveho_PC>:8000/ostravaCZ.tar.gz`.

### 4. Spusť instalační skript

```bash
python scripts/install_voice.py \
    --ip 192.168.0.XXX \
    --token xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx \
    --url http://<IP_tveho_PC>:8000/ostravaCZ.tar.gz \
    --md5 e9bda1e1b54c93bea11527865dd841f3 \
    --size 1635716 \
    --id US
```

Pokud dostaneš v odpovědi `code: 0`, povedlo se – v okně s HTTP serverem by se
měl zároveň objevit záznam o stažení souboru vysavačem. Stav ověříš přes:

```bash
miiocli dreamevacuum --ip 192.168.0.XXX --token xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx status
```

Řádek `Voice package` by měl ukazovat zvolený `--id`.

### 5. Otestuj zvuk

```bash
python scripts/test_sound.py --ip 192.168.0.XXX --token xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

## Technické detaily / proč je potřeba vlastní skript

Knihovna `python-miio` má pro tenhle model (`dreame.vacuum.p2150a`) neúplné
MIoT mapování – named akce `set_voice` je v knihovně definovaná jenom pro
úplně jiný, starší model (`dreame.vacuum.mc1808`), takže
`miiocli dreamevacuum ... set_voice ...` vždy selže hláškou
`Error: Unable to find set_voice in the mapping`.

Podle oficiální MIoT specifikace
([home.miot-spec.com/spec/dreame.vacuum.p2150a](https://home.miot-spec.com/spec/dreame.vacuum.p2150a))
ale instalace vlastního hlasu u tohoto modelu **není akce, ale zapisovatelná
vlastnost**:

```
siid = 7   (služba "audio" – 主机语音相关服务)
piid = 4   (vlastnost "set-voice" – 设置个性化语音, pouze zápis, formát string)
```

Hodnota je JSON string:

```json
{"id": "US", "url": "http://...", "md5": "...", "size": 1635716}
```

**Důležité:** kód `"id": "EN"` (výchozí anglický balíček) **nejde přepsat** –
zařízení ho chrání a vrátí `code: -1` bez jakéhokoliv pokusu o stažení. Použij
jiný, nepoužitý kód (např. `US`).

**Pozn. pro Windows/PowerShell:** volání stejné věci přímo přes
`miiocli dreamevacuum ... set_property_by 7 4 '{"id":...}'` je nespolehlivé –
PowerShell má zlozvyk mrvit escapování uvozovek uvnitř JSONu předávaného
externímu `.exe`, takže se k zařízení často dostane poškozený řetězec. Proto
tento repozitář obsahuje `install_voice.py`, který jde rovnou přes knihovnu
(`miio.MiotDevice.set_property_by`) a žádné shellové escapování nepotřebuje.

## Licence / odpovědnost

Tohle je neoficiální komunitní úprava, není nijak spojená s Xiaomi/Dreame.
Používáš na vlastní riziko – nahrání vlastního balíčku může v teorii (i když
nebylo pozorováno) způsobit nestabilitu hlasového modulu; v nejhorším případě
lze vždy nahradit zpátky originálním (oficiálním) balíčkem stejným postupem.
