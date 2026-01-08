# 🌦 Weather Data Analytics Dashboard

This project is an interactive **data analytics dashboard** built using **Python**, **Panel**, **HoloViews**, and **Datashader**.  
It enables exploratory data analysis (EDA) of weather data through dynamic filtering, high-performance visualizations, and interactive tables.

## 🔍 Project Overview
The dashboard allows users to explore relationships between weather variables such as temperature, humidity, wind speed, and pressure over time.  
Users can dynamically adjust filters and axes to uncover patterns and trends within the dataset.

## ✨ Key Features
- Interactive time-series and scatter visualizations using Datashader
- Dynamic filtering by date range and precipitation type
- User-selectable X and Y axes for exploratory analysis
- High-performance rendering for large datasets
- Interactive data table using Perspective
- Responsive dashboard layout built with Panel

## 🛠 Technologies Used
- Python
- Pandas & NumPy
- Panel
- HoloViews
- Datashader
- Bokeh
- Perspective

## ▶️ How to Run
```bash
pip install -r requirements.txt
panel serve weather.py --show
