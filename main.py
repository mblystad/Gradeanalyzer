import argparse
from pathlib import Path

import matplotlib
import pandas as pd
from docx import Document
from docx.shared import Inches
from scipy.stats import ttest_rel

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def build_report(source, first, second, year, output_dir):
    source = Path(source)
    data = pd.read_excel(source, engine="openpyxl")
    data.columns = data.columns.map(lambda name: str(name).strip())
    columns = [first.strip(), second.strip()]
    if columns[0] == columns[1]:
        raise ValueError("Velg to forskjellige karakterkolonner.")

    grades = pd.DataFrame(index=data.index)
    for name in columns:
        if list(data.columns).count(name) != 1:
            raise ValueError(f"Fant ikke én entydig kolonne med tittelen {name!r}.")
        values = data[name].replace(r"^\s*$", float("nan"), regex=True)
        numeric = pd.to_numeric(values, errors="coerce")
        if (values.notna() & ~numeric.isin(range(1, 7))).any():
            raise ValueError(f"{name}: bruk heltall fra 1 til 6, eller la manglende felt stå tomme.")
        if not numeric.notna().any():
            raise ValueError(f"{name}: kolonnen har ingen karakterer.")
        grades[name] = numeric

    report = Document()
    report.add_heading(f"Karakterrapport for {year}", 0)
    report.add_paragraph(f"Kildedokument: {source.name}")

    for name in columns:
        values = grades[name].dropna()
        report.add_heading(name, 1)
        sd = f"{values.std():.2f}" if len(values) >= 2 else "ikke beregnbart"
        report.add_paragraph(
            f"Antall: {len(values)}. Gjennomsnitt: {values.mean():.2f}. Standardavvik: {sd}. "
            f"Antall stryk (1): {int(values.eq(1).sum())}. "
            f"Antall toppkarakterer (6): {int(values.eq(6).sum())}."
        )

    report.add_heading("Paret t-test", 1)
    pairs = grades.dropna()
    differences = pairs[columns[0]] - pairs[columns[1]]
    if len(pairs) < 2 or differences.nunique() < 2:
        report.add_paragraph(
            f"Testen ble ikke beregnet ({len(pairs)} komplette par). Den krever minst "
            "to komplette par og variasjon i forskjellene mellom parene."
        )
    else:
        test = ttest_rel(pairs[columns[0]], pairs[columns[1]])
        conclusion = "signifikant forskjell" if test.pvalue < 0.05 else "ingen signifikant forskjell"
        report.add_paragraph(
            f"Tosidig paret t-test: {len(pairs)} komplette par, df = {len(pairs) - 1}, "
            f"p = {test.pvalue:.4g}. Ved alfanivå 0,05: {conclusion}."
        )

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    plot_path = output_dir / "karakterer.png"
    report_path = output_dir / "karakterrapport.docx"
    figure, axes = plt.subplots(figsize=(7.5, 3.5), layout="constrained")
    try:
        grades.plot.box(title=f"Karakterer – {year}", ylim=(0.5, 6.5), ax=axes)
        figure.savefig(plot_path, dpi=130)
    finally:
        plt.close(figure)
    report.add_picture(str(plot_path), width=Inches(5.7))
    report.save(report_path)
    return report_path, plot_path


def main():
    parser = argparse.ArgumentParser(description="Lag Word-rapport og boksplott fra to parede karakterkolonner.")
    parser.add_argument("source", nargs="?", type=Path, help="Excel-arbeidsbok (.xlsx)")
    parser.add_argument("--columns", nargs=2, metavar=("FØRSTE", "ANDRE"))
    parser.add_argument("--year")
    parser.add_argument("--output-dir", type=Path, default=Path("Output"))
    args = parser.parse_args()

    try:
        if args.source is None:
            from tkinter import Tk
            from tkinter.filedialog import askopenfilename

            root = Tk()
            root.withdraw()
            try:
                filename = askopenfilename(parent=root, filetypes=[("Excel-arbeidsbok", "*.xlsx")])
            finally:
                root.destroy()
            if not filename:
                return
            source = Path(filename)
            columns = args.columns or [input("Første kolonnenavn: "), input("Andre kolonnenavn: ")]
            year = args.year or input("År for rapporten: ")
        else:
            source = args.source
            columns = args.columns
            year = args.year
            if columns is None or year is None:
                parser.error("Oppgi --columns og --year sammen med en Excel-fil.")
        if source.suffix.lower() != ".xlsx":
            parser.error("Bruk en .xlsx-arbeidsbok.")
        report_path, plot_path = build_report(source, *columns, year, args.output_dir)
    except Exception as exc:
        parser.exit(1, f"Kunne ikke lage rapporten: {exc}\n")
    print(f"Rapport: {report_path.resolve()}\nBoksplott: {plot_path.resolve()}")


if __name__ == "__main__":
    main()
