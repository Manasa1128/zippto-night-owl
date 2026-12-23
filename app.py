"""Interactive Streamlit dashboard for the generated Zippto analysis."""
import json
from pathlib import Path
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Zippto Night Owl", page_icon="🌙", layout="wide")
st.title("🌙 Zippto Night Owl")
st.caption("Are late-night orders making or losing money? · Cleaned delivered orders · IST")
result_file = Path(__file__).with_name("results.json")
if not result_file.exists():
    st.error("Run `python analyze.py` from the project folder to calculate the dataset metrics.")
    st.stop()
r = json.loads(result_file.read_text(encoding="utf-8"))

city_rows = r["2_net_gmv_by_city_since_launch_ranked"]
city_names = [x["city"] for x in city_rows]
selected = st.multiselect("City filter", city_names, default=city_names)
filtered = [x for x in city_rows if x["city"] in selected]

c1,c2,c3,c4 = st.columns(4)
c1.metric("Delivered orders · 16 weeks", f"{r['1_delivered_clean_all_weeks']:,}")
c2.metric("Night order share", f"{r['3_night_order_share_pct']:.2f}%")
c3.metric("Night contribution / order", f"₹{r['6_contribution_margin_per_order_inr']['night']:.2f}")
c4.metric("Day contribution / order", f"₹{r['6_contribution_margin_per_order_inr']['day']:.2f}")

left,right=st.columns(2)
with left:
    st.subheader("Net GMV by city since launch")
    st.bar_chart(pd.DataFrame(filtered).set_index("city")["net_gmv_inr"], y_label="INR")
with right:
    st.subheader("Night vs day")
    comp=pd.DataFrame({"Night":[r["4_average_gmv_inr"]["night"],r["5_on_time_pct"]["night"],r["6_contribution_margin_per_order_inr"]["night"],r["9_refund_rate_pct"]["night"]],
                       "Day":[r["4_average_gmv_inr"]["day"],r["5_on_time_pct"]["day"],r["6_contribution_margin_per_order_inr"]["day"],r["9_refund_rate_pct"]["day"]]},
                      index=["Average GMV · ₹","On-time · %","Contribution/order · ₹","Refund rate · %"])
    st.dataframe(comp, use_container_width=True)
st.subheader("Answers and experiment")
st.write(f"Night repeat rate: **{r['8_night_repeat_rate_pct']:.2f}%** · Most negative night city: **{r['7_most_negative_night_city']}**")
st.write(f"Free delivery: **{r['12_experiment']['free_delivery_orders_per_user']:.4f}** night orders per assigned user · Control: **{r['12_experiment']['control_orders_per_user']:.4f}** · Lift: **{r['12_experiment']['lift_pct']:.2f}%**")
st.dataframe(pd.DataFrame(city_rows).assign(net_gmv_inr=lambda x:x.net_gmv_inr.map(lambda v:f"₹{v:,.2f}")), hide_index=True, use_container_width=True)
st.caption(f"Cost treatment: ₹{r['6_contribution_margin_per_order_inr']['night_store_cost_total_inr']:,.0f} across {r['6_contribution_margin_per_order_inr']['night_store_nights']} night-enabled store-nights, including nights with no orders.")
