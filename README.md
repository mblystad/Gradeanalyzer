# Gradeanalyzer

Python-verktøy som lager et boksplott og en Word-rapport fra to parede karakterkolonner i Excel. Utviklet som semesteroppgave i et grunnleggende Python-kurs ved USN.

## Kom i gang

Bruk Python 3.11 eller nyere. Klon prosjektet og installer pakkene i et virtuelt miljø:

```sh
git clone https://github.com/mblystad/Gradeanalyzer.git
cd Gradeanalyzer
python -m venv .venv
```

Aktiver miljøet med `source .venv/bin/activate` på macOS/Linux eller `.\.venv\Scripts\Activate.ps1` i Windows PowerShell. Deretter:

```sh
python -m pip install -r requirements.txt
python main.py dummy.xlsx --columns Grunnleggende Avansert --year 2026
```

Den medfølgende `dummy.xlsx` inneholder eksempeldata. Kommandoen krever ikke skrivebord, Excel eller Word. Fra et grafisk skrivebord kan du også kjøre `python main.py`, velge fil i dialogen og skrive kolonnenavn og år i terminalen. Den grafiske filvelgeren krever Tk (vanligvis `python3-tk` på Debian/Ubuntu).

## Egne data og rapporter

- Bruk en `.xlsx`-fil. Kolonnene i det første regnearket skal ha overskrift og numeriske heltallskarakterer fra 1 (stryk) til 6 (toppkarakter). La manglende verdier stå tomme.
- Bruk bare den parede t-testen når hver rad representerer to målinger av samme enhet. Programmet bruker komplette par i testen, men inkluderer enkeltkarakterer i deskriptiv statistikk selv om den andre karakteren på raden mangler. Det beregner ikke testen hvis den mangler datagrunnlag.
- Programmet lagrer `karakterrapport.docx` og `karakterer.png` under `Output/`. Angi `--output-dir` for å lagre andre steder. Samme mappe og filnavn overskrives ved ny kjøring.
- Bruk syntetiske data i delte eksempler, og ikke sjekk inn studentdata eller rapporter med personopplysninger.

Kjør kontrollene med `python -m unittest discover -s tests -v`.
