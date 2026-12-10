import streamlit as st
from plotly.graph_objects import Figure


def _panel_background() -> str:
    return st.get_option("theme.secondaryBackgroundColor") or "#FFFFFF"


def apply_panel_styles() -> None:
    st.html(
        f"""
        <style>
        [class*="st-key-panel-"] {{
            background-color: {_panel_background()};
        }}
        </style>
        """
    )


def render_chart(fig: Figure, key: str) -> None:
    background = _panel_background()
    fig.update_layout(paper_bgcolor=background, plot_bgcolor=background)
    st.container(key=f"panel-{key}", border=True).plotly_chart(fig)
