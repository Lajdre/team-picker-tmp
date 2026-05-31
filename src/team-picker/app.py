import streamlit as st

st.set_page_config(
  page_title="Team Picker",
  page_icon="⚽",
  layout="wide",
)

goalkeeper_picker = st.Page(
  "pages/goalkeeper_picker.py",
  title="Goalkeeper Picker",
  icon=":material/home:",
  default=True,
)

team_picker = st.Page(
  "pages/team_picker.py", title="Team Picker", icon=":material/search:"
)

pages = st.navigation(
  {
    "": [goalkeeper_picker, team_picker],
  }
)

pages.run()
