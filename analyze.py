"""Dependency-free, reproducible Zippto Night Owl analysis."""
# Q1 cleaned delivered count; Q2 city net GMV; Q3 night share; Q4 AOV;
# Q5 on-time rate; Q6 contribution margin; Q7 city night margin; Q8 repeat;
# Q9 refund rate; Q10 duplicate rows; Q11 UTC-stamped raw rows;
# Q12 assigned-user experiment rate and lift.
import csv, datetime as dt, json, collections, pathlib

ROOT = pathlib.Path(__file__).resolve().parent
DATA = ROOT / "data"
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
LAUNCH = dt.datetime(2026, 9, 28, tzinfo=IST)

def read_csv(name):
    with (DATA / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def timestamp(value):
    value = value.strip()
    parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    return parsed.astimezone(IST) if parsed.tzinfo else parsed.replace(tzinfo=IST)

def city_name(value):
    key = " ".join(value.lower().split())
    return {"blr":"Bengaluru", "bangalore":"Bengaluru", "bengaluru":"Bengaluru",
            "hyd":"Hyderabad", "hyderabad":"Hyderabad", "bombay":"Mumbai", "mumbai":"Mumbai",
            "gurgaon":"Gurugram", "gurugram":"Gurugram"}[key]

def mean(xs): return sum(xs) / len(xs) if xs else 0.0
def pct(a, b): return 100 * a / b if b else 0.0

raw = read_csv("orders.csv")
by_id = collections.defaultdict(list)
for row in raw: by_id[row["order_id"]].append(row)
# Duplicated exports may contain both the local app copy and UTC legacy copy.
# Prefer app, then retain first input row for any remaining tie.
clean = [sorted(group, key=lambda r: (r["source_system"] != "app"))[0] for group in by_id.values()]
duplicate_rows_removed = len(raw) - len(clean)
utc_raw_rows = sum(r["created_at"].strip().endswith("Z") for r in raw)
refunds = collections.defaultdict(float)
for r in clean:
    if r["status"] == "REFUNDED":
        oid = r["order_id"][:-2] if r["order_id"].endswith("-R") else r["order_id"]
        refunds[oid] += abs(float(r["gmv"]))

orders = []
for r in clean:
    if r["status"] != "DELIVERED" or r["is_test"].lower() == "true": continue
    t = timestamp(r["created_at"])
    orders.append({"id":r["order_id"], "customer":r["customer_id"], "store":r["store_id"],
        "city":city_name(r["city"]), "time":t, "night":t.hour < 4,
        "gmv":float(r["gmv"]), "discount":float(r["discount"] or 0),
        "fee":float(r["delivery_fee"] or 0), "promised":float(r["promised_minutes"] or 0),
        "delivered":float(r["delivered_minutes"] or 0), "refund":refunds[r["order_id"]]})
since = [o for o in orders if o["time"] >= LAUNCH]
night = [o for o in since if o["night"]]
day = [o for o in since if not o["night"]]
costs = json.loads((DATA / "cost_sheet.json").read_text(encoding="utf-8-sig"))
rider_cost = {int(r["hour"]):float(r["rider_cost_per_order"]) for r in read_csv("cost_rider_by_hour.csv")}
stores = read_csv("stores.csv")
store_city = {r["store_id"]:city_name(r["city"]) for r in stores}
night_stores = {r["store_id"] for r in stores if r["night_enabled"].lower() == "true"}
last_day = max(o["time"].date() for o in since)
num_nights = (last_day - LAUNCH.date()).days + 1
night_store_cost_total = len(night_stores) * num_nights * float(costs["night_store_cost_per_store_per_night_inr"])

def base_margin(o):
    goods = (o["gmv"] - o["discount"]) * costs["gross_margin_on_goods"]
    return goods + o["fee"] - rider_cost[o["time"].hour] - costs["packaging_cost_per_order"]
def day_margin(o):
    return base_margin(o)

city_gmv = collections.defaultdict(float)
for o in since: city_gmv[o["city"]] += o["gmv"] - o["refund"]
city_night = {}
for c in sorted({o["city"] for o in night}):
    xs=[o for o in night if o["city"]==c]
    city_store_count=sum(store_city.get(s)==c for s in night_stores)
    city_cost=city_store_count*num_nights*costs["night_store_cost_per_store_per_night_inr"]
    city_night[c]=(sum(base_margin(o) for o in xs)-city_cost)/len(xs)
night_contribution=(sum(base_margin(o) for o in night)-night_store_cost_total)/len(night)
customers = collections.Counter(o["customer"] for o in night)
assign = {r["customer_id"]:r["experiment_group"] for r in read_csv("experiment_assignment.csv")}
group_users=collections.Counter(assign.values()); group_orders=collections.Counter()
for o in night:
    if o["customer"] in assign: group_orders[assign[o["customer"]]] += 1
free=group_orders["free_delivery"]/group_users["free_delivery"]
control=group_orders["control"]/group_users["control"]

results = {
 "1_delivered_clean_all_weeks":len(orders),
 "2_net_gmv_by_city_since_launch_ranked":[{"city":c,"net_gmv_inr":round(v,2)} for c,v in sorted(city_gmv.items(),key=lambda x:-x[1])],
 "3_night_order_share_pct":round(pct(len(night),len(since)),2),
 "4_average_gmv_inr":{"night":round(mean([o["gmv"] for o in night]),2),"day":round(mean([o["gmv"] for o in day]),2)},
 "5_on_time_pct":{"night":round(pct(sum(o["delivered"]<=o["promised"] for o in night),len(night)),2),"day":round(pct(sum(o["delivered"]<=o["promised"] for o in day),len(day)),2)},
 "6_contribution_margin_per_order_inr":{"night":round(night_contribution,2),"day":round(mean([day_margin(o) for o in day]),2),"night_store_cost_total_inr":round(night_store_cost_total,2),"night_store_nights":len(night_stores)*num_nights},
 "7_most_negative_night_city":min(city_night,key=city_night.get),
 "7_city_night_margin_per_order_inr":{c:round(v,2) for c,v in sorted(city_night.items(),key=lambda x:x[1])},
 "8_night_repeat_rate_pct":round(pct(sum(n>=2 for n in customers.values()),len(customers)),2),
 "9_refund_rate_pct":{"night":round(pct(sum(o["refund"] for o in night),sum(o["gmv"] for o in night)),2),"day":round(pct(sum(o["refund"] for o in day),sum(o["gmv"] for o in day)),2)},
 "10_duplicate_order_rows_removed":duplicate_rows_removed,
 "11_raw_utc_timestamp_rows":utc_raw_rows,
 "12_experiment":{"free_delivery_users":group_users["free_delivery"],"control_users":group_users["control"],"free_delivery_night_orders":group_orders["free_delivery"],"control_night_orders":group_orders["control"],"free_delivery_orders_per_user":round(free,4),"control_orders_per_user":round(control,4),"lift_pct":round(pct(free-control,control),2)},
 "audit":{"raw_rows":len(raw),"clean_rows":len(clean),"delivered_clean":len(orders),"since_launch_delivered":len(since),"night_since_launch":len(night),"day_since_launch":len(day),"refund_rows":sum(r["status"]=="REFUNDED" for r in clean),"refunds_matched_delivered":sum(o["refund"]>0 for o in orders),"launch_dates_covered":num_nights,"night_enabled_stores":len(night_stores)}
}
(ROOT/"results.json").write_text(json.dumps(results,indent=2),encoding="utf-8")
print(json.dumps(results,indent=2))
