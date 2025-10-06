import reflex as rx
from app.state import PMState


def sidebar_item(city: str) -> rx.Component:
    return rx.el.button(
        rx.el.div(
            rx.icon("map-pin", class_name="h-4 w-4 mr-2"),
            city,
            class_name="flex items-center",
        ),
        on_click=lambda: PMState.select_city(city),
        class_name=rx.cond(
            PMState.city == city,
            "w-full text-left px-4 py-2 rounded-lg bg-blue-100 dark:bg-blue-900/50 text-blue-700 dark:text-blue-300 font-semibold",
            "w-full text-left px-4 py-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800 text-gray-700 dark:text-gray-300",
        ),
    )


def sidebar() -> rx.Component:
    return rx.el.aside(
        rx.el.div(
            rx.el.div(
                rx.icon(
                    "globe", class_name="h-6 w-6 mr-2 text-gray-600 dark:text-gray-400"
                ),
                rx.el.h2(
                    PMState.t["sidebar_country"],
                    class_name="text-lg font-semibold text-gray-800 dark:text-gray-200",
                ),
                class_name="flex items-center p-4 border-b border-gray-200 dark:border-gray-700",
            ),
            rx.el.div(
                rx.cond(
                    PMState.country != "",
                    rx.el.p(
                        PMState.country,
                        class_name="font-mono text-xl font-bold text-gray-900 dark:text-gray-100",
                    ),
                    rx.el.p("N/A", class_name="text-gray-500 dark:text-gray-400"),
                ),
                class_name="p-4",
            ),
            rx.el.div(
                rx.icon(
                    "map", class_name="h-6 w-6 mr-2 text-gray-600 dark:text-gray-400"
                ),
                rx.el.h2(
                    PMState.t["sidebar_other_cities"],
                    class_name="text-lg font-semibold text-gray-800 dark:text-gray-200",
                ),
                class_name="flex items-center p-4 border-b border-t border-gray-200 dark:border-gray-700",
            ),
            rx.el.div(
                rx.foreach(PMState.country_cities, sidebar_item),
                class_name="p-4 space-y-2",
            ),
            class_name="sticky top-0",
        ),
        class_name="w-64 bg-gray-50 dark:bg-gray-800/50 border-r border-gray-200 dark:border-gray-700 h-screen overflow-y-auto",
    )