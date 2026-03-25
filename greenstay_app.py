import streamlit as st
import plotly.graph_objects as go

st.markdown(
    """
    <style>
      /* Page background and default text */
      body { background: #0e1117; color: #ffffff; }
      .stApp { background: #0e1117; color: #ffffff; }

      /* Section headings */
      h2, h3 { color: #43a047 !important; font-weight: bold !important; }

      /* Inputs panel card */
      .inputs-card {
        background: #182c20;
        border: 1px solid #2e7d32;
        border-radius: 10px;
        padding: 16px;
      }
      .inputs-title {
        color: #43a047;
        font-weight: bold;
        font-size: 20px;
        margin-bottom: 10px;
      }

      /* Input widgets */
      div[data-testid="stNumberInput"] input {
        background: #182c20 !important;
        border: 1px solid #2e7d32 !important;
        border-radius: 8px !important;
        color: #ffffff !important;
      }
      div[data-testid="stSlider"] input[type="range"] {
        accent-color: #2e7d32 !important;
      }
      div[data-testid="stSelectbox"] select,
      div[data-baseweb="select"] select {
        background: #182c20 !important;
        border: 1px solid #2e7d32 !important;
        border-radius: 8px !important;
        color: #ffffff !important;
      }
      div[data-testid="stSelectbox"] button,
      div[data-baseweb="select"] button {
        background: #182c20 !important;
        border: 1px solid #2e7d32 !important;
        border-radius: 8px !important;
        color: #ffffff !important;
      }

      /* Eco choices expander */
      div[data-testid="stExpander"] {
        background: #0f1f13 !important;
        border: 1px solid #43a047 !important;
        border-radius: 8px !important;
        padding: 8px !important;
      }

      /* Success/info banners */
      div[role="alert"] {
        background: #1b5e20 !important;
        border-left: 4px solid #43a047 !important;
        border-radius: 6px !important;
        color: #ffffff !important;
      }

      /* Points breakdown table */
      table { color: #ffffff; }
    </style>
    """,
    unsafe_allow_html=True,
)


def clamp_non_negative(value: float) -> float:
    return max(0.0, float(value))


def format_kg(value: float) -> str:
    return f"{value:.2f} kg CO2e"


st.set_page_config(page_title="GreenStay Carbon & Loyalty Estimator", layout="wide")

st.title("🌿 GreenStay Carbon & Loyalty Estimator")
st.caption("Demo app that estimates your guest CO2e and loyalty points from eco-friendly choices.")

left_col, right_col = st.columns([1, 2], gap="large")

with left_col:
    with st.container():
        st.markdown("<div class='inputs-card'>", unsafe_allow_html=True)
        st.markdown("<div class='inputs-title'>Your Inputs</div>", unsafe_allow_html=True)

        nights = st.number_input("Nights", min_value=1, max_value=30, value=2, step=1)

        meals_max = int(nights * 3)
        meals_default = int(nights * 2)
        meals = st.slider(
            "Meals",
            min_value=1,
            max_value=meals_max,
            value=min(meals_default, meals_max),
            step=1,
            key=f"meals_slider_{int(nights)}",
        )

        tier = st.selectbox("Loyalty tier", ["Silver 🥈", "Gold 🥇", "Platinum 💎"])

        with st.expander("Eco choices (each one earns more points)", expanded=True):
            skip_housekeeping = st.checkbox("🧹 Skip daily housekeeping")
            chose_vegan_meal = st.checkbox("🥗 Vegan / vegetarian meal")
            arrived_public_transport = st.checkbox("🚆 Arrived by public transport")
            declined_minibar = st.checkbox("🚫🍾 Declined minibar")
            reused_towels = st.checkbox("♻️ Reused towels")
            chose_renewable_room = st.checkbox("⚡ Renewable-energy room")

            st.caption("Reused towels count when nights >= 2.")

        st.markdown("</div>", unsafe_allow_html=True)


with right_col:
    tier_multipliers = {"Silver 🥈": 1.0, "Gold 🥇": 1.25, "Platinum 💎": 1.5}
    tier_multiplier = tier_multipliers[tier]

    # Baselines (kg CO2e)
    room_per_night = 30
    dining_per_meal = 8
    transport_per_stay = 15
    extras_per_night = 4

    baseline_room = room_per_night * nights
    baseline_dining = dining_per_meal * meals
    baseline_transport = transport_per_stay
    baseline_extras = extras_per_night * nights

    baseline_total = baseline_room + baseline_dining + baseline_transport + baseline_extras

    # Guest CO2e adjusted by eco choices.
    # Note: The reduction factors below are demo-friendly assumptions for an example app.
    room_multiplier = 1.0
    dining_multiplier = 1.0
    transport_multiplier = 1.0
    extras_multiplier = 1.0

    if skip_housekeeping:
        # Less cleaning/amenities usage affects "extras" most in this demo model.
        extras_multiplier *= 0.80

    if chose_renewable_room:
        # Renewable electricity lowers room energy emissions.
        room_multiplier *= 0.60

    if reused_towels and nights >= 2:
        # Reusing towels lowers laundry energy per night.
        room_multiplier *= 0.88
    elif reused_towels and nights < 2:
        # Keeps the business rule consistent with points: only count when nights >= 2.
        pass

    if chose_vegan_meal:
        # Plant-forward meals lower dining emissions in this demo model.
        dining_multiplier *= 0.50

    if arrived_public_transport:
        # Public transport reduces transport emissions versus driving in this demo model.
        transport_multiplier *= 0.35

    if declined_minibar:
        # Reduced minibar/consumables are treated as part of "extras" in this demo model.
        extras_multiplier *= 0.75

    guest_room = baseline_room * room_multiplier
    guest_dining = baseline_dining * dining_multiplier
    guest_transport = baseline_transport * transport_multiplier
    guest_extras = baseline_extras * extras_multiplier

    guest_total = guest_room + guest_dining + guest_transport + guest_extras
    co2_saved = clamp_non_negative(baseline_total - guest_total)

    # Points
    base_points = co2_saved * 10 * tier_multiplier

    skip_housekeeping_bonus = (20 * nights) if skip_housekeeping else 0
    vegan_meal_bonus = (50 * meals) if chose_vegan_meal else 0
    public_transport_bonus = 120 if arrived_public_transport else 0
    no_minibar_bonus = 40 if declined_minibar else 0
    reused_towels_bonus = (15 * nights) if (reused_towels and nights >= 2) else 0
    renewable_room_bonus = 100 if chose_renewable_room else 0

    total_points = (
        base_points
        + skip_housekeeping_bonus
        + vegan_meal_bonus
        + public_transport_bonus
        + no_minibar_bonus
        + reused_towels_bonus
        + renewable_room_bonus
    )

    total_baseline = baseline_total
    total_guest = guest_total

    savings_pct = (co2_saved / total_baseline) * 100 if total_baseline > 0 else 0

    st.markdown("## Impact Summary")

    st.markdown(
        f"""
        <div style="display:flex; gap:12px; margin-bottom:16px;">
          <div style="flex:1; background:#1b3a22; border:1px solid #2e7d32;
            border-radius:10px; padding:16px; text-align:center;">
            <div style="color:#aaaaaa; font-size:13px;">Your CO2e</div>
            <div style="color:white; font-size:28px; font-weight:bold;">
              {total_guest:.1f} kg</div>
          </div>
          <div style="flex:1; background:#1b3a22; border:1px solid #2e7d32;
            border-radius:10px; padding:16px; text-align:center;">
            <div style="color:#aaaaaa; font-size:13px;">CO2 Saved</div>
            <div style="color:white; font-size:28px; font-weight:bold;">
              {co2_saved:.1f} kg</div>
          </div>
          <div style="flex:1; background:#1b3a22; border:1px solid #2e7d32;
            border-radius:10px; padding:16px; text-align:center;">
            <div style="color:#aaaaaa; font-size:13px;">Points Earned 🏆</div>
            <div style="color:white; font-size:28px; font-weight:bold;">
              {total_points:,}</div>
          </div>
          <div style="flex:1; background:#1b3a22; border:1px solid #2e7d32;
            border-radius:10px; padding:16px; text-align:center;">
            <div style="color:#aaaaaa; font-size:13px;">Savings %</div>
            <div style="color:white; font-size:28px; font-weight:bold;">
              {savings_pct:.0f}%</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if savings_pct >= 90:
        st.success(
            f"🌟 Incredible! You reduced your stay's emissions by "
            f"{savings_pct:.0f}%. Please connect with our front office team "
            f"for your special gift to recognise your contribution to the "
            f"environment."
        )
    elif savings_pct >= 60:
        st.success(
            f"😊 Great job! You reduced your stay's emissions by "
            f"{savings_pct:.0f}%. Thank you for helping us protect the environment."
        )
    else:
        st.info(
            f"You’ve reduced your emissions by {savings_pct:.0f}%. "
            f"Try one more green choice to unlock special recognition."
        )

    # Impact conversions
    trees = co2_saved / 21 if co2_saved > 0 else 0.0
    driving_km = co2_saved / 0.21 if co2_saved > 0 else 0.0

    st.divider()
    st.markdown("## Baseline vs your stay")

    # Plotly grouped bar chart
    categories = ["Room energy", "Dining", "Transport", "Extras"]
    baseline_by_category = [baseline_room, baseline_dining, baseline_transport, baseline_extras]
    guest_by_category = [guest_room, guest_dining, guest_transport, guest_extras]

    fig = go.Figure()
    baseline_color = "#546e7a"  # subtle grey
    guest_accent_color = "#2e7d32"  # green accent

    fig.add_trace(go.Bar(name="Baseline", x=categories, y=baseline_by_category, marker_color=baseline_color))
    fig.add_trace(
        go.Bar(name="Guest (adjusted)", x=categories, y=guest_by_category, marker_color=guest_accent_color)
    )
    fig.update_layout(
        barmode="group",
        title="Baseline vs Guest CO2e by Category",
        xaxis_title="Category",
        yaxis_title="kg CO2e",
        legend_title_text="Scenario",
        margin=dict(l=20, r=20, t=60, b=20),
        height=420,
        paper_bgcolor="#0e1117",
        plot_bgcolor="#111a14",
        font=dict(color="#ffffff"),
        xaxis=dict(gridcolor="#1e3a1e", tickfont=dict(color="#ffffff"), title_font=dict(color="#ffffff")),
        yaxis=dict(gridcolor="#1e3a1e", tickfont=dict(color="#ffffff"), title_font=dict(color="#ffffff")),
    )
    st.plotly_chart(fig, use_container_width=True)

    st.divider()
    st.markdown("## Points Breakdown")

    formula_points = base_points  # CO2 saved × rate × tier
    bonus = (
        skip_housekeeping_bonus
        + vegan_meal_bonus
        + public_transport_bonus
        + no_minibar_bonus
        + reused_towels_bonus
        + renewable_room_bonus
    )

    st.markdown(
        f"""
        <table style="width:100%; border-collapse:collapse;
          border:1px solid #2e7d32;">
          <thead>
            <tr style="background:#1b5e20;">
              <th style="padding:12px; text-align:left; color:white;">
                Component</th>
              <th style="padding:12px; text-align:right; color:white;">
                Points</th>
            </tr>
          </thead>
          <tbody>
            <tr style="background:#1c2b1c;">
              <td style="padding:10px; color:white;">
                Formula pts (CO2 saved × 10 × tier multiplier)</td>
              <td style="padding:10px; text-align:right; color:#81c784;">
                {int(formula_points):,}</td>
            </tr>
            <tr style="background:#182c20;">
              <td style="padding:10px; color:white;">
                Eco-action bonuses</td>
              <td style="padding:10px; text-align:right; color:#81c784;">
                {int(bonus):,}</td>
            </tr>
            <tr style="background:#1b5e20;">
              <td style="padding:10px; color:white; font-weight:bold;">
                Total loyalty points</td>
              <td style="padding:10px; text-align:right; color:white;
                font-weight:bold; font-size:18px;">{total_points:,}</td>
            </tr>
          </tbody>
        </table>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"<div style='color:#6b7280; font-size:12px; margin-top:10px;'>"
        f"Impact estimate for your CO2 saved: {trees:.2f} trees (÷ 21) and {driving_km:.2f} km of driving (÷ 0.21)."
        f"</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        "<div style='text-align:center; color:#6b7280; margin-top:18px;'>"
        "Built by Jayant · Sustainability Procurement Analyst & AI Champion 🌱"
        "</div>",
        unsafe_allow_html=True,
    )

