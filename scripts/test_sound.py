#!/usr/bin/env python3
"""
Spustí na vysavači zkušební přehrání aktuálně nastaveného hlasového balíčku
(MIoT akce siid=7 / aiid=2 = "zkouška hlasu" dle oficiální specifikace
home.miot-spec.com/spec/dreame.vacuum.p2150a).

Použití:
    python test_sound.py --ip 192.168.0.218 --token <32znakovy token>
"""

import argparse
from miio import MiotDevice


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--ip", required=True, help="Lokální IP adresa vysavače")
    parser.add_argument("--token", required=True, help="32znakový MIoT token zařízení")
    args = parser.parse_args()

    dev = MiotDevice(ip=args.ip, token=args.token)
    result = dev.raw_command("action", {"did": "test", "siid": 7, "aiid": 2, "in": []})
    print(result)


if __name__ == "__main__":
    main()
