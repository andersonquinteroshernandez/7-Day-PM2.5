import reflex as rx
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta, timezone
from typing import TypedDict, Any
import logging
from collections import defaultdict


class PMData(TypedDict):
    Date: str
    pm25: float
    aqi_category: str


COUNTRY_CITIES = {
    "SV": ["San Salvador", "Santa Ana", "San Miguel", "Soyapango"],
    "US": ["New York", "Los Angeles", "Chicago", "Houston", "Phoenix"],
    "MX": ["Mexico City", "Guadalajara", "Monterrey", "Puebla"],
    "ES": ["Madrid", "Barcelona", "Valencia", "Seville"],
    "FR": ["Paris", "Marseille", "Lyon", "Toulouse"],
    "DE": ["Berlin", "Hamburg", "Munich", "Cologne"],
    "IT": ["Rome", "Milan", "Naples", "Turin"],
    "GB": ["London", "Birmingham", "Manchester", "Leeds"],
    "CN": ["Beijing", "Shanghai", "Guangzhou", "Shenzhen"],
    "JP": ["Tokyo", "Osaka", "Nagoya", "Fukuoka"],
    "BR": ["São Paulo", "Rio de Janeiro", "Brasília", "Salvador"],
    "IN": ["Mumbai", "Delhi", "Bangalore", "Kolkata"],
    "CA": ["Toronto", "Montreal", "Vancouver", "Calgary"],
    "AU": ["Sydney", "Melbourne", "Brisbane", "Perth"],
}


class PMState(rx.State):
    city: str = "San Salvador"
    loading: bool = False
    error: str = ""
    data: list[PMData] = []
    country: str = ""
    country_cities: list[str] = []
    chart: go.Figure | None = None
    API_KEY: str = "e0ed2be2dad5338336c63d1926263cc4"

    @rx.var
    def has_data(self) -> bool:
        return bool(self.data)

    def _classify_pm25(self, value: float) -> str:
        if value <= 12:
            return "Good"
        elif value <= 35.4:
            return "Moderate"
        elif value <= 55.4:
            return "Unhealthy (Sensitive)"
        elif value <= 150.4:
            return "Unhealthy"
        else:
            return "Very Unhealthy"

    def _create_chart(self):
        df = pd.DataFrame(self.data)
        if df.empty:
            self.chart = None
            return
        color_map = {
            "Good": "#22C55E",
            "Moderate": "#F59E0B",
            "Unhealthy (Sensitive)": "#F97316",
            "Unhealthy": "#EF4444",
            "Very Unhealthy": "#8B5CF6",
        }
        fig = px.bar(
            df,
            x="Date",
            y="pm25",
            color="aqi_category",
            color_discrete_map=color_map,
            labels={"pm25": "PM2.5 (µg/m³)", "Date": "Date"},
        )
        fig.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter, sans-serif", color="#18181B"),
            xaxis=dict(showgrid=False),
            yaxis=dict(gridcolor="#E4E4E7"),
            showlegend=False,
            margin=dict(t=20, b=20, l=40, r=20),
        )
        self.chart = fig

    @rx.event(background=True)
    async def fetch_data(self, form_data: dict | None = None):
        async with self:
            if form_data and "city" in form_data:
                self.city = form_data["city"]
            if not self.city:
                self.error = "City name cannot be empty."
                return
            self.loading = True
            self.error = ""
            self.data = []
        try:
            geocode_url = f"http://api.openweathermap.org/data/2.5/weather?q={self.city}&appid={self.API_KEY}"
            geo_response = requests.get(geocode_url)
            geo_response.raise_for_status()
            geo_data = geo_response.json()
            if geo_data.get("cod") != 200:
                raise Exception(geo_data.get("message", "City not found."))
            lat, lon = (geo_data["coord"]["lat"], geo_data["coord"]["lon"])
            country_code = geo_data["sys"]["country"]
            end_date = datetime.now(timezone.utc)
            start_date = end_date - timedelta(days=7)
            pollution_url = f"http://api.openweathermap.org/data/2.5/air_pollution/history?lat={lat}&lon={lon}&start={int(start_date.timestamp())}&end={int(end_date.timestamp())}&appid={self.API_KEY}"
            pollution_response = requests.get(pollution_url)
            pollution_response.raise_for_status()
            pollution_data = pollution_response.json()
            if not pollution_data.get("list"):
                raise Exception("No PM2.5 data available for this city.")
            hourly_data = pollution_data["list"]
            df_hourly = pd.DataFrame(
                {
                    "DateTime": [
                        datetime.fromtimestamp(item["dt"], timezone.utc)
                        for item in hourly_data
                    ],
                    "pm25": [item["components"]["pm2_5"] for item in hourly_data],
                }
            )
            df_hourly["Date"] = df_hourly["DateTime"].dt.date
            df_daily = df_hourly.groupby("Date")["pm25"].mean().reset_index()
            processed_data = []
            for _, row in df_daily.iterrows():
                processed_data.append(
                    {
                        "Date": row["Date"].strftime("%Y-%m-%d"),
                        "pm25": round(row["pm25"], 2),
                        "aqi_category": self._classify_pm25(row["pm25"]),
                    }
                )
            async with self:
                self.data = processed_data
                self.country = country_code
                self.country_cities = COUNTRY_CITIES.get(country_code, [])
                self.loading = False
                self._create_chart()
        except requests.exceptions.RequestException as e:
            logging.exception(f"Network error: {e}")
            async with self:
                self.error = f"Network error: {e}"
                self.loading = False
        except Exception as e:
            logging.exception(f"Error fetching data: {e}")
            async with self:
                self.error = str(e)
                self.loading = False

    @rx.event
    def select_city(self, city: str):
        self.city = city
        return PMState.fetch_data