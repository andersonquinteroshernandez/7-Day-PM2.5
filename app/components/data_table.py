import reflex as rx
from app.state import PMState


def get_aqi_badge(category: str) -> rx.Component:
    color_map = {
        "Good": "bg-green-100 dark:bg-green-900/50 text-green-800 dark:text-green-300 border-green-200 dark:border-green-800",
        "Moderate": "bg-yellow-100 dark:bg-yellow-900/50 text-yellow-800 dark:text-yellow-300 border-yellow-200 dark:border-yellow-800",
        "Unhealthy (Sensitive)": "bg-orange-100 dark:bg-orange-900/50 text-orange-800 dark:text-orange-300 border-orange-200 dark:border-orange-800",
        "Unhealthy": "bg-red-100 dark:bg-red-900/50 text-red-800 dark:text-red-300 border-red-200 dark:border-red-800",
        "Very Unhealthy": "bg-purple-100 dark:bg-purple-900/50 text-purple-800 dark:text-purple-300 border-purple-200 dark:border-purple-800",
    }
    default_color = "bg-gray-100 dark:bg-gray-800"
    return rx.el.span(
        PMState.t[category],
        class_name=f"px-3 py-1 text-xs font-semibold rounded-full w-fit border {color_map.get(category, default_color)}",
    )


def data_table() -> rx.Component:
    return rx.el.div(
        rx.el.h3(
            PMState.t["table_title"],
            class_name="text-xl font-semibold text-gray-800 dark:text-gray-200 mb-4",
        ),
        rx.el.div(
            rx.el.table(
                rx.el.thead(
                    rx.el.tr(
                        rx.el.th(
                            PMState.t["table_header_date"],
                            class_name="px-6 py-3 text-left text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase tracking-wider",
                        ),
                        rx.el.th(
                            PMState.t["table_header_pm25"],
                            class_name="px-6 py-3 text-left text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase tracking-wider",
                        ),
                        rx.el.th(
                            PMState.t["table_header_aqi"],
                            class_name="px-6 py-3 text-left text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase tracking-wider",
                        ),
                    ),
                    class_name="bg-gray-50 dark:bg-gray-800",
                ),
                rx.el.tbody(
                    rx.foreach(
                        PMState.data,
                        lambda item: rx.el.tr(
                            rx.el.td(
                                item["Date"],
                                class_name="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900 dark:text-gray-100",
                            ),
                            rx.el.td(
                                item["pm25"].to_string(),
                                class_name="px-6 py-4 whitespace-nowrap text-sm text-gray-600 dark:text-gray-400",
                            ),
                            rx.el.td(
                                get_aqi_badge(item["aqi_category"]),
                                class_name="px-6 py-4 whitespace-nowrap text-sm",
                            ),
                            class_name="border-b border-gray-200 dark:border-gray-700 hover:bg-gray-50/50 dark:hover:bg-gray-800/50 transition-colors",
                        ),
                    ),
                    class_name="bg-white dark:bg-gray-900",
                ),
                class_name="min-w-full",
            ),
            class_name="overflow-hidden border border-gray-200 dark:border-gray-700 rounded-xl",
        ),
        class_name="w-full mt-8",
    )