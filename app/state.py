import reflex as rx
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta, timezone
from typing import TypedDict, Any, Literal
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
LANGUAGES = {"en": "🇺🇸", "es": "🇪🇸", "fr": "🇫🇷", "de": "🇩🇪", "zh": "🇨🇳", "ja": "🇯🇵"}
TRANSLATIONS = {
    "en": {
        "dashboard_title": "Breathe Easy: Weekly PM2.5 Tracker",
        "dashboard_subtitle": "Visualize air quality data for any city in the world.",
        "search_placeholder": "Enter city name...",
        "current_data_subtitle": "Last 7 days average PM2.5 air quality data.",
        "chart_title": "7-Day PM2.5 Trend",
        "table_title": "Daily Breakdown",
        "table_header_date": "Date",
        "table_header_pm25": "PM2.5 (µg/m³)",
        "table_header_aqi": "AQI Category",
        "no_data_placeholder": "Enter a city to see the air quality data.",
        "sidebar_country": "Country",
        "sidebar_other_cities": "Other Cities",
        "Good": "Good",
        "Moderate": "Moderate",
        "Unhealthy (Sensitive)": "Unhealthy for Sensitive Groups",
        "Unhealthy": "Unhealthy",
        "Very Unhealthy": "Very Unhealthy",
        "error_city_empty": "City name cannot be empty.",
    },
    "es": {
        "dashboard_title": "Respira Fácil: Rastreador Semanal de PM2.5",
        "dashboard_subtitle": "Visualice datos de calidad del aire de cualquier ciudad del mundo.",
        "search_placeholder": "Ingrese el nombre de la ciudad...",
        "current_data_subtitle": "Datos promedio de calidad del aire PM2.5 de los últimos 7 días.",
        "chart_title": "Tendencia de PM2.5 de 7 días",
        "table_title": "Desglose Diario",
        "table_header_date": "Fecha",
        "table_header_pm25": "PM2.5 (µg/m³)",
        "table_header_aqi": "Categoría ICA",
        "no_data_placeholder": "Ingrese una ciudad para ver los datos de calidad del aire.",
        "sidebar_country": "País",
        "sidebar_other_cities": "Otras Ciudades",
        "Good": "Bueno",
        "Moderate": "Moderado",
        "Unhealthy (Sensitive)": "Insalubre para Grupos Sensibles",
        "Unhealthy": "Insalubre",
        "Very Unhealthy": "Muy Insalubre",
        "error_city_empty": "El nombre de la ciudad no puede estar vacío.",
    },
    "fr": {
        "dashboard_title": "Respirez Facilement : Suivi Hebdomadaire des PM2.5",
        "dashboard_subtitle": "Visualisez les données sur la qualité de l'air de n'importe quelle ville du monde.",
        "search_placeholder": "Entrez le nom de la ville...",
        "current_data_subtitle": "Données moyennes sur la qualité de l'air PM2.5 des 7 derniers jours.",
        "chart_title": "Tendance PM2.5 sur 7 jours",
        "table_title": "Répartition Quotidienne",
        "table_header_date": "Date",
        "table_header_pm25": "PM2.5 (µg/m³)",
        "table_header_aqi": "Catégorie IQA",
        "no_data_placeholder": "Entrez une ville pour voir les données sur la qualité de l'air.",
        "sidebar_country": "Pays",
        "sidebar_other_cities": "Autres Villes",
        "Good": "Bon",
        "Moderate": "Modéré",
        "Unhealthy (Sensitive)": "Nocif pour les groupes sensibles",
        "Unhealthy": "Nocif",
        "Very Unhealthy": "Très Nocif",
        "error_city_empty": "Le nom de la ville ne peut pas être vide.",
    },
    "de": {
        "dashboard_title": "Atmen Sie Leicht: Wöchentlicher PM2.5-Tracker",
        "dashboard_subtitle": "Visualisieren Sie Luftqualitätsdaten für jede Stadt der Welt.",
        "search_placeholder": "Stadtnamen eingeben...",
        "current_data_subtitle": "Durchschnittliche PM2.5-Luftqualitätsdaten der letzten 7 Tage.",
        "chart_title": "7-Tage-PM2.5-Trend",
        "table_title": "Tägliche Aufschlüsselung",
        "table_header_date": "Datum",
        "table_header_pm25": "PM2.5 (µg/m³)",
        "table_header_aqi": "LQI-Kategorie",
        "no_data_placeholder": "Geben Sie eine Stadt ein, um die Luftqualitätsdaten anzuzeigen.",
        "sidebar_country": "Land",
        "sidebar_other_cities": "Andere Städte",
        "Good": "Gut",
        "Moderate": "Mäßig",
        "Unhealthy (Sensitive)": "Ungesund für empfindliche Gruppen",
        "Unhealthy": "Ungesund",
        "Very Unhealthy": "Sehr Ungesund",
        "error_city_empty": "Der Stadtname darf nicht leer sein.",
    },
    "zh": {
        "dashboard_title": "轻松呼吸：每周PM2.5追踪器",
        "dashboard_subtitle": "可视化世界任何城市的空气质量数据。",
        "search_placeholder": "输入城市名称...",
        "current_data_subtitle": "过去7天平均PM2.5空气质量数据。",
        "chart_title": "7天PM2.5趋势",
        "table_title": "每日明细",
        "table_header_date": "日期",
        "table_header_pm25": "PM2.5 (µg/m³)",
        "table_header_aqi": "空气质量指数类别",
        "no_data_placeholder": "输入一个城市以查看空气质量数据。",
        "sidebar_country": "国家",
        "sidebar_other_cities": "其他城市",
        "Good": "良好",
        "Moderate": "中等",
        "Unhealthy (Sensitive)": "对敏感群体不健康",
        "Unhealthy": "不健康",
        "Very Unhealthy": "非常不健康",
        "error_city_empty": "城市名称不能为空。",
    },
    "ja": {
        "dashboard_title": "楽に呼吸：週間PM2.5トラッカー",
        "dashboard_subtitle": "世界のどの都市の空気質データも視覚化します。",
        "search_placeholder": "都市名を入力...",
        "current_data_subtitle": "過去7日間の平均PM2.5空気質データ。",
        "chart_title": "7日間のPM2.5トレンド",
        "table_title": "日次内訳",
        "table_header_date": "日付",
        "table_header_pm25": "PM2.5 (µg/m³)",
        "table_header_aqi": "AQIカテゴリ",
        "no_data_placeholder": "都市を入力して空気質データを表示します。",
        "sidebar_country": "国",
        "sidebar_other_cities": "他の都市",
        "Good": "良い",
        "Moderate": "中程度",
        "Unhealthy (Sensitive)": "敏感なグループに不健康",
        "Unhealthy": "不健康",
        "Very Unhealthy": "非常に不健康",
        "error_city_empty": "都市名は空にできません。",
    },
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
    language: str = "en"
    show_lang_menu: bool = False
    dark_mode: bool = False

    @rx.event
    def toggle_dark_mode(self):
        self.dark_mode = not self.dark_mode

    @rx.var
    def languages(self) -> dict[str, str]:
        return LANGUAGES

    @rx.var
    def t(self) -> dict[str, str]:
        return TRANSLATIONS.get(self.language, TRANSLATIONS["en"])

    @rx.event
    def set_language(self, lang: str):
        self.language = lang
        self.show_lang_menu = False
        return PMState.fetch_data

    @rx.event
    def toggle_lang_menu(self):
        self.show_lang_menu = not self.show_lang_menu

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
            labels={
                "pm25": self.t["table_header_pm25"],
                "Date": self.t["table_header_date"],
            },
        )
        font_color = "#E5E7EB" if self.dark_mode else "#18181B"
        grid_color = "#374151" if self.dark_mode else "#E4E4E7"
        fig.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter, sans-serif", color=font_color),
            xaxis=dict(showgrid=False),
            yaxis=dict(gridcolor=grid_color),
            showlegend=False,
            margin=dict(t=20, b=20, l=40, r=20),
        )
        self.chart = fig

    @rx.event(background=True)
    async def fetch_data(self, form_data: dict | None = None):
        async with self:
            if form_data and "city" in form_data and form_data["city"]:
                self.city = form_data["city"]
            if not self.city:
                self.error = self.t["error_city_empty"]
                return
            self.loading = True
            self.error = ""
        try:
            geocode_url = f"http://api.openweathermap.org/data/2.5/weather?q={self.city}&appid={self.API_KEY}&lang={self.language}"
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
                self._create_chart()
                self.loading = False
        except requests.exceptions.RequestException as e:
            logging.exception(f"Network error: {e}")
            async with self:
                self.error = f"Network error: {e}"
                self.loading = False
                self.data = []
        except Exception as e:
            logging.exception(f"Error fetching data: {e}")
            async with self:
                self.error = str(e)
                self.loading = False
                self.data = []

    @rx.event
    def select_city(self, city: str):
        self.city = city
        return PMState.fetch_data