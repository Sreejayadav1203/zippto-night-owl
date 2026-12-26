import os
import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Zippto Night Owl", layout="wide")
BANDS = ["00-02", "02-04", "06-12", "12-18", "18-22", "22-24"]

@st.cache_data
def load():
    d = pd.read_parquet(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "orders.parquet"))
    h = d.hr.astype(int)
    d["period"] = np.where(h < 4, "Night", "Day")
    d["band"] = np.select([h < 2, h < 4, h < 12, h < 18, h < 22], BANDS[:5], BANDS[5])
    rider = np.select([h < 4, (h < 6) | (h >= 22)], [58, 42], 34)
    per_night = d.groupby(["store", "day", "period"])["cust"].transform("size")
    store_cost = np.where(h < 4, 2300 / per_night, 0)
    d["cm"] = 0.22 * (d.gmv - d.discount) + d.fee - rider - 7 - store_cost
    d["net"] = d.gmv - d.refunded
    d["grp"] = d.grp.map({"control": "Control", "free_delivery": "Free delivery"})
    return d

def metrics(x):
    n = len(x)
    if n == 0:
        return dict(Orders=0)
    counts = x.groupby("cust").size()
    return {"Orders": n, "GMV": x.gmv.sum(), "Net GMV": x.net.sum(), "AOV": x.gmv.mean(),
            "Margin / order": x.cm.mean(), "Repeat rate %": 100 * (counts > 1).mean(),
            "On-time %": 100 * x.ontime.mean()}

def show(k, v):
    if k == "Orders":
        return f"{v:,.0f}"
    if k in ("GMV", "Net GMV"):
        return f"₹{v:,.0f}"
    if k in ("AOV", "Margin / order"):
        return f"{'-' if v < 0 else ''}₹{abs(v):,.2f}"
    return f"{v:.2f}%"

d = load()
st.title("Zippto Night Owl")
st.caption("Delivered orders, 3 Aug to 22 Nov 2026. Night delivery launched in week 9 (28 Sep). Night = 00:00-04:00 IST.")

s = st.sidebar
s.header("Filters")
weeks = s.slider("Weeks", 1, 16, (9, 16))
city = s.multiselect("City", sorted(d.city.unique()))
period = s.selectbox("Night / day", ["Both", "Night", "Day"])
band = s.multiselect("Hour band", BANDS)
grp = s.selectbox("Experiment group", ["Both", "Control", "Free delivery"])

mask = d.week.between(*weeks)
if city: mask &= d.city.isin(city)
if band: mask &= d.band.isin(band)
if grp != "Both": mask &= d.grp == grp
trend = d[mask]  # night/day filter not applied, so the chart can compare them
f = trend if period == "Both" else trend[trend.period == period]
if f.empty:
    st.warning("No orders match these filters.")
    st.stop()

m = metrics(f)
for row in (list(m)[:4], list(m)[4:]):
    for col, k in zip(st.columns(4), row):
        col.metric(k, show(k, m[k]))

st.subheader("Weekly trend")
pick = st.selectbox("Metric", list(m))
w = pd.DataFrame([{"Week": int(wk), "Period": p, pick: metrics(g)[pick]} for (wk, p), g in trend.groupby(["week", "period"])])
st.altair_chart(alt.Chart(w).mark_line(point=True).encode(
    x=alt.X("Week:O"), y=alt.Y(f"{pick}:Q"), color="Period:N", tooltip=["Week", "Period", pick]), width="stretch")

st.subheader("Drill-down")
st.caption("Pick a value at each level to go deeper.")
levels = [("City", "city"), ("Store", "store"), ("Week", "week"), ("Hour band", "band")]
x, path = f, []
for i, (label, col) in enumerate(levels):
    table = pd.DataFrame([{label: k, **metrics(g)} for k, g in x.groupby(col)])
    st.markdown("**By " + label.lower() + (" in " + " > ".join(path) if path else "") + "**")
    st.dataframe(table.style.format({k: (lambda v, k=k: show(k, v)) for k in m}), hide_index=True, width="stretch")
    if i == len(levels) - 1:
        break
    chosen = st.selectbox(f"Drill into a {label.lower()}", ["(none)"] + [str(v) for v in table[label]], key="drill_" + col)
    if chosen == "(none)":
        break
    x = x[x[col].astype(str) == chosen]
    path.append(chosen)

st.caption("Margin per order = 22% of (GMV - discount) + delivery fee - rider - ₹7 packaging - night store cost "
           "(₹2,300 per store-night, split over that night's orders). Refunds are not deducted from margin. "
           "Repeat rate = customers with 2+ orders out of those with 1+, within the filters.")
