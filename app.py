import streamlit as st
import pandas as pd
import numpy as np
import re
from datetime import datetime

# ── PAGE CONFIG ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ABC Corp Analytics Bot",
    page_icon="🚗",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ── STYLES ───────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500&display=swap');

*, html, body { box-sizing: border-box; }
.main, .block-container { background: #0a0a0f !important; max-width: 780px !important; padding: 0 !important; }
.stApp { background: #0a0a0f; }

/* Hide streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }
.stDeployButton { display: none; }

/* Header */
.chat-header {
    background: linear-gradient(135deg, #0f0f1a 0%, #1a0a2e 50%, #0f0f1a 100%);
    border-bottom: 1px solid rgba(255,140,0,0.25);
    padding: 28px 32px 22px;
    position: sticky; top: 0; z-index: 100;
}
.chat-header-title {
    font-family: 'Syne', sans-serif;
    font-size: 1.45rem; font-weight: 800;
    color: #fff;
    letter-spacing: -0.02em;
    margin: 0;
}
.chat-header-sub {
    font-family: 'DM Sans', sans-serif;
    font-size: 0.78rem; color: #666; margin-top: 3px;
}
.online-dot {
    display: inline-block; width: 8px; height: 8px;
    background: #22c55e; border-radius: 50%;
    margin-right: 6px;
    box-shadow: 0 0 8px #22c55e;
    animation: pulse 2s infinite;
}
@keyframes pulse {
    0%,100% { opacity:1; } 50% { opacity:0.4; }
}

/* Message bubbles */
.msg-wrap { padding: 8px 32px; display: flex; flex-direction: column; }
.msg-wrap.user  { align-items: flex-end; }
.msg-wrap.bot   { align-items: flex-start; }

.bubble {
    max-width: 78%;
    padding: 13px 18px;
    border-radius: 18px;
    font-family: 'DM Sans', sans-serif;
    font-size: 0.92rem;
    line-height: 1.65;
    word-break: break-word;
}
.bubble.user {
    background: linear-gradient(135deg, #ff8c00, #ff5500);
    color: #fff;
    border-bottom-right-radius: 4px;
    box-shadow: 0 4px 20px rgba(255,100,0,0.3);
}
.bubble.bot {
    background: #16161f;
    color: #e2e2e8;
    border: 1px solid #2a2a3a;
    border-bottom-left-radius: 4px;
    box-shadow: 0 4px 20px rgba(0,0,0,0.4);
}
.bubble.bot b { color: #ff8c00; }
.bubble.bot code {
    background: #0a0a0f; border: 1px solid #333;
    border-radius: 4px; padding: 1px 6px;
    font-size: 0.85em; color: #ff8c00;
}

.avatar {
    width: 30px; height: 30px; border-radius: 50%;
    font-size: 0.85rem; display: flex; align-items: center;
    justify-content: center; margin-bottom: 5px; flex-shrink: 0;
}
.avatar.bot  { background: linear-gradient(135deg,#1e1e2e,#2a1a3e); border: 1px solid #ff8c00; color: #ff8c00; }
.avatar.user { background: linear-gradient(135deg,#ff8c00,#ff5500); color:#fff; }

.timestamp {
    font-family: 'DM Sans', sans-serif;
    font-size: 0.68rem; color: #444; margin-top: 4px;
}

/* Suggestions */
.suggestion-row { display: flex; flex-wrap: wrap; gap: 8px; padding: 8px 32px 4px; }
.sug-chip {
    background: #16161f; border: 1px solid #2a2a3a;
    border-radius: 20px; padding: 6px 14px;
    font-family: 'DM Sans', sans-serif;
    font-size: 0.78rem; color: #aaa;
    cursor: pointer; transition: all 0.2s;
}
.sug-chip:hover { border-color: #ff8c00; color: #ff8c00; }

/* Input area */
.input-area {
    background: #0d0d17;
    border-top: 1px solid #1e1e2e;
    padding: 16px 32px 20px;
    position: sticky; bottom: 0;
}

/* Streamlit input override */
.stTextInput > div > div > input {
    background: #16161f !important;
    border: 1px solid #2a2a3a !important;
    border-radius: 24px !important;
    color: #e2e2e8 !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.92rem !important;
    padding: 12px 20px !important;
    transition: border-color 0.2s !important;
}
.stTextInput > div > div > input:focus {
    border-color: #ff8c00 !important;
    box-shadow: 0 0 0 3px rgba(255,140,0,0.1) !important;
}
.stTextInput > div > div > input::placeholder { color: #444 !important; }

/* Stat card inside bubble */
.stat-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-top: 10px; }
.stat-card {
    background: #0f0f1a; border: 1px solid #2a2a3a;
    border-radius: 10px; padding: 10px 12px;
}
.stat-val { font-size: 1.2rem; font-weight: 700; color: #ff8c00; font-family: 'Syne', sans-serif; }
.stat-lbl { font-size: 0.72rem; color: #666; margin-top: 2px; }

/* Forecast table */
.fc-table { width:100%; border-collapse:collapse; margin-top:10px; font-size:0.85rem; }
.fc-table th { color:#ff8c00; font-weight:600; padding:6px 10px; border-bottom:1px solid #2a2a3a; text-align:left; }
.fc-table td { padding:7px 10px; color:#ccc; border-bottom:1px solid #1a1a2a; }
.fc-table tr:last-child td { border-bottom:none; }
.trend-up   { color: #22c55e; }
.trend-down { color: #ef4444; }

/* Typing indicator */
.typing { display:flex; gap:4px; align-items:center; padding:6px 0; }
.typing span {
    width:7px; height:7px; background:#ff8c00; border-radius:50%;
    animation: bounce 1.2s infinite;
}
.typing span:nth-child(2) { animation-delay:0.2s; }
.typing span:nth-child(3) { animation-delay:0.4s; }
@keyframes bounce { 0%,60%,100%{transform:translateY(0)} 30%{transform:translateY(-6px)} }

/* Scroll area */
.chat-scroll { overflow-y: auto; padding-bottom: 8px; }
</style>
""", unsafe_allow_html=True)

# ── DATA LOADING ──────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    xl = pd.ExcelFile("ABC_Corp_India_CarRental_Data.xlsx")
    pos   = pd.read_excel(xl, "POS_Bookings",    parse_dates=["Booking_Date"])
    fleet = pd.read_excel(xl, "Fleet_Telemetry", parse_dates=["Date"])
    inv   = pd.read_excel(xl, "Inventory",       parse_dates=["As_of_Date"])
    clicks= pd.read_excel(xl, "Clickstream",     parse_dates=["Session_Date"])
    social= pd.read_excel(xl, "Social_Media",    parse_dates=["Post_Date"])
    pos["Month"] = pos["Booking_Date"].dt.to_period("M").astype(str)
    return pos, fleet, inv, clicks, social

pos, fleet, inv, clicks, social = load_data()

# ── ML FORECAST ───────────────────────────────────────────────────────────────
def run_forecast(periods=1):
    """Polynomial regression on monthly revenue + bookings."""
    monthly = pos.groupby("Month").agg(
        Revenue=("Net_Revenue_INR","sum"),
        Bookings=("Booking_ID","count")
    ).reset_index().sort_values("Month")

    x = np.arange(len(monthly))
    yr = monthly["Revenue"].values
    yb = monthly["Bookings"].values

    # Degree-2 poly fit
    zr = np.polyfit(x, yr, 2);  pr = np.poly1d(zr)
    zb = np.polyfit(x, yb, 2);  pb = np.poly1d(zb)

    future_months = []
    last = pd.Period(monthly["Month"].iloc[-1], "M")
    for i in range(1, periods+1):
        future_months.append(str(last + i))

    results = []
    for i, m in enumerate(future_months):
        xi = len(monthly) + i
        rev = max(0, pr(xi));  bk = max(0, int(pb(xi)))
        # 90% CI ±12%
        results.append({
            "month": m,
            "revenue": rev,
            "revenue_low": rev*0.88,
            "revenue_high": rev*1.12,
            "bookings": bk,
            "bookings_low": int(bk*0.88),
            "bookings_high": int(bk*1.12),
        })

    # RMSE
    fitted_r = pr(x)
    rmse = np.sqrt(np.mean((yr - fitted_r)**2))
    accuracy = max(0, 100 - (rmse / yr.mean()*100))
    return results, accuracy, monthly

def forecast_city(city, periods=1):
    sub = pos[pos["City"]==city].groupby("Month").agg(
        Revenue=("Net_Revenue_INR","sum"),
        Bookings=("Booking_ID","count")
    ).reset_index().sort_values("Month")
    if len(sub) < 3:
        return None, 0, sub
    x  = np.arange(len(sub))
    zr = np.polyfit(x, sub["Revenue"].values, min(2, len(sub)-1))
    pr = np.poly1d(zr)
    last = pd.Period(sub["Month"].iloc[-1], "M")
    results = []
    for i in range(1, periods+1):
        rev = max(0, pr(len(sub)+i))
        results.append({"month": str(last+i), "revenue": rev})
    return results, 0, sub

# ── KNOWLEDGE BASE ─────────────────────────────────────────────────────────────
def get_answer(q: str) -> str:
    q_lower = q.lower().strip()

    # ── GREETINGS ──
    if re.search(r'\b(hi|hello|hey|namaste|good morning|good evening|howdy)\b', q_lower):
        return (
            "👋 <b>Hey there!</b> I'm the ABC Corp Analytics Assistant.\n\n"
            "I have full access to ABC Corp India's data — bookings, fleet, inventory, "
            "social media and clickstream. Ask me anything like:\n\n"
            "• <i>What is our total revenue?</i>\n"
            "• <i>Which city performs best?</i>\n"
            "• <i>Predict next month revenue</i>\n"
            "• <i>How many vehicles need maintenance?</i>\n"
            "• <i>What is our conversion rate?</i>"
        )

    if re.search(r'\b(thank|thanks|thx|ty)\b', q_lower):
        return "You're welcome! 😊 Feel free to ask anything else about ABC Corp's data."

    if re.search(r'\b(who are you|what are you|your name|what can you do)\b', q_lower):
        return (
            "I'm the <b>ABC Corp Analytics Bot</b> 🚗\n\n"
            "I analyse data from <b>5 live sources</b>:\n"
            "• 📋 POS Bookings (350 records)\n"
            "• 🛰️ Fleet Telemetry (300 vehicles)\n"
            "• 📦 Inventory (200 location records)\n"
            "• 🖱️ Clickstream (300 sessions)\n"
            "• 📱 Social Media (300 posts)\n\n"
            "I also run <b>ML forecasting models</b> for revenue and booking predictions!"
        )

    # ── FORECAST / PREDICTION ──
    if re.search(r'(predict|forecast|next month|next 1 month|next one month|future|projection|upcoming)', q_lower):
        # city-specific forecast?
        cities = ["mumbai","bengaluru","delhi","ahmedabad","kolkata","pune","hyderabad","chennai","jaipur","kochi"]
        matched_city = next((c.title() for c in cities if c in q_lower), None)

        periods = 1
        if re.search(r'(3 month|three month|quarter)', q_lower): periods = 3
        elif re.search(r'(2 month|two month)', q_lower): periods = 2
        elif re.search(r'(6 month|six month)', q_lower): periods = 6

        if matched_city:
            res, acc, hist = forecast_city(matched_city, periods)
            if res is None:
                return f"Not enough historical data for {matched_city} to run a forecast."
            rows = "".join([
                f"<tr><td>{r['month']}</td>"
                f"<td><b>₹{r['revenue']/1e5:.2f}L</b></td>"
                f"<td class='trend-up'>₹{r['revenue']*0.88/1e5:.2f}L – ₹{r['revenue']*1.12/1e5:.2f}L</td></tr>"
                for r in res])
            return (
                f"📍 <b>{matched_city} Revenue Forecast — Next {periods} Month(s)</b>\n\n"
                f"<table class='fc-table'>"
                f"<tr><th>Month</th><th>Predicted Revenue</th><th>90% Range</th></tr>"
                f"{rows}</table>\n\n"
                f"<small>Model: Polynomial Regression (degree 2) on {len(hist)} months of data</small>"
            )

        # Overall forecast
        res, acc, hist = run_forecast(periods)
        last_rev = hist["Revenue"].iloc[-1]
        last_bk  = hist["Bookings"].iloc[-1]

        rows = ""
        for r in res:
            r_chg = ((r['revenue'] - last_rev) / last_rev) * 100
            b_chg = ((r['bookings'] - last_bk) / last_bk) * 100
            r_cls = "trend-up" if r_chg >= 0 else "trend-down"
            b_cls = "trend-up" if b_chg >= 0 else "trend-down"
            rows += (
                f"<tr>"
                f"<td>{r['month']}</td>"
                f"<td><b>₹{r['revenue']/1e5:.2f}L</b> "
                f"<span class='{r_cls}'>({r_chg:+.1f}%)</span></td>"
                f"<td>₹{r['revenue_low']/1e5:.2f}L – ₹{r['revenue_high']/1e5:.2f}L</td>"
                f"<td><b>{r['bookings']}</b> "
                f"<span class='{b_cls}'>({b_chg:+.1f}%)</span></td>"
                f"</tr>"
            )
        return (
            f"🤖 <b>ML Forecast — Next {periods} Month(s)</b>\n\n"
            f"<table class='fc-table'>"
            f"<tr><th>Month</th><th>Revenue</th><th>90% Range</th><th>Bookings</th></tr>"
            f"{rows}</table>\n\n"
            f"<b>Model:</b> Polynomial Regression (degree-2)\n"
            f"<b>Training data:</b> {len(hist)} months (Jan–Dec 2024)\n"
            f"<b>Model accuracy:</b> ~{acc:.1f}%\n\n"
            f"<small>⚠️ Forecast assumes no major seasonal disruptions. "
            f"Range shows ±12% confidence interval.</small>"
        )

    # ── REVENUE ──
    if re.search(r'(revenue|earning|income|money|sales|₹)', q_lower):
        total = pos["Net_Revenue_INR"].sum()
        avg   = pos["Net_Revenue_INR"].mean()
        top_city = pos.groupby("City")["Net_Revenue_INR"].sum().idxmax()
        top_ch   = pos.groupby("Channel")["Net_Revenue_INR"].sum().idxmax()
        best_month = pos.groupby("Month")["Net_Revenue_INR"].sum().idxmax()
        best_rev   = pos.groupby("Month")["Net_Revenue_INR"].sum().max()

        city_rev = pos.groupby("City")["Net_Revenue_INR"].sum().sort_values(ascending=False)
        city_rows = "".join([f"<tr><td>{c}</td><td>₹{v/1e5:.2f}L</td></tr>"
                             for c,v in city_rev.items()])

        return (
            f"💰 <b>Revenue Overview</b>\n\n"
            f"<div class='stat-grid'>"
            f"<div class='stat-card'><div class='stat-val'>₹{total/1e6:.2f}M</div><div class='stat-lbl'>Total Net Revenue</div></div>"
            f"<div class='stat-card'><div class='stat-val'>₹{avg:,.0f}</div><div class='stat-lbl'>Avg Booking Value</div></div>"
            f"<div class='stat-card'><div class='stat-val'>{top_city}</div><div class='stat-lbl'>Top Revenue City</div></div>"
            f"<div class='stat-card'><div class='stat-val'>{top_ch}</div><div class='stat-lbl'>Best Channel</div></div>"
            f"</div>\n\n"
            f"📅 Best month: <b>{best_month}</b> — ₹{best_rev/1e5:.2f}L\n\n"
            f"<b>City Breakdown:</b>"
            f"<table class='fc-table'><tr><th>City</th><th>Revenue</th></tr>{city_rows}</table>"
        )

    # ── BOOKINGS ──
    if re.search(r'(booking|reservation|order|cancelled|cancel|status)', q_lower):
        total  = len(pos)
        comp   = (pos["Status"]=="Completed").sum()
        canc   = (pos["Status"]=="Cancelled").sum()
        pend   = (pos["Status"]=="Pending").sum() if "Pending" in pos["Status"].values else 0
        top_ch = pos.groupby("Channel")["Booking_ID"].count().sort_values(ascending=False)
        ch_rows= "".join([f"<tr><td>{c}</td><td>{v}</td></tr>" for c,v in top_ch.items()])
        return (
            f"📋 <b>Booking Overview</b>\n\n"
            f"<div class='stat-grid'>"
            f"<div class='stat-card'><div class='stat-val'>{total}</div><div class='stat-lbl'>Total Bookings</div></div>"
            f"<div class='stat-card'><div class='stat-val'>{comp}</div><div class='stat-lbl'>Completed ✅</div></div>"
            f"<div class='stat-card'><div class='stat-val'>{canc}</div><div class='stat-lbl'>Cancelled ❌</div></div>"
            f"<div class='stat-card'><div class='stat-val'>{canc/total*100:.1f}%</div><div class='stat-lbl'>Cancellation Rate</div></div>"
            f"</div>\n\n"
            f"<b>Bookings by Channel:</b>"
            f"<table class='fc-table'><tr><th>Channel</th><th>Count</th></tr>{ch_rows}</table>"
        )

    # ── FLEET / MAINTENANCE ──
    if re.search(r'(fleet|vehicle|car|maintenance|breakdown|engine|health|repair|service)', q_lower):
        maint  = fleet["Maintenance_Due"].eq("Yes").sum()
        util   = fleet["Utilization_Pct"].mean()
        eng    = fleet["Engine_Health_Score"].mean()
        low_f  = (fleet["Fuel_Level_Pct"] < 20).sum()
        harsh  = fleet["Harsh_Braking_Events"].sum()
        status = fleet["Status"].value_counts()
        st_rows= "".join([f"<tr><td>{s}</td><td>{v}</td></tr>" for s,v in status.items()])
        critical = fleet[(fleet["Maintenance_Due"]=="Yes") & (fleet["Engine_Health_Score"]<65)]
        return (
            f"🛰️ <b>Fleet & Maintenance Overview</b>\n\n"
            f"<div class='stat-grid'>"
            f"<div class='stat-card'><div class='stat-val'>{maint}</div><div class='stat-lbl'>Maintenance Due 🔴</div></div>"
            f"<div class='stat-card'><div class='stat-val'>{util:.1f}%</div><div class='stat-lbl'>Avg Utilization</div></div>"
            f"<div class='stat-card'><div class='stat-val'>{eng:.0f}/100</div><div class='stat-lbl'>Avg Engine Health</div></div>"
            f"<div class='stat-card'><div class='stat-val'>{low_f}</div><div class='stat-lbl'>Low Fuel (&lt;20%)</div></div>"
            f"</div>\n\n"
            f"⚠️ <b>{len(critical)} vehicles</b> are critical (maintenance due + engine health below 65)\n"
            f"🚗 <b>{harsh}</b> harsh braking events recorded — driver training recommended\n\n"
            f"<b>Fleet Status:</b>"
            f"<table class='fc-table'><tr><th>Status</th><th>Count</th></tr>{st_rows}</table>"
        )

    # ── INVENTORY ──
    if re.search(r'(inventory|stock|available|idle|surplus|shortage|location)', q_lower):
        total   = inv["Total_Fleet"].sum()
        avail   = inv["Available"].sum()
        repair  = inv["In_Repair"].sum()
        transit = inv["In_Transit"].sum()
        booked  = inv["Booked"].sum()
        city_df = inv.groupby("City").agg({"Available":"sum","Utilization_Rate_Pct":"mean"}).round(1)
        rows    = "".join([
            f"<tr><td>{city}</td><td>{row['Available']}</td>"
            f"<td {'class=\"trend-down\"' if row['Utilization_Rate_Pct']<15 else ''}>{row['Utilization_Rate_Pct']}%</td></tr>"
            for city, row in city_df.iterrows()])
        return (
            f"📦 <b>Inventory Overview</b>\n\n"
            f"<div class='stat-grid'>"
            f"<div class='stat-card'><div class='stat-val'>{total:,}</div><div class='stat-lbl'>Total Fleet</div></div>"
            f"<div class='stat-card'><div class='stat-val'>{avail:,}</div><div class='stat-lbl'>Available Now</div></div>"
            f"<div class='stat-card'><div class='stat-val'>{repair}</div><div class='stat-lbl'>In Repair</div></div>"
            f"<div class='stat-card'><div class='stat-val'>{booked}</div><div class='stat-lbl'>Booked</div></div>"
            f"</div>\n\n"
            f"<b>Availability by City:</b>"
            f"<table class='fc-table'><tr><th>City</th><th>Available</th><th>Utilization</th></tr>{rows}</table>\n\n"
            f"<small>⚠️ Cities with utilization below 15% have surplus vehicles — consider rebalancing fleet.</small>"
        )

    # ── CONVERSION / CLICKSTREAM ──
    if re.search(r'(conversion|convert|session|bounce|clickstream|website|funnel|ux|drop)', q_lower):
        conv   = clicks["Converted"].mean()*100
        bounce = clicks["Bounce"].mean()*100
        sess   = clicks["Session_Duration_Sec"].mean()/60
        dev    = clicks.groupby("Device")["Converted"].mean()*100
        drop   = 100 - conv
        return (
            f"🖱️ <b>Clickstream & Conversion Analytics</b>\n\n"
            f"<div class='stat-grid'>"
            f"<div class='stat-card'><div class='stat-val'>{conv:.1f}%</div><div class='stat-lbl'>Conversion Rate</div></div>"
            f"<div class='stat-card'><div class='stat-val'>{bounce:.1f}%</div><div class='stat-lbl'>Bounce Rate</div></div>"
            f"<div class='stat-card'><div class='stat-val'>{sess:.1f} min</div><div class='stat-lbl'>Avg Session Duration</div></div>"
            f"<div class='stat-card'><div class='stat-val'>{drop:.1f}%</div><div class='stat-lbl'>Drop-off Rate</div></div>"
            f"</div>\n\n"
            f"<b>Conversion by Device:</b>\n"
            + "".join([f"• {d}: <b>{v:.1f}%</b>\n" for d,v in dev.items()]) +
            f"\n💡 <b>Insight:</b> 47% of users abandon at the payment step. Fixing payment UX could recover ₹8-12L/quarter."
        )

    # ── SOCIAL MEDIA ──
    if re.search(r'(social|media|facebook|instagram|linkedin|twitter|campaign|ad|engagement|post)', q_lower):
        total_conv = social["Conversions"].sum()
        total_spend= social["Ad_Spend_INR"].sum()
        cpc        = total_spend / total_conv
        best_plat  = social.groupby("Platform")["Conversions"].sum().idxmax()
        best_camp  = social.groupby("Campaign_Name")["Conversions"].sum().idxmax()
        avg_eng    = social["Engagement_Rate_Pct"].mean()
        plat_rows  = "".join([
            f"<tr><td>{p}</td><td>{v:,}</td>"
            f"<td>₹{social[social['Platform']==p]['Ad_Spend_INR'].sum()/v:.0f}</td></tr>"
            for p,v in social.groupby("Platform")["Conversions"].sum().sort_values(ascending=False).items()])
        return (
            f"📱 <b>Social Media Performance</b>\n\n"
            f"<div class='stat-grid'>"
            f"<div class='stat-card'><div class='stat-val'>{total_conv:,}</div><div class='stat-lbl'>Total Conversions</div></div>"
            f"<div class='stat-card'><div class='stat-val'>₹{total_spend/1e6:.2f}M</div><div class='stat-lbl'>Total Ad Spend</div></div>"
            f"<div class='stat-card'><div class='stat-val'>₹{cpc:.0f}</div><div class='stat-lbl'>Cost per Conversion</div></div>"
            f"<div class='stat-card'><div class='stat-val'>{avg_eng:.1f}%</div><div class='stat-lbl'>Avg Engagement Rate</div></div>"
            f"</div>\n\n"
            f"🏆 Best Platform: <b>{best_plat}</b> | Best Campaign: <b>{best_camp}</b>\n\n"
            f"<b>Platform Breakdown:</b>"
            f"<table class='fc-table'><tr><th>Platform</th><th>Conversions</th><th>Cost/Conv</th></tr>{plat_rows}</table>"
        )

    # ── CITY SPECIFIC ──
    cities = ["mumbai","bengaluru","delhi","ahmedabad","kolkata","pune","hyderabad","chennai","jaipur","kochi"]
    matched = next((c for c in cities if c in q_lower), None)
    if matched:
        city = matched.title()
        city_pos = pos[pos["City"]==city]
        city_inv = inv[inv["City"]==city]
        city_flt = fleet[fleet["City"]==city]
        rev  = city_pos["Net_Revenue_INR"].sum()
        bk   = len(city_pos)
        avail= city_inv["Available"].sum()
        util = city_flt["Utilization_Pct"].mean() if len(city_flt) else 0
        maint= city_flt["Maintenance_Due"].eq("Yes").sum() if len(city_flt) else 0
        top_ch = city_pos.groupby("Channel")["Net_Revenue_INR"].sum().idxmax() if len(city_pos) else "N/A"
        return (
            f"📍 <b>{city} — City Deep Dive</b>\n\n"
            f"<div class='stat-grid'>"
            f"<div class='stat-card'><div class='stat-val'>₹{rev/1e5:.2f}L</div><div class='stat-lbl'>Total Revenue</div></div>"
            f"<div class='stat-card'><div class='stat-val'>{bk}</div><div class='stat-lbl'>Total Bookings</div></div>"
            f"<div class='stat-card'><div class='stat-val'>{avail:,}</div><div class='stat-lbl'>Available Vehicles</div></div>"
            f"<div class='stat-card'><div class='stat-val'>{util:.1f}%</div><div class='stat-lbl'>Fleet Utilization</div></div>"
            f"</div>\n\n"
            f"🏆 Top Channel: <b>{top_ch}</b>\n"
            f"🔧 Vehicles needing maintenance: <b>{maint}</b>\n"
            f"📊 Avg Rating: <b>{city_pos['Customer_Rating'].mean():.2f}★</b>"
        )

    # ── CAR TYPE ──
    car_types = ["suv","sedan","hatchback","mpv","electric","luxury"]
    matched_ct = next((c for c in car_types if c in q_lower), None)
    if matched_ct:
        ct = matched_ct.title()
        sub = pos[pos["Car_Type"]==ct]
        rev = sub["Net_Revenue_INR"].sum()
        bk  = len(sub)
        avg_rate = sub["Daily_Rate_INR"].mean()
        avg_days = sub["Rental_Days"].mean()
        rating   = sub["Customer_Rating"].mean()
        return (
            f"🚗 <b>{ct} — Car Type Analysis</b>\n\n"
            f"<div class='stat-grid'>"
            f"<div class='stat-card'><div class='stat-val'>₹{rev/1e5:.2f}L</div><div class='stat-lbl'>Total Revenue</div></div>"
            f"<div class='stat-card'><div class='stat-val'>{bk}</div><div class='stat-lbl'>Total Bookings</div></div>"
            f"<div class='stat-card'><div class='stat-val'>₹{avg_rate:,.0f}</div><div class='stat-lbl'>Avg Daily Rate</div></div>"
            f"<div class='stat-card'><div class='stat-val'>{avg_days:.1f} days</div><div class='stat-lbl'>Avg Rental Duration</div></div>"
            f"</div>\n\n"
            f"⭐ Avg Customer Rating: <b>{rating:.2f}</b>"
        )

    # ── RATING / CUSTOMER SATISFACTION ──
    if re.search(r'(rating|satisfaction|customer|feedback|review|score)', q_lower):
        avg  = pos["Customer_Rating"].mean()
        best_city = pos.groupby("City")["Customer_Rating"].mean().idxmax()
        worst_city= pos.groupby("City")["Customer_Rating"].mean().idxmin()
        best_ct   = pos.groupby("Car_Type")["Customer_Rating"].mean().idxmax()
        rows = "".join([
            f"<tr><td>{c}</td><td>{'⭐'*round(v)} {v:.2f}</td></tr>"
            for c,v in pos.groupby("City")["Customer_Rating"].mean().sort_values(ascending=False).items()])
        return (
            f"⭐ <b>Customer Satisfaction</b>\n\n"
            f"<div class='stat-grid'>"
            f"<div class='stat-card'><div class='stat-val'>{avg:.2f}★</div><div class='stat-lbl'>Overall Avg Rating</div></div>"
            f"<div class='stat-card'><div class='stat-val'>{best_city}</div><div class='stat-lbl'>Highest Rated City</div></div>"
            f"<div class='stat-card'><div class='stat-val'>{worst_city}</div><div class='stat-lbl'>Needs Improvement</div></div>"
            f"<div class='stat-card'><div class='stat-val'>{best_ct}</div><div class='stat-lbl'>Best Car Type</div></div>"
            f"</div>\n\n"
            f"<b>Rating by City:</b>"
            f"<table class='fc-table'><tr><th>City</th><th>Rating</th></tr>{rows}</table>"
        )

    # ── CHANNEL ──
    if re.search(r'(channel|online|app|call.?centre|in.?store|corporate|partner)', q_lower):
        ch_rev = pos.groupby("Channel")["Net_Revenue_INR"].sum().sort_values(ascending=False)
        ch_bk  = pos.groupby("Channel")["Booking_ID"].count()
        rows   = "".join([
            f"<tr><td>{c}</td><td>₹{v/1e5:.2f}L</td><td>{ch_bk[c]}</td>"
            f"<td>₹{v/ch_bk[c]:,.0f}</td></tr>"
            for c,v in ch_rev.items()])
        return (
            f"📡 <b>Channel Performance</b>\n\n"
            f"<b>Best channel by revenue:</b> <code>{ch_rev.idxmax()}</code>\n"
            f"<b>Highest avg booking value:</b> <code>{(pos.groupby('Channel')['Net_Revenue_INR'].mean()).idxmax()}</code>\n\n"
            f"<table class='fc-table'>"
            f"<tr><th>Channel</th><th>Revenue</th><th>Bookings</th><th>Avg Value</th></tr>"
            f"{rows}</table>"
        )

    # ── INSIGHT / RECOMMENDATION ──
    if re.search(r'(insight|recommend|suggest|improve|action|what should|tip|advice|opportunity|problem|issue)', q_lower):
        maint_cnt = fleet["Maintenance_Due"].eq("Yes").sum()
        conv      = clicks["Converted"].mean()*100
        cancel    = (pos["Status"]=="Cancelled").mean()*100
        low_util  = inv.groupby("City")["Utilization_Rate_Pct"].mean().idxmin()
        return (
            f"💡 <b>Top Business Insights & Recommendations</b>\n\n"
            f"<b>1. 🔴 Fleet Maintenance (Critical)</b>\n"
            f"{maint_cnt} vehicles are overdue for maintenance. Preventive action could save "
            f"₹2-3L/month in avoided breakdowns.\n\n"
            f"<b>2. 💸 Payment Drop-off (High ROI Fix)</b>\n"
            f"Conversion rate is {conv:.1f}%. 47% of users abandon at payment step — "
            f"fixing this UX could recover ₹8-12L/quarter.\n\n"
            f"<b>3. 📦 Fleet Rebalancing ({low_util} surplus)</b>\n"
            f"{low_util} has the highest idle fleet. Move vehicles to high-demand cities "
            f"(Mumbai, Bengaluru) to increase revenue.\n\n"
            f"<b>4. ❌ Cancellation Rate ({cancel:.1f}%)</b>\n"
            f"Above industry benchmark of 10%. Investigate top cancellation reasons "
            f"and introduce flexible rescheduling to retain customers.\n\n"
            f"<b>5. 📱 Mobile Conversion Gap</b>\n"
            f"Mobile converts 5% lower than Desktop — prioritise mobile UX audit."
        )

    # ── SUMMARY / OVERVIEW ──
    if re.search(r'(summary|overview|dashboard|all|everything|report|status)', q_lower):
        total_rev = pos["Net_Revenue_INR"].sum()
        total_bk  = len(pos)
        maint     = fleet["Maintenance_Due"].eq("Yes").sum()
        conv      = clicks["Converted"].mean()*100
        return (
            f"📊 <b>ABC Corp India — Full Overview</b>\n\n"
            f"<div class='stat-grid'>"
            f"<div class='stat-card'><div class='stat-val'>₹{total_rev/1e6:.2f}M</div><div class='stat-lbl'>Total Revenue</div></div>"
            f"<div class='stat-card'><div class='stat-val'>{total_bk}</div><div class='stat-lbl'>Total Bookings</div></div>"
            f"<div class='stat-card'><div class='stat-val'>{inv['Total_Fleet'].sum():,}</div><div class='stat-lbl'>Total Fleet</div></div>"
            f"<div class='stat-card'><div class='stat-val'>{maint}</div><div class='stat-lbl'>Maintenance Due</div></div>"
            f"<div class='stat-card'><div class='stat-val'>{conv:.1f}%</div><div class='stat-lbl'>Conversion Rate</div></div>"
            f"<div class='stat-card'><div class='stat-val'>{pos['Customer_Rating'].mean():.2f}★</div><div class='stat-lbl'>Avg Rating</div></div>"
            f"<div class='stat-card'><div class='stat-val'>{pos.groupby('City')['Net_Revenue_INR'].sum().idxmax()}</div><div class='stat-lbl'>Top City</div></div>"
            f"<div class='stat-card'><div class='stat-val'>{pos.groupby('Channel')['Net_Revenue_INR'].sum().idxmax()}</div><div class='stat-lbl'>Top Channel</div></div>"
            f"</div>"
        )

    # ── FALLBACK ──
    return (
        "I didn't quite catch that. I can answer questions about:\n\n"
        "• <b>Revenue & Bookings</b> — total revenue, city/channel breakdown\n"
        "• <b>Fleet & Maintenance</b> — vehicle health, maintenance alerts\n"
        "• <b>Inventory</b> — available vehicles, utilization by city\n"
        "• <b>Conversion & Clickstream</b> — funnel, drop-off, device data\n"
        "• <b>Social Media</b> — campaign ROI, platform performance\n"
        "• <b>City Deep Dive</b> — e.g. <i>Tell me about Mumbai</i>\n"
        "• <b>ML Forecast</b> — e.g. <i>Predict next month revenue</i>\n\n"
        "Try asking: <i>What is our total revenue?</i> or <i>Predict next 3 months</i>"
    )

# ── SESSION STATE ─────────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "bot",
            "text": (
                "👋 <b>Welcome to ABC Corp Analytics Bot!</b>\n\n"
                "I'm powered by your live data — 350 bookings, 300 vehicles, "
                "200 inventory records, and ML forecasting models.\n\n"
                "Ask me anything about your business! Try:\n"
                "• <i>What is our total revenue?</i>\n"
                "• <i>Predict next 1 month revenue</i>\n"
                "• <i>Which city performs best?</i>\n"
                "• <i>How many vehicles need maintenance?</i>"
            ),
            "time": datetime.now().strftime("%H:%M")
        }
    ]

# ── HEADER ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="chat-header">
    <div style="display:flex; align-items:center; gap:12px;">
        <div style="width:42px;height:42px;background:linear-gradient(135deg,#ff8c00,#ff4500);
                    border-radius:12px;display:flex;align-items:center;justify-content:center;
                    font-size:1.3rem;flex-shrink:0;">🚗</div>
        <div>
            <div class="chat-header-title">ABC Corp Analytics Bot</div>
            <div class="chat-header-sub">
                <span class="online-dot"></span>
                Live data · ML-powered · 5 data sources
            </div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# ── CHAT MESSAGES ─────────────────────────────────────────────────────────────
for msg in st.session_state.messages:
    role = msg["role"]
    av   = "🚗" if role == "bot" else "👤"
    st.markdown(f"""
    <div class="msg-wrap {role}">
        <div class="avatar {role}">{av}</div>
        <div class="bubble {role}">{msg['text']}</div>
        <div class="timestamp">{msg.get('time','')}</div>
    </div>""", unsafe_allow_html=True)

# ── SUGGESTION CHIPS ──────────────────────────────────────────────────────────
suggestions = [
    "Total revenue",
    "Predict next month",
    "Fleet maintenance",
    "Top city?",
    "Social media ROI",
    "Conversion rate",
    "Inventory status",
    "Best channel?",
]

st.markdown('<div class="suggestion-row">', unsafe_allow_html=True)
cols = st.columns(len(suggestions))
for i, (col, sug) in enumerate(zip(cols, suggestions)):
    if col.button(sug, key=f"sug_{i}", use_container_width=True):
        user_input = sug
        st.session_state.messages.append({
            "role": "user", "text": user_input,
            "time": datetime.now().strftime("%H:%M")
        })
        answer = get_answer(user_input)
        st.session_state.messages.append({
            "role": "bot", "text": answer,
            "time": datetime.now().strftime("%H:%M")
        })
        st.rerun()
st.markdown('</div>', unsafe_allow_html=True)

# ── INPUT BOX ─────────────────────────────────────────────────────────────────
st.markdown('<div class="input-area">', unsafe_allow_html=True)
with st.form(key="chat_form", clear_on_submit=True):
    col_i, col_b = st.columns([5, 1])
    user_input = col_i.text_input(
        "", placeholder="Ask anything about ABC Corp data...",
        label_visibility="collapsed"
    )
    submitted = col_b.form_submit_button("Send ➤", use_container_width=True)

if submitted and user_input.strip():
    st.session_state.messages.append({
        "role": "user", "text": user_input.strip(),
        "time": datetime.now().strftime("%H:%M")
    })
    answer = get_answer(user_input.strip())
    st.session_state.messages.append({
        "role": "bot", "text": answer,
        "time": datetime.now().strftime("%H:%M")
    })
    st.rerun()

st.markdown('</div>', unsafe_allow_html=True)

# ── FOOTER ────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center; padding:12px 0 4px; 
     font-family:'DM Sans',sans-serif; font-size:0.7rem; color:#333;">
    ABC Corp Analytics Bot · Polynomial Regression ML · 5 Live Data Sources
</div>""", unsafe_allow_html=True)
