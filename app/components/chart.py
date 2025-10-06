import reflex as rx
from app.state import PMState


def chart_view() -> rx.Component:
    return rx.el.div(
        rx.el.h3(
            PMState.t["chart_title"],
            class_name="text-xl font-semibold text-gray-800 mb-2",
        ),
        rx.cond(
            PMState.chart,
            rx.plotly(data=PMState.chart, height="400px"),
            rx.el.div(
                "No data to display.",
                class_name="flex items-center justify-center h-[400px] text-gray-500",
            ),
        ),
        class_name="w-full",
    )