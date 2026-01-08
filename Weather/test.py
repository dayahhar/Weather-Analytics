import panel as pn
pn.extension()

import pandas as pd
import numpy as np

# Dummy weather data
df = pd.DataFrame({
    "Date": pd.date_range("2025-01-01", periods=5),
    "Temperature": [20, 22, 19, 23, 21],
    "Humidity": [0.5, 0.6, 0.55, 0.52, 0.58]
})

# Fallback interactive table
table_widget = pn.widgets.DataFrame(df, name="Weather Data", width=800, height=300)

dashboard = pn.Column("### Weather Table (Fallback)", table_widget)
dashboard.servable()
