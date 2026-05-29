# National Assembly Bills Dashboard

Streamlit dashboard for browsing 10th Assembly Senate and House of Representatives members, their sponsored bills, co-sponsored bills, performance summaries, and third-reading conversion rates.

## Run Locally

```powershell
streamlit run app.py
```

Then open:

```text
http://localhost:8501
```

## Deployment Notes

This is a Streamlit/Python app, so Render is the simplest deployment target.

Suggested Render start command:

```bash
streamlit run app.py --server.port $PORT --server.address 0.0.0.0
```
