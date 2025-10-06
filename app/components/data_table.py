import reflex as rx
from app.state import PMState


def get_aqi_badge(category: str) -> rx.Component:
    color_map = {
        "Good": "bg-green-100 text-green-800 border-green-200",
        "Moderate": "bg-yellow-100 text-yellow-800 border-yellow-200",
        "Unhealthy (Sensitive)": "bg-orange-100 text-orange-800 border-orange-200",
        "Unhealthy": "bg-red-100 text-red-800 border-red-200",
        "Very Unhealthy": "bg-purple-100 text-purple-800 border-purple-200",
    }
    return rx.el.span(
        PMState.t[category],
        class_name=f"px-3 py-1 text-xs font-semibold rounded-full w-fit border {color_map.get(category, 'bg-gray-100')}",
    )


def data_table() -> rx.Component:
    return rx.el.div(
        rx.el.h3(
            PMState.t["table_title"],
            class_name="text-xl font-semibold text-gray-800 mb-4",
        ),
        rx.el.div(
            rx.el.table(
                rx.el.thead(
                    rx.el.tr(
                        rx.el.th(
                            PMState.t["table_header_date"],
                            class_name="px-6 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider",
                        ),
                        rx.el.th(
                            PMState.t["table_header_pm25"],
                            class_name="px-6 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider",
                        ),
                        rx.el.th(
                            PMState.t["table_header_aqi"],
                            class_name="px-6 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider",
                        ),
                    ),
                    class_name="bg-gray-50",
                ),
                rx.el.tbody(
                    rx.foreach(
                        PMState.data,
                        lambda item: rx.el.tr(
                            rx.el.td(
                                item["Date"],
                                class_name="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900",
                            ),
                            rx.el.td(
                                item["pm25"].to_string(),
                                class_name="px-6 py-4 whitespace-nowrap text-sm text-gray-600",
                            ),
                            rx.el.td(
                                get_aqi_badge(item["aqi_category"]),
                                class_name="px-6 py-4 whitespace-nowrap text-sm",
                            ),
                            class_name="border-b border-gray-200 hover:bg-gray-50/50 transition-colors",
                        ),
                    ),
                    class_name="bg-white",
                ),
                class_name="min-w-full",
            ),
            class_name="overflow-hidden border border-gray-200 rounded-xl",
        ),
        class_name="w-full mt-8",
    )