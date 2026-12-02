# Formatki produktowe DAMBAT

Formatki specyfikacji produktu wysyłane producentom do uzupełnienia (kontrola zamówień).

- `formatka_dynamiczna.html` – źródło prawdy: formularz z wyborem typu produktu (15 typów), PL/EN, eksport CSV/druk.
- `pdf/` – wypełnialne PDF-y, po jednym na typ produktu.
- `src/` – generator PDF.
- `STYLE.md` – kolory, typografia, zasady treści i układu.

## Budowanie PDF
```
pip install reportlab pymupdf
node src/extract_types.js        # HTML -> types.json
python3 src/gen_layout.py        # układ -> *_base.pdf + manifest.json
python3 src/add_widgets.py       # pola formularza -> *.pdf
```
Uruchamiać w katalogu z `formatka_dynamiczna.html`. Zmiany treści robimy w HTML (obiekt `TYPES`), PDF-y generujemy na jego bazie.
