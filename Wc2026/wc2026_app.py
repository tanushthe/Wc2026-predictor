import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import random
import math
from collections import defaultdict

# ──────────────────────────────────────────────────────────────────────────────
# 0. PAGE CONFIG  (must be first Streamlit call)
# ──────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="⚽ FIFA WC 2026 Predictor",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ──────────────────────────────────────────────────────────────────────────────
# 1. GLOBAL CSS
# ──────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .stApp                        { background-color: #0d1117; }
    .main .block-container        { padding-top: 2rem; max-width: 1200px; }
    [data-testid="stSidebar"]     { background-color: #0f172a; border-right: 1px solid #1e293b; }
    h1, h2, h3, h4                { color: #f1f5f9 !important; }
    p, li                         { color: #cbd5e1; }
    .match-card {
        background: #1e293b;
        border-radius: 10px;
        padding: 12px 8px;
        margin: 4px 0;
        text-align: center;
        border: 1px solid #334155;
        font-size: 0.85rem;
    }
    .champion-banner {
        background: linear-gradient(135deg, #92400e, #b45309, #d97706);
        border-radius: 14px;
        padding: 22px;
        text-align: center;
        font-size: 1.6rem;
        font-weight: 900;
        color: white;
        letter-spacing: 1px;
        box-shadow: 0 4px 24px rgba(217,119,6,0.45);
        margin: 1rem 0;
    }
    [data-testid="metric-container"] {
        background: #1e293b;
        border-radius: 10px;
        padding: 12px;
        border: 1px solid #334155;
    }
</style>
""", unsafe_allow_html=True)

# ──────────────────────────────────────────────────────────────────────────────
# 2. CONSTANTS & TEAM DATA
# ──────────────────────────────────────────────────────────────────────────────
FLAGS = {
    "France":"🇫🇷","England":"🏴󠁧󠁢󠁥󠁮󠁧󠁿","Spain":"🇪🇸","Germany":"🇩🇪",
    "Portugal":"🇵🇹","Netherlands":"🇳🇱","Belgium":"🇧🇪","Italy":"🇮🇹",
    "Croatia":"🇭🇷","Switzerland":"🇨🇭","Denmark":"🇩🇰","Poland":"🇵🇱",
    "Serbia":"🇷🇸","Austria":"🇦🇹","Turkey":"🇹🇷","Ukraine":"🇺🇦",
    "Brazil":"🇧🇷","Argentina":"🇦🇷","Colombia":"🇨🇴","Uruguay":"🇺🇾",
    "Ecuador":"🇪🇨","Chile":"🇨🇱","United States":"🇺🇸","Mexico":"🇲🇽",
    "Canada":"🇨🇦","Panama":"🇵🇦","Costa Rica":"🇨🇷","Honduras":"🇭🇳",
    "Morocco":"🇲🇦","Senegal":"🇸🇳","Nigeria":"🇳🇬","Egypt":"🇪🇬",
    "Ivory Coast":"🇨🇮","Ghana":"🇬🇭","Algeria":"🇩🇿","Cameroon":"🇨🇲",
    "Tunisia":"🇹🇳","Japan":"🇯🇵","South Korea":"🇰🇷","Iran":"🇮🇷",
    "Saudi Arabia":"🇸🇦","Australia":"🇦🇺","Qatar":"🇶🇦","Iraq":"🇮🇶",
    "Jordan":"🇯🇴","New Zealand":"🇳🇿","Paraguay":"🇵🇾","Jamaica":"🇯🇲",
    "DR Congo":"🇨🇩",
}

CONF_COLORS = {
    "UEFA":"#3b82f6","CONMEBOL":"#10b981","CONCACAF":"#f59e0b",
    "CAF":"#ef4444","AFC":"#8b5cf6","OFC":"#06b6d4",
}

#         name                   rank  titles  form   value   conf
TEAM_DATA = [
    # UEFA (16)
    ("France",           2,  2, 8.5,  980, "UEFA"),
    ("England",          5,  1, 8.0, 1100, "UEFA"),
    ("Spain",            8,  1, 7.5,  890, "UEFA"),
    ("Germany",         14,  4, 7.0,  780, "UEFA"),
    ("Portugal",         6,  0, 8.0,  730, "UEFA"),
    ("Netherlands",      7,  0, 7.5,  680, "UEFA"),
    ("Belgium",          3,  0, 7.0,  620, "UEFA"),
    ("Italy",            9,  4, 6.5,  580, "UEFA"),
    ("Croatia",         10,  0, 7.0,  290, "UEFA"),
    ("Switzerland",     20,  0, 6.5,  340, "UEFA"),
    ("Denmark",         21,  0, 6.5,  380, "UEFA"),
    ("Poland",          28,  0, 6.0,  340, "UEFA"),
    ("Serbia",          33,  0, 6.0,  290, "UEFA"),
    ("Austria",         25,  0, 6.0,  290, "UEFA"),
    ("Turkey",          40,  0, 5.5,  240, "UEFA"),
    ("Ukraine",         24,  0, 5.5,  240, "UEFA"),
    # CONMEBOL (6)
    ("Brazil",           1,  5, 8.5,  880, "CONMEBOL"),
    ("Argentina",        4,  3, 9.0,  840, "CONMEBOL"),
    ("Colombia",        14,  0, 7.0,  440, "CONMEBOL"),
    ("Uruguay",         18,  2, 6.5,  290, "CONMEBOL"),
    ("Ecuador",         44,  0, 5.5,  190, "CONMEBOL"),
    ("Chile",           53,  2, 5.5,  190, "CONMEBOL"),
    # CONCACAF (6)
    ("United States",   13,  0, 7.0,  490, "CONCACAF"),
    ("Mexico",          15,  0, 6.5,  340, "CONCACAF"),
    ("Canada",          43,  0, 6.0,  290, "CONCACAF"),
    ("Panama",          75,  0, 5.0,   95, "CONCACAF"),
    ("Costa Rica",      56,  0, 5.0,   95, "CONCACAF"),
    ("Honduras",        80,  0, 4.5,   75, "CONCACAF"),
    # CAF (9)
    ("Morocco",         12,  0, 7.5,  340, "CAF"),
    ("Senegal",         20,  0, 6.5,  240, "CAF"),
    ("Nigeria",         35,  0, 6.0,  190, "CAF"),
    ("Egypt",           34,  0, 6.0,  140, "CAF"),
    ("Ivory Coast",     36,  0, 6.0,  190, "CAF"),
    ("Ghana",           60,  0, 5.5,  140, "CAF"),
    ("Algeria",         42,  0, 5.5,  140, "CAF"),
    ("Cameroon",        45,  0, 5.0,  140, "CAF"),
    ("Tunisia",         38,  0, 5.5,  115, "CAF"),
    # AFC (8)
    ("Japan",           17,  0, 7.5,  290, "AFC"),
    ("South Korea",     22,  0, 7.0,  240, "AFC"),
    ("Iran",            23,  0, 6.5,  140, "AFC"),
    ("Saudi Arabia",    56,  0, 6.0,  190, "AFC"),
    ("Australia",       23,  0, 6.0,  190, "AFC"),
    ("Qatar",           37,  0, 5.5,   95, "AFC"),
    ("Iraq",            70,  0, 5.0,   75, "AFC"),
    ("Jordan",          87,  0, 4.5,   75, "AFC"),
    # OFC (1)
    ("New Zealand",    110,  0, 4.0,   55, "OFC"),
    # Playoff entries (3)
    ("Paraguay",        58,  0, 5.0,  140, "CONMEBOL"),
    ("Jamaica",         50,  0, 4.5,   75, "CONCACAF"),
    ("DR Congo",        55,  0, 5.0,   95, "CAF"),
]

# ── Build DataFrame ───────────────────────────────────────────────────────────
df = pd.DataFrame(TEAM_DATA, columns=["team","fifa_rank","wc_titles","recent_form","squad_value","confederation"])
df = df.drop_duplicates(subset="team").reset_index(drop=True)
MAX_RANK = int(df["fifa_rank"].max())

def _raw_strength(r):
    return (
        (MAX_RANK - r.fifa_rank) / MAX_RANK * 35 +
        min(r.wc_titles * 3, 15) +
        r.recent_form * 2 +
        min(r.squad_value / 1100 * 30, 30)
    )

df["_s"] = df.apply(_raw_strength, axis=1)
df["_a"] = df["_s"] * 0.60 + df["recent_form"] * 1.0
df["_d"] = df["_s"] * 0.40 + (10 - df["recent_form"]) * 0.5 + 30

for out_col, raw_col in [("strength","_s"),("attack","_a"),("defense","_d")]:
    mn, mx = df[raw_col].min(), df[raw_col].max()
    df[out_col] = (df[raw_col] - mn) / (mx - mn) * 100

df.drop(columns=["_s","_a","_d"], inplace=True)

TEAMS    = df.set_index("team").to_dict("index")
ALL_TEAMS = sorted(df["team"].tolist())

# ──────────────────────────────────────────────────────────────────────────────
# 3. SIMULATION ENGINE
# ──────────────────────────────────────────────────────────────────────────────

def _lambdas(team_a, team_b):
    """Expected goals (λ) for each team via attack/defense ratings."""
    a, b = TEAMS[team_a], TEAMS[team_b]
    la = max(0.30, 0.40 + 1.80 * (a["attack"]/100) * (1 - b["defense"]/200))
    lb = max(0.30, 0.40 + 1.80 * (b["attack"]/100) * (1 - a["defense"]/200))
    return la, lb

def predict_match(team_a, team_b, n=10_000):
    """Full Monte Carlo match prediction using Poisson goal model."""
    la, lb = _lambdas(team_a, team_b)
    ga = np.random.poisson(la, n)
    gb = np.random.poisson(lb, n)
    return {
        "win_a":    float(np.sum(ga > gb)) / n,
        "draw":     float(np.sum(ga == gb)) / n,
        "win_b":    float(np.sum(ga < gb)) / n,
        "lambda_a": la,
        "lambda_b": lb,
    }

def _ko_match(team_a, team_b):
    """Single knockout match. Returns (winner, goals_a, goals_b)."""
    la, lb = _lambdas(team_a, team_b)
    ga = int(np.random.poisson(la))
    gb = int(np.random.poisson(lb))
    if ga != gb:
        return (team_a if ga > gb else team_b), ga, gb
    # Penalty shootout — weighted by strength
    sa = TEAMS[team_a]["strength"]
    sb = TEAMS[team_b]["strength"]
    winner = team_a if random.random() < sa / (sa + sb) else team_b
    return winner, ga, gb

def simulate_group_stage(groups):
    """
    Simulate all 12 groups of 4.
    Returns (standings_dict, list of 32 advancing teams).
    Top 2 per group (24) + best 8 of 12 third-place teams = 32.
    """
    standings = {}
    for idx, group in enumerate(groups):
        letter = chr(65 + idx)
        s = {t: {"pts":0,"gf":0,"ga":0,"gd":0} for t in group}
        for i in range(len(group)):
            for j in range(i+1, len(group)):
                ta, tb = group[i], group[j]
                la, lb = _lambdas(ta, tb)
                ga, gb = int(np.random.poisson(la)), int(np.random.poisson(lb))
                s[ta]["gf"]+=ga; s[ta]["ga"]+=gb; s[ta]["gd"]+=ga-gb
                s[tb]["gf"]+=gb; s[tb]["ga"]+=ga; s[tb]["gd"]+=gb-ga
                if   ga > gb: s[ta]["pts"] += 3
                elif ga < gb: s[tb]["pts"] += 3
                else:         s[ta]["pts"] += 1; s[tb]["pts"] += 1
        ranked = sorted(group, key=lambda t:(s[t]["pts"],s[t]["gd"],s[t]["gf"]), reverse=True)
        standings[letter] = [(t, s[t]) for t in ranked]

    auto, thirds = [], []
    for letter, stand in standings.items():
        auto += [stand[0][0], stand[1][0]]
        thirds.append(stand[2])   # (team, stats)
    thirds.sort(key=lambda x:(x[1]["pts"],x[1]["gd"],x[1]["gf"]), reverse=True)
    wild = [t for t,_ in thirds[:8]]
    return standings, auto + wild   # 24 + 8 = 32

def simulate_knockout(teams_32):
    """Run knockout from Round of 32 → Final."""
    rounds_order = ["Round of 32","Round of 16","Quarterfinals","Semifinals"]
    res = {r:[] for r in rounds_order + ["Final"]}
    bracket = list(teams_32)
    for rnd in rounds_order:
        nxt = []
        for i in range(0, len(bracket), 2):
            winner, ga, gb = _ko_match(bracket[i], bracket[i+1])
            res[rnd].append({"team_a":bracket[i],"team_b":bracket[i+1],
                             "goals_a":ga,"goals_b":gb,"winner":winner})
            nxt.append(winner)
        bracket = nxt
    winner, ga, gb = _ko_match(bracket[0], bracket[1])
    res["Final"].append({"team_a":bracket[0],"team_b":bracket[1],
                         "goals_a":ga,"goals_b":gb,"winner":winner})
    res["Winner"] = winner
    return res

def build_groups():
    """
    Create 12 seeded groups of 4 using pot-based draw.
    Pot 1: 3 hosts (USA, Mexico, Canada) + 9 next-best teams.
    """
    sorted_t = df.sort_values("strength", ascending=False)["team"].tolist()
    hosts  = ["United States","Mexico","Canada"]
    others = [t for t in sorted_t if t not in hosts]
    pot1 = hosts + others[:9]     # 12
    pot2 = others[9:21]           # 12
    pot3 = others[21:33]          # 12
    pot4 = others[33:45]          # 12
    groups = [[] for _ in range(12)]
    for pot in [pot1, pot2, pot3, pot4]:
        shuf = pot[:]
        random.shuffle(shuf)
        for gi in range(12):
            groups[gi].append(shuf[gi])
    return groups

# ──────────────────────────────────────────────────────────────────────────────
# 4. SIDEBAR
# ──────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='text-align:center;padding:1.2rem 0'>
        <div style='font-size:2.8rem'>⚽</div>
        <div style='font-size:1.35rem;font-weight:900;color:#fbbf24;letter-spacing:1px'>FIFA WC 2026</div>
        <div style='font-size:0.75rem;color:#64748b;margin-top:4px'>Prediction Engine</div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")

    page = st.radio("", [
        "🏠 Overview",
        "🌍 Teams",
        "⚔️ Match Predictor",
        "🏆 Tournament Simulator",
        "📊 Win Probabilities",
    ], label_visibility="collapsed")

    st.markdown("---")
    st.markdown("""
    <div style='font-size:0.72rem;color:#475569;text-align:center'>
        <b style='color:#64748b'>Model</b><br>
        Poisson Goal Distribution<br>
        Monte Carlo Simulation<br>
        Elo-style Strength Ratings
    </div>
    """, unsafe_allow_html=True)

# ──────────────────────────────────────────────────────────────────────────────
# 5. PAGES
# ──────────────────────────────────────────────────────────────────────────────

# ── OVERVIEW ──────────────────────────────────────────────────────────────────
if page == "🏠 Overview":
    st.markdown("<h1 style='text-align:center;color:#fbbf24'>⚽ FIFA World Cup 2026</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center;color:#94a3b8;font-size:1.05rem'>AI-powered predictions &nbsp;•&nbsp; USA · Canada · Mexico</p>", unsafe_allow_html=True)
    st.markdown("---")

    cols = st.columns(5)
    for c, label, val in zip(cols,
        ["Teams","Groups","Matches","Host Nations","Confederations"],
        ["48",   "12",    "104",    "3",           "6"]):
        c.metric(label, val)

    st.markdown("---")

    top15 = df.nlargest(15, "strength").sort_values("strength")
    fig1 = px.bar(
        top15, x="strength", y="team", orientation="h",
        color="confederation", color_discrete_map=CONF_COLORS,
        labels={"strength":"Strength Score (0–100)","team":""},
        title="🔝 Top 15 Teams by Strength Score", height=460,
    )
    fig1.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                       font_color="#f1f5f9", legend_title_text="Confederation")
    st.plotly_chart(fig1, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        conf_c = df["confederation"].value_counts().reset_index()
        conf_c.columns = ["Confederation","Teams"]
        fig2 = px.pie(conf_c, names="Confederation", values="Teams",
                      color_discrete_sequence=list(CONF_COLORS.values()),
                      hole=0.38, title="🌐 Teams by Confederation")
        fig2.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="#f1f5f9")
        st.plotly_chart(fig2, use_container_width=True)
    with col2:
        sv = df.groupby("confederation")["squad_value"].mean().reset_index()
        fig3 = px.bar(sv, x="confederation", y="squad_value",
                      color="confederation", color_discrete_map=CONF_COLORS,
                      labels={"squad_value":"Avg Squad Value (M€)","confederation":""},
                      title="💰 Avg Squad Value by Confederation")
        fig3.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="#f1f5f9", showlegend=False)
        st.plotly_chart(fig3, use_container_width=True)

    with st.expander("ℹ️ How the model works"):
        st.markdown("""
        **Strength Score** (0–100) combines four weighted features:

        | Feature | Weight | Notes |
        |---|---|---|
        | FIFA World Ranking (inverted) | 35% | Lower rank → higher score |
        | World Cup Titles (historical) | 15% | Capped at 5 titles |
        | Recent Form | 20% | Scale 1–10 |
        | Squad Market Value | 30% | Sourced from Transfermarkt estimates |

        **Match Simulation** uses a **Poisson Goal Model**: each team's expected goals (λ) are
        derived from attack/defense ratings. Goals are sampled from Poisson distributions.
        Knockout draws are resolved by a simulated **penalty shootout** (weighted by strength).

        **Monte Carlo**: the entire 104-match tournament is simulated thousands of times,
        producing realistic probability distributions for every team.
        """)

# ── TEAMS ─────────────────────────────────────────────────────────────────────
elif page == "🌍 Teams":
    st.markdown("# 🌍 All 48 Teams")
    st.markdown("Browse stats, sort, filter, and compare teams with a radar chart.")
    st.markdown("---")

    c1, c2 = st.columns([3,1])
    with c1:
        confs = st.multiselect("Confederation", df["confederation"].unique().tolist(),
                               default=df["confederation"].unique().tolist())
    with c2:
        sort_col = st.selectbox("Sort by", ["strength","fifa_rank","squad_value","recent_form","wc_titles"])

    filtered = df[df["confederation"].isin(confs)].sort_values(
        sort_col, ascending=(sort_col == "fifa_rank")).copy()
    filtered["Flag"] = filtered["team"].map(FLAGS).fillna("🏳")
    disp = filtered[["Flag","team","confederation","fifa_rank","wc_titles","recent_form","squad_value","strength"]].copy()
    disp.columns = ["🏳","Team","Confederation","FIFA Rank","WC Titles","Form (1–10)","Squad Value (M€)","Strength"]
    disp["Strength"] = disp["Strength"].round(1)
    st.dataframe(disp, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.subheader("📡 Team Comparison Radar")
    picks = st.multiselect("Select teams to compare (max 5)", ALL_TEAMS,
                           default=["Brazil","France","Argentina","England","Spain"])
    if picks:
        cats = ["Ranking","WC Legacy","Form","Squad Value","Attack","Defense"]
        fig_r = go.Figure()
        for tm in picks[:5]:
            t = TEAMS[tm]
            vals = [
                (MAX_RANK - t["fifa_rank"]) / MAX_RANK * 100,
                min(t["wc_titles"] / 5 * 100, 100),
                t["recent_form"] / 10 * 100,
                min(t["squad_value"] / 1100 * 100, 100),
                t["attack"],
                t["defense"],
            ]
            vals += [vals[0]]
            flag = FLAGS.get(tm,"")
            fig_r.add_trace(go.Scatterpolar(r=vals, theta=cats+[cats[0]], fill="toself",
                                            name=f"{flag} {tm}", opacity=0.75))
        fig_r.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0,100])),
            paper_bgcolor="rgba(0,0,0,0)", font_color="#f1f5f9",
            height=500, title="Attribute Comparison (0–100 scale)"
        )
        st.plotly_chart(fig_r, use_container_width=True)

# ── MATCH PREDICTOR ───────────────────────────────────────────────────────────
elif page == "⚔️ Match Predictor":
    st.markdown("# ⚔️ Match Predictor")
    st.markdown("Pick any two teams and simulate the match using the Poisson goal model.")
    st.markdown("---")

    c1, cv, c2 = st.columns([5,1,5])
    with c1:
        team_a = st.selectbox("Team A", ALL_TEAMS, index=ALL_TEAMS.index("Brazil"))
    with cv:
        st.markdown("<br><br><div style='text-align:center;font-size:1.5rem;color:#fbbf24;font-weight:bold'>VS</div>",
                    unsafe_allow_html=True)
    with c2:
        team_b = st.selectbox("Team B", ALL_TEAMS, index=ALL_TEAMS.index("France"))

    n_sims = st.slider("Simulation size (higher = more precise probabilities)",
                       1_000, 50_000, 10_000, step=1_000)

    if st.button("⚡ Predict Match", type="primary", use_container_width=True):
        if team_a == team_b:
            st.error("⚠️ Please select two different teams.")
        else:
            with st.spinner("Simulating match…"):
                res = predict_match(team_a, team_b, n_sims)

            st.markdown("---")
            fa, fb = FLAGS.get(team_a,""), FLAGS.get(team_b,"")
            m1, m2, m3 = st.columns(3)
            m1.metric(f"{fa} {team_a} Win",  f"{res['win_a']*100:.1f}%")
            m2.metric("🤝 Draw",              f"{res['draw']*100:.1f}%")
            m3.metric(f"{fb} {team_b} Win",  f"{res['win_b']*100:.1f}%")

            fig_p = go.Figure(go.Bar(
                x=[f"{fa} {team_a}", "Draw", f"{fb} {team_b}"],
                y=[res["win_a"]*100, res["draw"]*100, res["win_b"]*100],
                marker_color=["#3b82f6","#6b7280","#ef4444"],
                text=[f"{v:.1f}%" for v in [res["win_a"]*100, res["draw"]*100, res["win_b"]*100]],
                textposition="outside",
            ))
            fig_p.update_layout(
                title="Win Probabilities", yaxis_title="Probability (%)",
                yaxis_range=[0,105],
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font_color="#f1f5f9", height=340,
            )
            st.plotly_chart(fig_p, use_container_width=True)

            st.subheader("⚽ Expected Goals & Scoring Distribution")
            mg1, mg2 = st.columns(2)
            mg1.metric(f"{fa} {team_a} Exp. Goals", f"{res['lambda_a']:.2f}")
            mg2.metric(f"{fb} {team_b} Exp. Goals", f"{res['lambda_b']:.2f}")

            k_range = list(range(8))
            dist_a = [math.exp(-res["lambda_a"]) * res["lambda_a"]**k / math.factorial(k)*100 for k in k_range]
            dist_b = [math.exp(-res["lambda_b"]) * res["lambda_b"]**k / math.factorial(k)*100 for k in k_range]
            fig_g = go.Figure()
            fig_g.add_trace(go.Bar(name=f"{fa} {team_a}", x=k_range, y=dist_a, marker_color="#3b82f6"))
            fig_g.add_trace(go.Bar(name=f"{fb} {team_b}", x=k_range, y=dist_b, marker_color="#ef4444"))
            fig_g.update_layout(
                barmode="group", xaxis_title="Goals Scored", yaxis_title="Probability (%)",
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font_color="#f1f5f9", height=300,
                title="Probability of Scoring N Goals"
            )
            st.plotly_chart(fig_g, use_container_width=True)

            st.subheader("📊 Head-to-Head Attributes")
            ta_s, tb_s = TEAMS[team_a], TEAMS[team_b]
            h2h = pd.DataFrame({
                "Attribute": ["FIFA Rank","WC Titles","Recent Form (/10)","Squad Value (M€)",
                              "Strength (0–100)","Attack Rating","Defense Rating"],
                f"{fa} {team_a}": [
                    ta_s["fifa_rank"], ta_s["wc_titles"], f"{ta_s['recent_form']:.1f}",
                    ta_s["squad_value"], f"{ta_s['strength']:.1f}",
                    f"{ta_s['attack']:.1f}", f"{ta_s['defense']:.1f}"
                ],
                f"{fb} {team_b}": [
                    tb_s["fifa_rank"], tb_s["wc_titles"], f"{tb_s['recent_form']:.1f}",
                    tb_s["squad_value"], f"{tb_s['strength']:.1f}",
                    f"{tb_s['attack']:.1f}", f"{tb_s['defense']:.1f}"
                ],
            })
            st.dataframe(h2h, use_container_width=True, hide_index=True)

# ── TOURNAMENT SIMULATOR ──────────────────────────────────────────────────────
elif page == "🏆 Tournament Simulator":
    st.markdown("# 🏆 Tournament Simulator")
    st.markdown("Simulate the full 2026 World Cup — group stage through the final.")
    st.markdown("---")

    col_seed, col_info = st.columns([2,3])
    with col_seed:
        seed = st.number_input("Random seed (0 = fresh random each run)",
                               min_value=0, max_value=99999, value=0)
    with col_info:
        st.info("📌 48 teams seeded into **12 groups of 4** · Top 2 per group + 8 best 3rd-place teams = **32 advance** · Then: R32 → R16 → QF → SF → Final")

    if st.button("🚀 Simulate Full World Cup!", type="primary", use_container_width=True):
        if seed > 0:
            random.seed(int(seed))
            np.random.seed(int(seed))

        with st.spinner("⚽ Simulating group stage (72 matches)…"):
            groups = build_groups()
            standings, advancing = simulate_group_stage(groups)

        with st.spinner("🏆 Running knockout rounds…"):
            random.shuffle(advancing)
            ko = simulate_knockout(advancing)

        champion = ko["Winner"]
        flag_c = FLAGS.get(champion,"🏆")
        st.markdown(f"""
        <div class='champion-banner'>
            {flag_c}&nbsp; WORLD CUP 2026 CHAMPION: {champion.upper()} &nbsp;{flag_c}
        </div>
        """, unsafe_allow_html=True)
        st.balloons()

        # Group Stage Standings
        st.markdown("---")
        st.subheader("📋 Group Stage Results")
        g_cols = st.columns(3)
        for idx, (letter, standing) in enumerate(standings.items()):
            with g_cols[idx % 3]:
                rows = []
                for rank, (team, s) in enumerate(standing):
                    status = "✅" if rank < 2 else ("🟡" if rank == 2 else "❌")
                    flag   = FLAGS.get(team,"🏳")
                    rows.append({"":status,"Team":f"{flag} {team}",
                                 "Pts":s["pts"],"GF":s["gf"],"GA":s["ga"],"GD":s["gd"]})
                st.markdown(f"**Group {letter}**")
                st.dataframe(pd.DataFrame(rows), use_container_width=True,
                             hide_index=True, height=188)
        st.caption("✅ Auto-qualified  |  🟡 3rd place (top 8 advance)  |  ❌ Eliminated")

        # Knockout Bracket
        st.markdown("---")
        st.subheader("🏆 Knockout Results")
        for rnd in ["Round of 32","Round of 16","Quarterfinals","Semifinals","Final"]:
            matches = ko[rnd]
            n = len(matches)
            with st.expander(f"**{rnd}** — {n} match{'es' if n>1 else ''}",
                             expanded=(rnd in ["Semifinals","Final"])):
                n_cols = min(4, n)
                cols   = st.columns(n_cols)
                for i, m in enumerate(matches):
                    a, b, w = m["team_a"], m["team_b"], m["winner"]
                    ga, gb  = m["goals_a"], m["goals_b"]
                    pens    = " ⚡pens" if ga == gb else ""
                    fa2, fb2 = FLAGS.get(a,"🏳"), FLAGS.get(b,"🏳")
                    with cols[i % n_cols]:
                        st.markdown(f"""
                        <div class='match-card'>
                            <div style='color:{"#22c55e" if w==a else "#94a3b8"};font-weight:{"800" if w==a else "400"}'>
                                {"🏆 " if w==a else ""}{fa2} {a}
                            </div>
                            <div style='color:#64748b;margin:5px 0;font-size:0.88rem'>
                                {ga} &mdash; {gb}{pens}
                            </div>
                            <div style='color:{"#22c55e" if w==b else "#475569"};font-weight:{"800" if w==b else "400"}'>
                                {"🏆 " if w==b else ""}{fb2} {b}
                            </div>
                        </div>
                        """, unsafe_allow_html=True)

# ── WIN PROBABILITIES ─────────────────────────────────────────────────────────
elif page == "📊 Win Probabilities":
    st.markdown("# 📊 Win Probabilities")
    st.markdown("Monte Carlo analysis: simulate the entire tournament thousands of times to find true win odds.")
    st.markdown("---")

    n_mc = st.slider("Number of tournament simulations", 100, 2000, 500, step=100)
    st.caption("⚠️ 500 runs ≈ a few seconds. 2000 runs gives smoother probability curves.")

    if st.button("🎲 Run Monte Carlo", type="primary", use_container_width=True):
        win_c = defaultdict(int)
        sf_c  = defaultdict(int)
        qf_c  = defaultdict(int)
        pb    = st.progress(0.0)
        txt   = st.empty()

        for i in range(n_mc):
            grps = build_groups()
            _, adv = simulate_group_stage(grps)
            random.shuffle(adv)
            r = simulate_knockout(adv)

            win_c[r["Winner"]] += 1
            for m in r["Semifinals"]:
                sf_c[m["team_a"]] += 1; sf_c[m["team_b"]] += 1
            for m in r["Quarterfinals"]:
                qf_c[m["team_a"]] += 1; qf_c[m["team_b"]] += 1

            if (i+1) % 20 == 0:
                pb.progress((i+1)/n_mc)
                txt.text(f"Simulated {i+1} / {n_mc} tournaments…")

        pb.progress(1.0); txt.empty()

        # Build results DataFrame
        res_df = df[["team","confederation","fifa_rank"]].copy()
        res_df["win_pct"] = res_df["team"].map(win_c).fillna(0) / n_mc * 100
        res_df["sf_pct"]  = res_df["team"].map(sf_c).fillna(0)  / n_mc * 100
        res_df["qf_pct"]  = res_df["team"].map(qf_c).fillna(0)  / n_mc * 100
        res_df = res_df.sort_values("win_pct", ascending=False)

        top1 = res_df.iloc[0]
        flag_top = FLAGS.get(top1["team"],"🏆")
        st.success(f"🏆 Most likely champion across {n_mc} simulations: **{flag_top} {top1['team']}** — {top1['win_pct']:.1f}% win rate")

        col_l, col_r = st.columns(2)
        with col_l:
            st.subheader("🏆 Championship Probability")
            top_w = res_df[res_df["win_pct"] > 0].head(16).sort_values("win_pct").copy()
            top_w["Label"] = top_w["team"].map(lambda t: f"{FLAGS.get(t,'🏳')} {t}")
            fig_w = px.bar(top_w, x="win_pct", y="Label", orientation="h",
                           color="confederation", color_discrete_map=CONF_COLORS,
                           labels={"win_pct":"Win %","Label":""}, height=520)
            fig_w.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="#f1f5f9", showlegend=True)
            st.plotly_chart(fig_w, use_container_width=True)

        with col_r:
            st.subheader("🥈 Semifinal Probability")
            top_sf = res_df[res_df["sf_pct"] > 0].head(16).sort_values("sf_pct").copy()
            top_sf["Label"] = top_sf["team"].map(lambda t: f"{FLAGS.get(t,'🏳')} {t}")
            fig_sf = px.bar(top_sf, x="sf_pct", y="Label", orientation="h",
                            color="confederation", color_discrete_map=CONF_COLORS,
                            labels={"sf_pct":"Semis %","Label":""}, height=520)
            fig_sf.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="#f1f5f9", showlegend=False)
            st.plotly_chart(fig_sf, use_container_width=True)

        st.subheader("🎯 Win Probability vs FIFA Ranking")
        sc_df = res_df[res_df["win_pct"] > 0].copy()
        sc_df["Label"] = sc_df["team"].map(lambda t: f"{FLAGS.get(t,'🏳')} {t}")
        fig_sc = px.scatter(sc_df, x="fifa_rank", y="win_pct", size="win_pct",
                            color="confederation", color_discrete_map=CONF_COLORS,
                            text="Label",
                            labels={"fifa_rank":"FIFA Rank (lower = better)","win_pct":"Win %"},
                            height=460)
        fig_sc.update_traces(textposition="top center")
        fig_sc.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="#f1f5f9")
        st.plotly_chart(fig_sc, use_container_width=True)

        st.subheader("📋 Full Probability Table")
        out_df = res_df.copy()
        out_df["Flag"]    = out_df["team"].map(FLAGS).fillna("🏳")
        out_df["win_pct"] = out_df["win_pct"].round(1)
        out_df["sf_pct"]  = out_df["sf_pct"].round(1)
        out_df["qf_pct"]  = out_df["qf_pct"].round(1)
        out_df = out_df[["Flag","team","confederation","fifa_rank","win_pct","sf_pct","qf_pct"]]
        out_df.columns    = ["🏳","Team","Confederation","FIFA Rank","Win %","Semis %","QF %"]
        st.dataframe(out_df, use_container_width=True, hide_index=True)
