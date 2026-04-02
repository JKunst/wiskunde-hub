# 📐 Wiskunde Hub

Samenwerkingsplatform voor wiskunde bovenbouw (havo/vwo).

## Snel starten

```bash
pip install -r requirements.txt
streamlit run app.py
```

Open http://localhost:8501 in je browser.

## Structuur

```
wiskunde-hub/
├── app.py                     # Startpagina
├── pages/
│   ├── 1_📋_Curriculum.py     # Curriculum overzicht & volgorde
│   ├── 2_🧠_Taken.py          # Takenbank (BTC)
│   └── 3_📝_Toetsen.py        # Toets samenstellen → Word
├── data/
│   ├── curriculum.yaml        # Alle onderwerpen per stream
│   └── taken/                 # Elke taak = apart YAML-bestand
├── templates/                 # Word-templates (later)
└── utils/
    ├── filters.py             # Gedeelde filter-logica
    └── export_docx.py         # Word-export
```

## Streams

| Code   | Niveau | Jaar | Vak         |
|--------|--------|------|-------------|
| h4wia  | HAVO   | 4    | Wiskunde A  |
| h4wib  | HAVO   | 4    | Wiskunde B  |
| h5wia  | HAVO   | 5    | Wiskunde A  |
| h5wib  | HAVO   | 5    | Wiskunde B  |
| v4wia  | VWO    | 4    | Wiskunde A  |
| v4wib  | VWO    | 4    | Wiskunde B  |
| v5wia  | VWO    | 5    | Wiskunde A  |
| v5wib  | VWO    | 5    | Wiskunde B  |
| v6wia  | VWO    | 6    | Wiskunde A  |
| v6wib  | VWO    | 6    | Wiskunde B  |

## Taken toevoegen

Via de app (Taken → Nieuwe taak) of handmatig: maak een `.yaml` bestand in `data/taken/`. Zie `de_onmogelijke_som.yaml` als voorbeeld.

## Deployment

- **Lokaal**: `streamlit run app.py`
- **Streamlit Cloud**: Push naar GitHub, connect op [share.streamlit.io](https://share.streamlit.io)
- **Schoolserver**: Docker of direct Python
# wiskunde-hub
