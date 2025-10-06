import reflex as rx
from app.state import PMState


def language_selector() -> rx.Component:
    return rx.el.div(
        rx.el.button(
            rx.el.div(
                PMState.languages[PMState.language],
                rx.icon("chevron-down", class_name="h-4 w-4"),
                class_name="flex items-center gap-2",
            ),
            on_click=PMState.toggle_lang_menu,
            class_name="px-3 py-2 text-sm font-medium text-gray-700 dark:text-gray-300 bg-white dark:bg-gray-800 border border-gray-300 dark:border-gray-700 rounded-lg hover:bg-gray-50 dark:hover:bg-gray-700",
        ),
        rx.cond(
            PMState.show_lang_menu,
            rx.el.div(
                rx.foreach(
                    PMState.languages.keys(),
                    lambda lang: rx.el.button(
                        PMState.languages[lang],
                        on_click=lambda: PMState.set_language(lang),
                        class_name="w-full text-left px-3 py-2 text-sm text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700 flex items-center gap-2",
                    ),
                ),
                class_name="absolute right-0 mt-2 w-32 origin-top-right bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 divide-y divide-gray-100 dark:divide-gray-700 rounded-md shadow-lg ring-1 ring-black ring-opacity-5 focus:outline-none",
            ),
        ),
        class_name="relative inline-block text-left",
    )