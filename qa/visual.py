"""Recorrido Playwright sobre una instancia local ya iniciada."""
import argparse
import csv
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

SECTIONS = ["Resumen general", "Movilidad internacional", "Recursos académicos", "Financiación", "Inserción laboral"]


def run(args):
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=args.channel)
        page = browser.new_page(viewport={"width": args.width, "height": 900}, reduced_motion="reduce")
        page.goto(args.url)
        page.locator(".mast h1").wait_for(timeout=45000)
        args.output.mkdir(parents=True, exist_ok=True)
        for mode in args.profiles:
            for index, name in enumerate(SECTIONS):
                sidebar = page.get_by_test_id("stSidebar")
                if args.width < 768 and page.get_by_test_id("stExpandSidebarButton").is_visible():
                    page.get_by_test_id("stExpandSidebarButton").click()
                if index == 0:
                    sidebar.get_by_role("combobox").click()
                    page.get_by_role("option", name=mode, exact=True).click()
                sidebar.get_by_text(name, exact=True).click()
                expect(page.get_by_role("heading", name=name, exact=True).first).to_be_visible(timeout=30000)
                if args.width < 768 and sidebar.get_by_role("combobox").is_visible():
                    page.get_by_test_id("stSidebarCollapseButton").click()
                page.wait_for_timeout(650)
                expect(page.get_by_test_id("stException")).to_have_count(0)
                assert page.get_by_test_id("stMetric").count() or page.get_by_test_id("stPlotlyChart").count()
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                assert page.get_by_test_id("stMain").evaluate("(e) => e.scrollTop") < 20, (mode, name)
                if mode == "Comparar":
                    expect(page.locator(".institution-readout header strong")).to_have_text(["UPV", "KTH", "Chalmers"])
                    expect(page.locator(".institution-readout").last).to_be_in_viewport()
                if mode == "Comparar" and index in (0, 2):
                    group = page.locator('[class*="st-key-comparison_trends_"]').first
                    charts = group.get_by_test_id("stPlotlyChart")
                    expect(charts).to_have_count(3)
                    expect(group.locator("strong")).to_have_text(["UPV", "KTH", "Chalmers"])
                    for chart in charts.all():
                        expect(chart.locator(".scatterlayer .trace")).to_have_count(1)
                    if args.width >= 1200:
                        tops = [chart.bounding_box()["y"] for chart in charts.all()]
                        assert max(tops) - min(tops) < 3, tops
                if mode == "Comparar" and index == 3:
                    for key in ("common_income", "common_expenses"):
                        chart = page.locator(f".st-key-{key}").get_by_test_id("stPlotlyChart")
                        expect(chart).to_have_count(1)
                        expect(chart.locator(".legendtext")).to_have_text(["UPV", "KTH", "Chalmers"])
                        traces = chart.locator(".scatterlayer .trace")
                        expect(traces).to_have_count(3)
                        for trace in traces.all():
                            expect(trace.locator(".point")).to_have_count(6)
                        expect(chart.locator(".xtick text")).to_have_text([str(year) for year in range(2019, 2025)])
                    chart.scroll_into_view_if_needed()
                    chart.screenshot(path=args.output / "comparar-gastos.png")
                    page.get_by_test_id("stMain").evaluate("(e) => e.scrollTo({top: 0, behavior: 'instant'})")
                if mode in ("KTH", "Chalmers", "Comparar") and index == 4:
                    title = "Resultados por población e indicador" if mode == "Comparar" else "Establecimiento laboral por área doctoral"
                    expect(page.get_by_text(title, exact=True)).to_be_visible()
                    expect(page.get_by_test_id("stPlotlyChart").first.locator(".barlayer .trace")).to_have_count(3 if mode == "Comparar" else 1)
                page.screenshot(path=args.output / f"{mode.lower()}-{index + 1}.png")
                if mode == "UPV" and index == 1:
                    select = page.get_by_role("combobox", name="Curso académico")
                    select.click()
                    option = page.get_by_role("option").first
                    course = option.inner_text().strip()
                    option.click()
                    center = page.get_by_role("combobox", name="Centro", exact=True)
                    center.fill("BELLAS ARTES")
                    option = page.get_by_role("option").filter(has_text="BELLAS ARTES").first
                    selected = option.inner_text().strip()
                    option.click()
                    page.keyboard.press("Escape")
                    source = Path(__file__).resolve().parents[1] / "data/processed/upv_titulaciones_eda.csv"
                    with source.open(encoding="utf-8-sig", newline="") as stream:
                        expected = [r for r in csv.DictReader(stream) if r["CURSO"] == course and r["CENTRO"].strip() == selected]
                    assert expected, (course, selected)
                    page.get_by_text(f"Consultar registros · {len(expected)}", exact=True).click()
                    with page.expect_download() as downloaded:
                        page.get_by_text("Descargar CSV", exact=True).click()
                    with downloaded.value.path().open(encoding="utf-8-sig", newline="") as stream:
                        rows = list(csv.DictReader(stream))
                    assert rows and all(row["CURSO"] == course and row["CENTRO"].strip() == selected for row in rows)
                print(f"{mode} / {name}", flush=True)
        browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://127.0.0.1:8543")
    parser.add_argument("--channel", default="msedge")
    parser.add_argument("--width", type=int, default=1440)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--profiles", nargs="+", default=["UPV", "KTH", "Chalmers", "Comparar"])
    run(parser.parse_args())
