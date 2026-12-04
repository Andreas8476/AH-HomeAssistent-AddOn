#!/usr/bin/env python3
"""Erzeugt Screenshots des ASKOHEAT+-Dashboards (Desktop und Smartphone).

Zweck: das Layout visuell prüfen, ohne ein Gerät in der Hand zu haben. Das
Skript startet einen headless Chromium, meldet sich mit einem langlebigen
Zugangstoken an Home Assistant an und speichert je Ansicht (= je Gerät) und
je Bildschirmgröße einen Screenshot.

Voraussetzungen (Alpine/HA-Host):
    apk add chromium font-noto-emoji
    pip install playwright        # nur die Python-Bibliothek, kein Browser-Download

Das Token legt der Nutzer selbst an: Profil -> Sicherheit -> "Langlebige
Zugangstoken". Es wird NICHT im Repo gespeichert, sondern aus der Umgebung
(HA_TOKEN) oder einer Datei (--token-file) gelesen.

Verwendung:
    HA_TOKEN=... python3 preview.py --out /tmp/preview
    python3 preview.py --token-file ~/.ha_token --url http://localhost:8123 --out /tmp/preview
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

# (Name, Breite, Höhe, mobil?)
VIEWPORTS = [
    ("desktop", 1440, 900, False),
    ("tablet", 820, 1180, True),
    ("phone", 390, 844, True),
]
DASHBOARD_PATH = "askoheat-plus"


def auth_storage(base_url: str, token: str) -> str:
    """localStorage-Eintrag, mit dem das HA-Frontend den Token als Anmeldung akzeptiert."""
    tokens = {
        "access_token": token,
        "token_type": "Bearer",
        "expires_in": 1800,
        "hassUrl": base_url,
        "clientId": base_url + "/",
        "expires": 4_102_444_800_000,  # Jahr 2100
        "refresh_token": "",
    }
    return json.dumps(tokens)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url", default="http://localhost:8123")
    ap.add_argument("--token-file")
    ap.add_argument("--out", default="preview")
    ap.add_argument("--chromium", default="/usr/bin/chromium")
    ap.add_argument("--views", nargs="*", help="Pfade der Ansichten (Standard: alle Ansichten des Dashboards)")
    args = ap.parse_args()

    token = os.environ.get("HA_TOKEN") or (
        Path(args.token_file).expanduser().read_text().strip() if args.token_file else ""
    )
    if not token:
        print("Kein Token: HA_TOKEN setzen oder --token-file angeben.", file=sys.stderr)
        return 2

    view_paths: list[str] = args.views or []
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=args.chromium,
            args=["--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage"],
        )
        for name, width, height, mobile in VIEWPORTS:
            ctx = browser.new_context(
                viewport={"width": width, "height": height},
                device_scale_factor=2 if mobile else 1,
                is_mobile=mobile,
                has_touch=mobile,
                locale="de-DE",
            )
            ctx.add_init_script(
                f"localStorage.setItem('hassTokens', JSON.stringify({auth_storage(args.url, token)}));"
            )
            page = ctx.new_page()
            if not view_paths:
                # Ansichten direkt aus Home Assistant lesen: das Dashboard wird
                # seit v0.16.0 von der Integration zur Laufzeit erzeugt.
                page.goto(f"{args.url}/{DASHBOARD_PATH}", wait_until="networkidle")
                page.wait_for_timeout(2000)
                view_paths = page.evaluate(
                    """async (p) => (await document.querySelector('home-assistant').hass
                        .callWS({type: 'lovelace/config', url_path: p})).views.map(v => v.path)""",
                    DASHBOARD_PATH,
                )
            for view in view_paths:
                page.goto(f"{args.url}/{DASHBOARD_PATH}/{view}", wait_until="networkidle")
                page.wait_for_timeout(4000)  # Karten rendern asynchron
                # Das Dashboard scrollt in einem inneren Container; die Seitenhöhe
                # dafür vergrößern, damit der Screenshot die ganze Ansicht zeigt.
                total = page.evaluate(
                    """() => { const m = document.querySelector('home-assistant')
                        ?.shadowRoot?.querySelector('home-assistant-main')
                        ?.shadowRoot?.querySelector('ha-panel-lovelace')
                        ?.shadowRoot?.querySelector('hui-root');
                      return Math.max(document.documentElement.scrollHeight, m ? m.scrollHeight : 0); }"""
                )
                page.set_viewport_size({"width": width, "height": max(height, min(int(total or height), 6000))})
                page.wait_for_timeout(1500)
                target = out / f"{view}_{name}.png"
                page.screenshot(path=str(target), full_page=True)
                print("wrote", target)
            ctx.close()
        browser.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
