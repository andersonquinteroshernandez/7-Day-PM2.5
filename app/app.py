import reflex as rx
from app.state import PMState
from app.components.chart import chart_view
from app.components.data_table import data_table
from app.components.sidebar import sidebar
from app.components.language_selector import language_selector


def search_bar() -> rx.Component:
    return rx.el.form(
        rx.el.div(
            rx.el.input(
                placeholder=PMState.t["search_placeholder"],
                name="city",
                default_value=PMState.city,
                class_name="w-full px-4 py-3 text-base font-medium text-gray-800 dark:text-gray-200 bg-white dark:bg-gray-800 border border-gray-300 dark:border-gray-700 rounded-l-xl focus:ring-2 focus:ring-blue-500 focus:outline-none transition-shadow",
            ),
            rx.el.button(
                rx.icon("search", class_name="h-5 w-5"),
                type="submit",
                is_loading=PMState.loading,
                class_name="px-6 py-3 bg-blue-600 text-white rounded-r-xl hover:bg-blue-700 transition-colors font-semibold flex items-center justify-center disabled:opacity-50",
            ),
            class_name="flex w-full max-w-lg shadow-sm",
        ),
        on_submit=PMState.fetch_data,
        width="100%",
        display="flex",
        justify_content="center",
    )


def skeleton_loader() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            class_name="h-8 w-1/3 bg-gray-200 dark:bg-gray-700 rounded-lg animate-pulse mb-4"
        ),
        rx.el.div(
            class_name="h-96 w-full bg-gray-200 dark:bg-gray-700 rounded-xl animate-pulse"
        ),
        rx.el.div(
            class_name="h-8 w-1/4 bg-gray-200 dark:bg-gray-700 rounded-lg animate-pulse mt-8 mb-4"
        ),
        rx.el.div(
            class_name="h-64 w-full bg-gray-200 dark:bg-gray-700 rounded-xl animate-pulse"
        ),
        class_name="w-full",
    )


def error_message() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.icon("flag_triangle_right", class_name="h-6 w-6 text-red-500 mr-3"),
            rx.el.p(PMState.error, class_name="text-red-700 font-semibold"),
            class_name="flex items-center p-4 bg-red-100 border border-red-200 rounded-xl",
        ),
        class_name="w-full flex justify-center mt-4",
    )


def dashboard_content() -> rx.Component:
    return rx.el.div(
        rx.el.h2(
            f"{PMState.city}, {PMState.country}",
            class_name="text-3xl font-bold text-gray-900 dark:text-gray-100",
        ),
        rx.el.p(
            PMState.t["current_data_subtitle"],
            class_name="text-gray-500 dark:text-gray-400 mt-1 mb-8",
        ),
        chart_view(),
        data_table(),
        class_name="w-full transition-opacity duration-300",
    )


def theme_toggle() -> rx.Component:
    return rx.el.button(
        rx.cond(
            PMState.dark_mode,
            rx.icon("sun", class_name="h-5 w-5"),
            rx.icon("moon", class_name="h-5 w-5"),
        ),
        on_click=PMState.toggle_dark_mode,
        class_name="p-2 text-gray-700 dark:text-gray-300 bg-white dark:bg-gray-800 border border-gray-300 dark:border-gray-700 rounded-lg hover:bg-gray-50 dark:hover:bg-gray-700",
    )


def index() -> rx.Component:
    return rx.el.div(
        sidebar(),
        rx.el.main(
            rx.el.div(
                rx.el.div(
                    language_selector(),
                    theme_toggle(),
                    class_name="absolute top-4 right-4 z-10 flex items-center gap-2",
                ),
                rx.el.div(
                    rx.icon("leaf", class_name="h-10 w-10 text-green-600"),
                    rx.el.h1(
                        PMState.t["dashboard_title"],
                        class_name="text-4xl font-bold tracking-tight text-gray-900 dark:text-gray-100",
                    ),
                    class_name="flex items-center gap-4",
                ),
                rx.el.p(
                    PMState.t["dashboard_subtitle"],
                    class_name="text-lg text-gray-600 dark:text-gray-400 mt-2 mb-8",
                ),
                search_bar(),
                rx.cond(PMState.error != "", error_message(), rx.fragment()),
                rx.el.div(
                    rx.cond(
                        PMState.loading,
                        skeleton_loader(),
                        rx.cond(
                            PMState.has_data,
                            dashboard_content(),
                            rx.el.div(
                                rx.icon(
                                    "bar-chart-2",
                                    class_name="h-12 w-12 text-gray-400 mb-4",
                                ),
                                rx.el.p(
                                    PMState.t["no_data_placeholder"],
                                    class_name="text-gray-500 dark:text-gray-400 font-medium",
                                ),
                                class_name="flex flex-col items-center justify-center h-96 text-center bg-gray-50 dark:bg-gray-800/50 rounded-2xl border border-dashed border-gray-300 dark:border-gray-700 mt-8",
                            ),
                        ),
                    ),
                    class_name="w-full mt-8",
                ),
                class_name="container mx-auto max-w-5xl px-4 py-12 relative flex-grow",
            ),
            rx.el.footer(
                rx.el.div(
                    rx.el.p(
                        "By Anderson Quinteros Hernandez",
                        class_name="text-sm text-gray-500 dark:text-gray-400",
                    ),
                    rx.el.p(
                        "Data Source: OpenWeather Source API",
                        class_name="text-sm text-gray-500 dark:text-gray-400",
                    ),
                    class_name="container mx-auto px-4 py-4 flex flex-col sm:flex-row justify-between items-center text-center gap-2",
                ),
                class_name="border-t border-gray-200 dark:border-gray-800",
            ),
            class_name="flex-1 overflow-y-auto flex flex-col",
        ),
        class_name="font-['Inter'] bg-white dark:bg-gray-900 min-h-screen flex",
        on_mount=PMState.fetch_data,
    )


app = rx.App(
    theme=rx.theme(appearance="light"),
    head_components=[
        rx.el.link(rel="preconnect", href="https://fonts.googleapis.com"),
        rx.el.link(rel="preconnect", href="https://fonts.gstatic.com", cross_origin=""),
        rx.el.link(
            href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap",
            rel="stylesheet",
        ),
    ],
)
app.add_page(index)