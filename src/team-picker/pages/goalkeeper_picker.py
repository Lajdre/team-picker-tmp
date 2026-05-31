import colorsys
import random

import numpy as np
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
  page_title="Goalkeeper Picker",
  page_icon="🥅",
  layout="wide",
)

PRESETS_N_PLAYERS: list[int] = [3, 4, 5, 6, 7, 8, 9, 10, 11]
PRESETS_COLS_PER_ROW = 3
MIN_PLAYERS: int = 2
MAX_PLAYERS: int = 14

if "goalkeeper_order" not in st.session_state:
  st.session_state.goalkeeper_order = None
if "n_players" not in st.session_state:
  st.session_state.n_players = None


def set_state(n_players: int) -> None:
  order = list(range(1, n_players + 1))
  random.shuffle(order)
  st.session_state.n_players = n_players
  st.session_state.goalkeeper_order = order


def reset_state() -> None:
  st.session_state.n_players = None
  st.session_state.goalkeeper_order = None


st.title("🥅 Goalkeeper Picker")

st.markdown(
  """
    <style>
        .stApp { background-color: #0a0a0a; }

        section[data-testid="stSidebar"] { background-color: #111111; }

        h1, h2, h3 { color: white !important; }

        hr { border-color: rgba(255,255,255,0.1) !important; }

        div[data-testid="stButton"] > button {
            background-color: rgba(255,255,255,0.06);
            color: white;
            border: 1px solid rgba(255,255,255,0.15);
            border-radius: 14px;
            font-size: 1.3rem;
            font-weight: 800;
            transition: background-color 0.2s, border-color 0.2s;
        }
        div[data-testid="stButton"] > button:hover {
            background-color: rgba(255,255,255,0.14);
            border-color: rgba(255,255,255,0.45);
            color: white;
        }
        div[data-testid="stNumberInput"] input {
            background-color: rgba(255,255,255,0.06);
            color: white;
            border: 1px solid rgba(255,255,255,0.2);
            border-radius: 10px;
        }
    </style>
    """,
  unsafe_allow_html=True,
)


def player_color(pos: int, total: int, alpha: float = 1.0) -> str:
  """Map a circle position to an evenly-spaced HSL color."""
  hue = pos / total
  r, g, b = colorsys.hls_to_rgb(hue, 0.6, 0.9)
  return f"rgba({int(r * 255)},{int(g * 255)},{int(b * 255)},{alpha})"


def node_sizes(n: int) -> tuple[int, int]:
  """Return (you_size, other_size) — scales down for larger groups."""
  base = max(30, 58 - max(0, n - 6) * 3)
  return base + 10, base


def font_sizes(n: int) -> tuple[int, int]:
  """Return (you_font, other_font)."""
  base = max(12, 22 - max(0, n - 6))
  # return base + 4, base
  return base, base


def get_circle_coords(n: int) -> list[tuple[float, float]]:
  """Evenly spaced points on the unit circle, starting at the bottom."""
  coords: list[tuple[float, float]] = []
  for i in range(n):
    angle = np.radians(-90 + 360 * i / n)
    coords.append((float(np.cos(angle)), float(np.sin(angle))))
  return coords


def build_figure(order: list[int]) -> go.Figure:
  n = len(order)
  coords = get_circle_coords(n)
  you_sz, other_sz = node_sizes(n)
  you_fs, other_fs = font_sizes(n)
  bg = "#0a0a0a"

  fig = go.Figure()

  # connecting ring
  ring_x = [c[0] for c in coords] + [coords[0][0]]
  ring_y = [c[1] for c in coords] + [coords[0][1]]
  fig.add_trace(
    go.Scatter(
      x=ring_x,
      y=ring_y,
      mode="lines",
      line=dict(color="rgba(255,255,255,0.08)", width=5),
      hoverinfo="none",
      showlegend=False,
    )
  )

  # nodes
  for i, (x, y) in enumerate(coords):
    is_you = i == 0
    color = player_color(i, n)
    glow = player_color(i, n, alpha=0.18)
    size = you_sz if is_you else other_sz
    fsize = you_fs if is_you else other_fs

    # soft glow halo behind the node
    fig.add_trace(
      go.Scatter(
        x=[x],
        y=[y],
        mode="markers",
        marker=dict(size=size + 26, color=glow, line=dict(width=0)),
        hoverinfo="none",
        showlegend=False,
      )
    )

    # main circle + number
    fig.add_trace(
      go.Scatter(
        x=[x],
        y=[y],
        mode="markers+text",
        marker=dict(
          size=size,
          color=color,
          line=dict(
            width=3 if is_you else 1,
            color=("white" if is_you else "rgba(255,255,255,0.25)"),
          ),
        ),
        text=[str(order[i])],
        textfont=dict(
          size=fsize,
          color="#000000",
          family="'Arial Black', sans-serif",
        ),
        textposition="middle center",
        hoverinfo="none",
        showlegend=False,
      )
    )

  # you_x, you_y = coords[0]
  # fig.add_annotation(
  #   x=you_x,
  #   y=you_y - 0.22,
  #   text="▲ YOU",
  #   showarrow=False,
  #   font=dict(
  #     size=11,
  #     color="rgba(255,255,255,0.45)",
  #     family="Arial, sans-serif",
  #   ),
  # )

  fig.update_layout(
    paper_bgcolor=bg,
    plot_bgcolor=bg,
    xaxis=dict(visible=False, range=[-1.75, 1.75]),
    yaxis=dict(
      visible=False,
      range=[-1.75, 1.75],
      scaleanchor="x",
      scaleratio=1,
    ),
    margin=dict(l=0, r=0, t=10, b=10),
    height=520,
  )
  return fig


def selection_screen():
  st.markdown(
    "<p style='color:rgba(255,255,255,0.60);font-size:1rem;'>"
    + "Everyone stands in a circle.<br><br>Number of players:</p>",
    unsafe_allow_html=True,
  )

  for i in range(0, len(PRESETS_N_PLAYERS), PRESETS_COLS_PER_ROW):
    for col, n in zip(
      st.columns(PRESETS_COLS_PER_ROW), PRESETS_N_PLAYERS[i : i + PRESETS_COLS_PER_ROW]
    ):
      with col:
        if st.button(str(n), key=f"p{n}", use_container_width=True):
          set_state(n)
          st.rerun()

  with st.sidebar:
    st.markdown(
      "<p style='color:rgba(255,255,255,0.5);font-size:0.78rem;"
      + "letter-spacing:0.12em;'>Custom number of players</p>",
      unsafe_allow_html=True,
    )

    col_pick, col_submit = st.columns([2, 2])
    with col_pick:
      custom = st.number_input(
        "players",
        min_value=MIN_PLAYERS,
        max_value=MAX_PLAYERS,
        value=12,
        step=1,
        label_visibility="collapsed",
      )
    with col_submit:
      if st.button("Submit", use_container_width=True):
        set_state(int(custom))
        st.rerun()


if st.session_state.goalkeeper_order is None or st.session_state.n_players is None:
  selection_screen()
else:
  n = st.session_state.n_players
  order = st.session_state.goalkeeper_order
  your_num = order[0]
  your_color = player_color(0, n)

  st.plotly_chart(build_figure(order), use_container_width=True)

  st.markdown(
    f"""
        <div style="
            text-align: center;
            margin: -0.5rem 0 1.5rem;
            padding: 1.4rem;
            background: rgba(255,255,255,0.03);
            border-radius: 18px;
            border: 1px solid rgba(255,255,255,0.07);
        ">
            <p style="
                color: rgba(255,255,255,0.4);
                font-size: 0.72rem;
                letter-spacing: 0.15em;
                text-transform: uppercase;
                margin: 0 0 0.3rem;
            ">Your goalkeeper turn</p>
            <p style="
                color: {your_color};
                font-size: 6.5rem;
                font-weight: 900;
                line-height: 1;
                margin: 0;
                font-family: 'Arial Black', sans-serif;
            ">#{your_num}</p>
            <p style="
                color: rgba(255,255,255,0.22);
                font-size: 0.72rem;
                margin: 0.4rem 0 0;
            ">out of {n} players</p>
        </div>
        """,
    unsafe_allow_html=True,
  )

  _col_l, col_r = st.columns((5, 1))
  with col_r:
    if st.button("Back", use_container_width=True):
      reset_state()
      st.rerun()
