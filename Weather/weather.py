import pandas as pd
import numpy as np
import panel as pn
import holoviews as hv
from holoviews.operation.datashader import datashade

hv.extension("bokeh")
pn.extension("perspective", sizing_mode="stretch_width")

# -------------------- Load Data --------------------
def load_weather(csv_path="weatherHistory.csv"):
    try:
        df = pd.read_csv(csv_path)
    except FileNotFoundError:
        df = pd.DataFrame({
            "Formatted Date": pd.date_range("2023-01-01", periods=100, freq="D"),
            "Temperature (C)": np.random.normal(20, 5, 100),
            "Apparent Temperature (C)": np.random.normal(20, 5, 100),
            "Humidity": np.random.rand(100),
            "Wind Speed (km/h)": np.random.rand(100) * 20,
            "Wind Bearing (degrees)": np.random.randint(0, 360, 100),
            "Visibility (km)": np.random.rand(100) * 20,
            "Loud Cover": np.random.rand(100),
            "Pressure (millibars)": np.random.normal(1013, 10, 100),
            "Precip Type": np.random.choice(["rain", "snow"], 100)
        })

    # Convert to datetime (tz-naive)
    df["Formatted Date"] = pd.to_datetime(
        df["Formatted Date"],
        errors="coerce",
        utc=True
    )
    df = df.dropna(subset=["Formatted Date"]).copy()
    df["Formatted Date"] = df["Formatted Date"].dt.tz_convert("UTC")
    return df

df = load_weather()
numeric_cols = [c for c in df.columns if df[c].dtype.kind in "fiu"]
default_y = numeric_cols[1] if len(numeric_cols) > 1 else numeric_cols[0]

# -------------------- Widgets --------------------
x_select = pn.widgets.Select(name="X-axis", options=["Formatted Date"] + numeric_cols, value="Formatted Date")
y_select = pn.widgets.Select(name="Y-axis", options=numeric_cols, value=default_y)

date_range = pn.widgets.DateRangeSlider(
    name="Date Range",
    start=df["Formatted Date"].min().to_pydatetime(),
    end=df["Formatted Date"].max().to_pydatetime(),
    value=(df["Formatted Date"].min().to_pydatetime(), df["Formatted Date"].max().to_pydatetime())
)

precip_options = ["All"] + sorted(df["Precip Type"].dropna().unique().tolist())
precip_select = pn.widgets.MultiChoice(name="Precip Type Filter", options=precip_options, value=["All"])

# -------------------- Filter Function --------------------
def filter_df():
    d0, d1 = date_range.value
    mask = (df["Formatted Date"] >= d0) & (df["Formatted Date"] <= d1)
    if "All" not in precip_select.value:
        mask &= df["Precip Type"].isin(precip_select.value)
    return df[mask]

# -------------------- Datashader Pane --------------------
datashader_pane = pn.pane.HoloViews(sizing_mode="stretch_width")

def update_plot(event=None):
    df_sub = filter_df()
    if df_sub.empty:
        pts_ds = hv.Points([]).opts(title="No data for selected filters", width=800, height=500)
    else:
        df_plot = df_sub.copy()
        if x_select.value == "Formatted Date":
            df_plot["Formatted Date_num"] = df_plot["Formatted Date"].astype("int64") / 1e9
            x = "Formatted Date_num"
        else:
            x = x_select.value
        y = y_select.value

        pts = hv.Points(df_plot, kdims=[x, y])
        pts_ds = datashade(pts, aggregator="count").opts(
            width=800, height=500,
            xlabel=x_select.value, ylabel=y_select.value,
            title=f"{x_select.value} vs {y_select.value}"
        )

    datashader_pane.object = pts_ds
    update_perspective(df_sub)


# -------------------- Perspective Table --------------------
try:
    from perspective import Table, PerspectiveWidget
    perspective_available = True
    p_table = Table(df)
    perspective_widget = PerspectiveWidget(p_table, columns=list(df.columns))
except Exception:
    perspective_available = False
    perspective_widget = pn.pane.Markdown("""
    ### ❌ Perspective Not Loaded  
    Install with: pip install perspective-python perspective
    """)

def update_perspective(df_sub):
    if perspective_available:
        p_table.update(df_sub)

# -------------------- Watchers --------------------
for w in [x_select, y_select, date_range, precip_select]:
    w.param.watch(update_plot, "value")

update_plot()

# -------------------- Layout --------------------
controls = pn.Column(
    "### Filters",
    x_select,
    y_select,
    date_range,
    precip_select
)

datashader_tab = pn.Row(controls, datashader_pane)
perspective_tab = pn.Column("### Perspective Table", perspective_widget)

dashboard = pn.Tabs(
    ("Datashader", datashader_tab),
    ("Perspective Table", perspective_tab)
)

dashboard.servable()
