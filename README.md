# AI-Powered Smart Campus Monitoring

Prototype Streamlit dashboard for classroom occupancy, temperature, humidity,
and rule-based condition alerts.

**Data status:** simulated or uploaded as static CSV data. No ESP32 hardware,
live sensor feed, trained AI model, or control hardware is connected.

## Run locally

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Deploy

Deploy `app.py` from the `main` branch with
[Streamlit Community Cloud](https://share.streamlit.io/).

