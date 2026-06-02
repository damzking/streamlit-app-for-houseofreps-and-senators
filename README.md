# National Assembly Bills Dashboard

Streamlit dashboard for browsing 10th Assembly Senate and House of Representatives members, their sponsored bills, co-sponsored bills, performance summaries, and third-reading conversion rates.

## Run Locally

```powershell
python -m streamlit run app.py
```

Then open:

```text
http://localhost:8501
```

## Deployment Notes

This is a Streamlit/Python app. Render is the recommended deployment target for stakeholder demos and public sharing.

### Render

The repository includes `render.yaml`, so Render can deploy it as a Blueprint.

Manual Render settings:

```text
Service type: Web Service
Build command: pip install -r requirements.txt
Start command: python -m streamlit run app.py --server.address 0.0.0.0 --server.port $PORT
Python version: 3.12.5
```

### Railway

The repository includes a `Procfile` for Railway-compatible deployment:

```text
web: python -m streamlit run app.py --server.address 0.0.0.0 --server.port $PORT
```

### Required Files

Keep these data files in the repository root because `app.py` loads them with relative paths:

- `house_of_reps_master_final.xlsx`
- `cleaned_house_bills_final.xlsx`
- `senators_full_joined(in) (1).csv`
- `cleaned_hreps_bills_final.xlsx`
- `plac_10th_assembly_bills_sponsors.csv`
