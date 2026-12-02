#!/usr/bin/env python3
"""
Nahrání vlastního hlasového balíčku do vysavače Dreame / Mi Robot Vacuum-Mop 2 Ultra
(model dreame.vacuum.p2150a) přes lokální MIoT protokol (python-miio).

Zařízení má pro tento model nekompletní named-action mapping v knihovně python-miio
(set_voice chybí), ale podle oficiální MIoT specifikace (home.miot-spec.com/spec/
dreame.vacuum.p2150a) je instalace hlasu ve skutečnosti zapisovatelná VLASTNOST,
ne akce:

    siid = 7 (služba "audio")
    piid = 4 ("set-voice" / nastaveni personalizovaneho hlasu)
    hodnota = JSON string: {"id": "<kod>", "url": "<http(s) odkaz na .tar.gz>",
                             "md5": "<md5 souboru>", "size": <velikost v bajtech>}

DŮLEŽITÉ: kód "EN" nejde přepsat (chráněný výchozí jazyk). Použijte jiný,
nepoužitý kód (např. "US", "CZ", vlastní libovolný string – zkuste víc variant,
pokud jedna selže s code -1 bez pokusu o stažení).

Instalace přes `miiocli ... set_voice` SELŽE hláškou
"Unable to find set_voice in the mapping" – proto tento skript jde rovnou
přes knihovnu miio.MiotDevice a set_property_by, ne přes CLI.

POZNÁMKA PRO WINDOWS/POWERSHELL: volání stejné věci přes `miiocli set_property_by`
z příkazové řádky je nespolehlivé – PowerShell mrví escapování uvozovek v JSONu.
Proto tento skript, spuštěný přímo přes `python install_voice.py`.

Použití:
    python install_voice.py --ip 192.168.0.218 --token <32znakovy token> \
        --url http://<IP_tveho_PC>:8000/ostravaCZ.tar.gz \
        --md5 e9bda1e1b54c93bea11527865dd841f3 \
        --size 1635716 \
        --id US

Soubor ostravaCZ.tar.gz musí být dostupný na zadané URL (nejjednodušeji: spustit
`python -m http.server 8000` ve složce se souborem, na stejné síti jako vysavač).
"""

import argparse
from miio import MiotDevice


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--ip", required=True, help="Lokální IP adresa vysavače")
    parser.add_argument("--token", required=True, help="32znakový MIoT token zařízení")
    parser.add_argument("--url", required=True, help="URL, ze které si vysavač stáhne .tar.gz balíček")
    parser.add_argument("--md5", required=True, help="MD5 checksum balíčku")
    parser.add_argument("--size", required=True, type=int, help="Velikost balíčku v bajtech")
    parser.add_argument("--id", default="US", help="Jazykový kód (NE 'EN' – ten je chráněný). Výchozí: US")
    args = parser.parse_args()

    dev = MiotDevice(ip=args.ip, token=args.token)

    value = (
        '{"id":"%s","url":"%s","md5":"%s","size":%d}'
        % (args.id, args.url, args.md5, args.size)
    )

    print(f"Posílám: siid=7 piid=4 value={value}")
    result = dev.set_property_by(7, 4, value)
    print(result)

    code = result[0].get("code") if result else None
    if code == 0:
        print("OK – vysavač požadavek přijal a měl by si balíček stáhnout.")
        print("Zkontroluj za chvíli: miiocli dreamevacuum --ip ... --token ... status")
        print('(řádek "Voice package" by měl ukazovat zvolený --id)')
    else:
        print(f"Vysavač vrátil code={code} (0 = úspěch). Zkus jiný --id, pokud je -1.")


if __name__ == "__main__":
    main()
