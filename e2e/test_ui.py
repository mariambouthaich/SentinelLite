"""Scénario de démonstration (§8.2 du guide) joué dans un vrai navigateur.

Prérequis : base VIDE (hors comptes et règles), API et interface démarrées, `pip install playwright`
puis `playwright install chromium`. Variables : E2E_URL, ADMIN_EMAIL, ADMIN_PASSWORD.
"""
import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SHOTS = ROOT / "docs" / "screenshots"
URL = os.getenv("E2E_URL", "http://localhost:5173")
EMAIL, PASSWORD = os.environ["ADMIN_EMAIL"], os.environ["ADMIN_PASSWORD"]


def shot(page, name):
    page.screenshot(path=SHOTS / f"{name}.png", full_page=True)


def main():
    errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        page.on("pageerror", lambda e: errors.append(str(e)))

        page.goto(f"{URL}/alerts")  # F01 : page privée sans session
        expect(page.get_by_role("button", name="Se connecter")).to_be_visible()
        shot(page, "01-connexion")
        page.get_by_label("E-mail").fill(EMAIL)
        page.get_by_label("Mot de passe").fill("mauvais-mot-de-passe")
        page.get_by_role("button", name="Se connecter").click()
        expect(page.get_by_role("alert")).to_contain_text("Identifiants incorrects")
        page.get_by_label("Mot de passe").fill(PASSWORD)
        page.get_by_role("button", name="Se connecter").click()
        expect(page.get_by_role("heading", name="Alertes")).to_be_visible()

        page.get_by_role("link", name="Événements").click()
        page.locator("input[type=file]").set_input_files(ROOT / "data" / "sample_logs.csv")
        page.get_by_role("button", name="Importer").click()
        expect(page.get_by_text("374 importées")).to_be_visible()
        page.get_by_role("button", name="Lancer l’analyse").click()
        expect(page.get_by_text("5 alerte(s) créée(s)")).to_be_visible()
        shot(page, "02-import")

        page.get_by_role("link", name="Tableau de bord").click()
        expect(page.get_by_test_id("Événements")).to_have_text("374")
        expect(page.get_by_test_id("Alertes")).to_have_text("5")
        shot(page, "03-tableau-de-bord")

        page.get_by_role("link", name="Alertes", exact=True).click()
        page.get_by_label("Gravité").select_option("high")
        expect(page.locator("tbody tr")).to_have_count(2)
        shot(page, "04-alertes-elevees")
        with page.expect_download() as download:
            page.get_by_role("link", name="Exporter en CSV").click()
        lines = Path(download.value.path()).read_text(encoding="utf-8").strip().splitlines()
        assert len(lines) == 3, lines

        page.get_by_role("link", name="Détail").first.click()
        expect(page.get_by_text("Événements déclencheurs")).to_be_visible()
        page.get_by_role("button", name="Marquer : Résolue").click()
        expect(page.get_by_role("button", name="Marquer : Résolue")).to_be_disabled()
        shot(page, "05-detail-alerte")
        page.reload()  # la session et le statut survivent au rechargement
        expect(page.get_by_role("button", name="Marquer : Résolue")).to_be_disabled()

        page.get_by_role("link", name="Anomalies").click()  # F09
        page.get_by_role("button", name="Lancer le modèle").click()
        expect(page.get_by_text("Évaluation sur le jeu synthétique")).to_be_visible(timeout=20000)
        shot(page, "06-anomalies")

        page.get_by_role("link", name="Administration").click()
        expect(page.get_by_text("alert_status_resolved")).to_be_visible()
        shot(page, "07-administration")

        page.set_viewport_size({"width": 390, "height": 800})
        page.get_by_role("link", name="Tableau de bord").click()
        expect(page.get_by_test_id("Alertes")).to_be_visible()
        assert page.evaluate("document.documentElement.scrollWidth") <= 390, "défilement horizontal mobile"
        page.set_viewport_size({"width": 1280, "height": 800})

        page.get_by_role("button", name="Déconnexion").click()
        expect(page.get_by_role("button", name="Se connecter")).to_be_visible()
        page.goto(f"{URL}/admin")
        expect(page.get_by_role("button", name="Se connecter")).to_be_visible()
        browser.close()
    assert not errors, errors
    print("SCÉNARIO NAVIGATEUR : OK")


if __name__ == "__main__":
    main()
