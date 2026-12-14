from typing import Literal

import pandas as pd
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


def render_metric(
    key: str,
    label: str,
    value: float,
    delta: float,
    *,
    value_format: str,
    delta_format: str,
    delta_color: Literal["normal", "inverse"] = "normal",
) -> None:
    missing_delta = pd.isna(delta)
    st.container(key=f"panel-{key}-metric", border=True).metric(
        label=label,
        value="Unavailable" if pd.isna(value) else value_format.format(value),
        delta="Unavailable" if missing_delta else delta_format.format(delta),
        delta_color="off" if missing_delta else delta_color,
        delta_arrow="off" if missing_delta else "auto",
    )


def render_chart(fig: Figure, key: str) -> None:
    background = _panel_background()
    axis_color = st.get_option("theme.textColor") or "#1E293B"
    axis_style = dict(
        showgrid=False,
        zeroline=False,
        showline=True,
        linecolor=axis_color,
        ticks="outside",
        tickcolor=axis_color,
    )
    fig.update_layout(paper_bgcolor=background, plot_bgcolor=background)
    fig.update_xaxes(**axis_style)
    fig.update_yaxes(**axis_style)
    st.container(key=f"panel-{key}", border=True).plotly_chart(fig)
