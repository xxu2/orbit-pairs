"""Orbit Pairs — a short memory game for a Streamlit demo."""

import random
import time

import streamlit as st

ICONS = ["🌙", "🚀", "☄️", "🛸", "🪐", "👽", "💎", "⭐", "🌍", "🔭"]
LEVELS = {
    "Easy": {"pairs": 6, "columns": 4, "par": 9},
    "Medium": {"pairs": 8, "columns": 4, "par": 12},
    "Hard": {"pairs": 10, "columns": 4, "par": 16},
}


def level_of(state):
    name = state.get("level", "Medium")
    if name not in LEVELS:
        name = "Medium"
    return name, LEVELS[name]


def best_table(state):
    best = state.get("best")
    if not isinstance(best, dict):
        best = {name: None for name in LEVELS}
    return best


def new_deck(pairs):
    deck = ICONS[:pairs] * 2
    random.shuffle(deck)
    return deck


def format_time(seconds):
    seconds = max(0, int(seconds))
    return f"{seconds // 60}:{seconds % 60:02d}"


def deal(state):
    name, spec = level_of(state)
    best = best_table(state)
    clears = state.get("clears", 0)
    state["level"] = name
    state["deck"] = new_deck(spec["pairs"])
    state["open"] = []
    state["matched"] = []
    state["moves"] = 0
    state["won"] = False
    state["celebrate"] = False
    state["started"] = time.monotonic()
    state["elapsed"] = 0
    state["note"] = "Pick a card."
    state["best"] = best
    state["clears"] = clears


def take_card(state, index):
    if state["won"]:
        return
    if index in state["matched"] or index in state["open"]:
        return

    open_cards = list(state["open"])
    if len(open_cards) == 2:
        open_cards = []
    open_cards.append(index)
    state["open"] = open_cards

    if len(open_cards) < 2:
        state["note"] = "Find its match."
        return

    state["moves"] += 1
    first, second = open_cards
    if state["deck"][first] != state["deck"][second]:
        state["note"] = "Not a pair."
        return

    state["matched"] = state["matched"] + [first, second]
    state["open"] = []
    if len(state["matched"]) < len(state["deck"]):
        state["note"] = "Pair locked."
        return

    state["won"] = True
    state["elapsed"] = int(time.monotonic() - state["started"])
    state["celebrate"] = True
    state["clears"] = state.get("clears", 0) + 1
    name, spec = level_of(state)
    moves = state["moves"]
    perfect = spec["pairs"]
    best = best_table(state)
    if best.get(name) is None or moves < best[name]:
        best[name] = moves
    state["best"] = best
    if moves == perfect:
        state["note"] = f"Perfect sweep — {perfect} moves."
    elif moves <= spec["par"]:
        state["note"] = f"Under par. {moves} moves."
    else:
        state["note"] = f"All paired in {moves} moves."


def elapsed_seconds(state):
    if state["won"]:
        return state["elapsed"]
    return time.monotonic() - state["started"]


def note_kind(state):
    if state["won"]:
        return "win"
    if state["note"] == "Not a pair.":
        return "bad"
    return ""


def board_css(state):
    mismatch = len(state["open"]) == 2
    rules = []
    for index in state["open"]:
        border = "#e0a090" if mismatch else "#9eb6f0"
        rules.append(
            f".st-key-card_{index} button {{"
            "color:#f7f9ff;background:#243056;"
            f"border-color:{border};}}"
        )
    for index in state["matched"]:
        rules.append(
            f".st-key-card_{index} button {{"
            "color:#f7f9ff;background:#163028;"
            "border-color:#3d9a74;}}"
        )
    return "\n".join(rules)


BASE_CSS = """
<style>
.stApp {
  background:
    radial-gradient(900px 420px at 50% -8%, rgba(231, 194, 122, 0.18), transparent 58%),
    radial-gradient(700px 380px at 110% 110%, rgba(96, 128, 210, 0.20), transparent 46%),
    #070A12;
}
[data-testid="stDecoration"] { display: none; }
[data-testid="stHeader"] { display: none; }
footer { display: none; }
.block-container {
  max-width: 560px;
  padding-top: 2.4rem;
  padding-bottom: 1.2rem;
}
[data-testid="stVerticalBlock"]:has(.hero),
[data-testid="stMarkdown"]:has(.hero) {
  overflow: visible;
}
.hero {
  padding: 0.4rem 0 0.2rem;
}
.hero-title {
  font-size: 36px;
  letter-spacing: -0.045em;
  line-height: 1.2;
  margin: 0;
  padding: 0.15rem 0 0.1rem;
  color: #f4f7ff;
  font-weight: 700;
}
.kicker {
  letter-spacing: 0.18em;
  text-transform: uppercase;
  font-size: 12px;
  line-height: 1.5;
  color: #e7c27a;
  margin: 0 0 10px;
}
.lede {
  color: #c5d0e4;
  margin: 2px 0 0;
  font-size: 15px;
  line-height: 1.35;
}
.stats {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 8px;
  margin: 12px 0 2px;
}
.stat {
  background: rgba(16, 22, 38, 0.92);
  border: 1px solid #24304c;
  border-radius: 12px;
  padding: 6px 4px 5px;
  text-align: center;
}
.stat span {
  display: block;
  color: #8b98b5;
  font-size: 10px;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}
.stat strong {
  display: block;
  margin-top: 1px;
  font-size: 20px;
  color: #f4f7ff;
  font-variant-numeric: tabular-nums;
}
.note {
  min-height: 1.4em;
  text-align: center;
  color: #d5dced;
  margin: 6px 0 8px;
  font-size: 15px;
}
.note.win { color: #9be7c9; }
.note.bad { color: #f0b4a0; }
.foot {
  text-align: center;
  color: #6e7b99;
  font-size: 13px;
  margin: 8px 0 0;
}
[data-testid="stColumn"] { min-width: 0; }
[data-testid="stHorizontalBlock"]:has([class*="st-key-card_"]) {
  margin-bottom: 0.35rem;
}
[class*="st-key-card_"] button {
  width: 100%;
  min-width: 0;
  height: 64px;
  padding: 0;
  font-size: 30px;
  line-height: 1;
  color: #e7c27a;
  background: linear-gradient(180deg, #1b243c 0%, #101626 100%);
  border: 1px solid #314066;
  border-radius: 16px;
}
[class*="st-key-card_"] button p {
  font-size: 30px;
  line-height: 1;
}
[class*="st-key-card_"] button:hover:not(:disabled) {
  border-color: #e7c27a;
}
[class*="st-key-card_"] button:disabled {
  opacity: 1;
  cursor: default;
}
.st-key-deal {
  display: flex;
  justify-content: flex-end;
  align-items: center;
  height: 100%;
}
.st-key-deal button {
  width: 100%;
  min-width: 0;
  padding: 0.35rem 0.4rem;
  white-space: nowrap;
  color: #e7c27a;
  border: 1px solid #8d7344;
  background: transparent;
}
@media (max-width: 520px) {
  .hero-title { font-size: 34px; }
  .stats { gap: 6px; }
  .stat { padding: 8px 4px 6px; }
  .stat strong { font-size: 18px; }
  [class*="st-key-card_"] button,
  [class*="st-key-card_"] button p { height: 58px; font-size: 24px; }
}
</style>
"""


def render_stats():
    state = st.session_state
    name, spec = level_of(state)
    pairs = len(state["matched"]) // 2
    best_value = best_table(state).get(name)
    best = "—" if best_value is None else str(best_value)
    st.markdown(
        f"""
        <div class="stats">
          <div class="stat"><span>Moves</span><strong>{state["moves"]}</strong></div>
          <div class="stat"><span>Pairs</span><strong>{pairs}/{spec["pairs"]}</strong></div>
          <div class="stat"><span>Time</span><strong>{format_time(elapsed_seconds(state))}</strong></div>
          <div class="stat"><span>Best</span><strong>{best}</strong></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


@st.fragment(run_every=1)
def live_stats():
    render_stats()


def on_deal():
    deal(st.session_state)


def on_level():
    deal(st.session_state)


def on_card(index):
    take_card(st.session_state, index)


def main():
    st.set_page_config(page_title="Orbit Pairs", page_icon="🪐", layout="centered")
    if "level" not in st.session_state:
        st.session_state.level = "Medium"
    if "deck" not in st.session_state:
        deal(st.session_state)
    if st.session_state.celebrate:
        st.balloons()
        st.session_state.celebrate = False

    st.markdown(BASE_CSS + f"<style>{board_css(st.session_state)}</style>", unsafe_allow_html=True)
    st.markdown(
        """
        <div class="hero">
          <p class="kicker">Demo game</p>
          <div class="hero-title" role="heading" aria-level="1">Orbit Pairs</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    _level_name, spec = level_of(st.session_state)
    choice, action = st.columns([3.3, 1.35], vertical_alignment="bottom", wrap=False)
    with choice:
        st.segmented_control(
            "Difficulty",
            list(LEVELS),
            key="level",
            on_change=on_level,
            width="stretch",
        )
    with action:
        st.button("New deal", key="deal", type="secondary", on_click=on_deal)
    st.markdown(
        f'<p class="lede">{spec["pairs"]} pairs. Par is {spec["par"]} moves.</p>',
        unsafe_allow_html=True,
    )
    live_stats()
    kind = note_kind(st.session_state)
    st.markdown(
        f'<p class="note {kind}">{st.session_state.note}</p>',
        unsafe_allow_html=True,
    )

    shown = set(st.session_state.open) | set(st.session_state.matched)
    rows = (len(st.session_state.deck) + spec["columns"] - 1) // spec["columns"]
    for row in range(rows):
        columns = st.columns(spec["columns"], gap="xsmall", wrap=False)
        for column in range(spec["columns"]):
            index = row * spec["columns"] + column
            face_up = index in shown
            columns[column].button(
                st.session_state.deck[index] if face_up else "✦",
                key=f"card_{index}",
                width="stretch",
                disabled=face_up or st.session_state.won,
                on_click=on_card,
                args=(index,),
            )

    clears = st.session_state.clears
    st.markdown(
        f'<p class="foot">Clears this tab: {clears}. Score stays in this browser session.</p>',
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
