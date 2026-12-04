"""Command-line entry point: privascan <url> [--json]."""
import argparse
import json
import sys
from dataclasses import asdict

import requests

from . import __version__
from .checks import FAIL, run_all

ICONS = {"PASS": "[OK]  ", "WARN": "[!]   ", "FAIL": "[X]   "}


def scan(url: str, timeout: int = 15):
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    resp = requests.get(url, timeout=timeout, headers={"User-Agent": f"PrivaScanMX/{__version__}"})
    return resp.url, run_all(resp.url, dict(resp.headers), resp.text)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="privascan", description="Revisión básica de cumplimiento LFPDPPP para sitios web.")
    parser.add_argument("url", help="Sitio a revisar, p. ej. ejemplo.com.mx")
    parser.add_argument("--json", action="store_true", help="Salida en JSON")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    args = parser.parse_args(argv)

    try:
        final_url, findings = scan(args.url)
    except requests.RequestException as exc:
        print(f"Error al conectar: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps({"url": final_url, "findings": [asdict(f) for f in findings]}, ensure_ascii=False, indent=2))
    else:
        print(f"PrivaScan MX — {final_url}\n")
        for f in findings:
            print(f"{ICONS[f.status]}{f.check}: {f.message}")
            if f.reference:
                print(f"      Referencia: {f.reference}")
            for d in f.details:
                print(f"      - {d}")
    return 1 if any(f.status == FAIL for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
