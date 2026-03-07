"""
This module takes the 2018 mdt data and turns it into a trip_linked.csv file
"""

import pandas as pd
import numpy as np
from pathlib import Path
import os
import logging
import translation

logging.basicConfig(
    format="%(asctime)s %(levelname)s %(message)s",
    datefmt="%H:%M:%S",
    level=logging.INFO,
)

logging.info("Processing 2018 data")

# helpful shorthands/consts for readability
project_dir_path = Path(__file__).parent.parent

# inputs
base_dir = Path("input_data/mdt_2018")
place_csv = os.path.join(base_dir, "place.csv")
person_csv_path = os.path.join(base_dir, "person.csv")
household_csv_path = os.path.join(base_dir, "household.csv")
location_csv_path = os.path.join(base_dir, "location.csv")

# inputs
output_path = os.path.join(project_dir_path, "output_data/2018/trip_linked.csv")
# mkdir -p
os.makedirs(os.path.dirname(output_path), exist_ok=True)

# now can read in all relevant csvs from 2018 data into dataframes
place_df = pd.read_csv(place_csv)
person_df = pd.read_csv(person_csv_path)
household_df = pd.read_csv(household_csv_path)
location_df = pd.read_csv(location_csv_path)

logging.debug(f"Succesfully read in dataframes")

# -- now the actual relates/joins/data lassoing --

# first sort by sampno, perno, traveldayno, and placeno
place_df = place_df.sort_values(["sampno", "perno", "traveldayno", "placeno"])


# using shift to create origin fields
group_cols = ["sampno", "perno", "traveldayno"]

place_df["o_locno"] = place_df.groupby(group_cols)["locno"].shift(1)
place_df["o_arrtime"] = place_df.groupby(group_cols)["arrtime"].shift(1)
place_df["o_purpose"] = place_df.groupby(group_cols)["tpurp"].shift(1)

# make a new df of legs (excludes first place because no origin before it)
legs = place_df[place_df["o_locno"].notna()].copy()
logging.debug(f"Total number of legs: {len(legs):,}")

# now construct actual ids using hh_id, sampno, perno, and person_num
legs["hh_id"] = legs["sampno"]
legs["person_num"] = legs["perno"]
# person_id constructed from sampno and perno
legs["person_id"] = legs["sampno"].astype(str) + legs["perno"].astype(str).str.zfill(2)
logging.debug("Created IDs")


# now onto time fields (going to use pd.to_datetime to make sure dates work right)
logging.debug("Doing time")
legs["depart_dt"] = pd.to_datetime(legs["deptime"], errors="coerce")
legs["arrive_dt"] = pd.to_datetime(legs["arrtime"], errors="coerce")
legs["depart_date"] = legs["depart_dt"].dt.date
legs["depart_hour"] = legs["depart_dt"].dt.hour
legs["depart_minute"] = legs["depart_dt"].dt.minute
legs["depart_second"] = legs["depart_dt"].dt.second
legs["arrive_date"] = legs["arrive_dt"].dt.date
legs["arrive_hour"] = legs["arrive_dt"].dt.hour
legs["arrive_minute"] = legs["arrive_dt"].dt.minute
legs["arrive_second"] = legs["arrive_dt"].dt.second
logging.debug("Congrats you finished your sentence")

# distance/duration fields for trip
logging.debug("Doing distance and duration")

legs["distance"] = legs["distance"].where(
    legs["distance"] >= 0, other=np.nan
)  # just get rid of nonsense values
legs["distance_meters"] = legs["distance"] * 1609.344  # convert to meters
# ensure we have a distance_miles column (source 'distance' is in miles in the 2018 data)
legs["distance_miles"] = legs["distance"]
legs["duration_minutes"] = legs["travtime"].where(
    legs["travtime"] >= 0, other=np.nan
)  # again clean up the data
logging.debug("Distance and duration done")

# dwell minutes should just be the actdur column I think?
legs["dwell_mins"] = legs["actdur"].where(legs["actdur"] >= 0, other=np.nan)
logging.debug("Dwell times done")

# calculate flags
logging.debug("Calculating quality flags")

# the 2025 guide says these use modified z-scores within mode groups
# modified z-score = 0.6745 * (x - median(x)) / MAD(x) computed per mode group

# translation of 3-digit codes to mode groups
flag_mode_groups = {
    101: "walk",
    102: "bike",
    103: "bike",
    104: "bike",
    201: "vehicle",
    202: "vehicle",
    203: "vehicle",
    301: "vehicle",
    401: "vehicle",
    501: "bus",
    502: "bus",
    503: "bus",
    504: "bus",
    506: "bus",
    505: "rail",
    701: "vehicle",
    702: "vehicle",
    703: "vehicle",
    704: "vehicle",
    705: "vehicle",
}

# z score cutoffs for each group (speed, distance, and duration)
cutoffs = {
    "walk": (4, 4, 4),
    "bike": (3, 3, 3),
    "vehicle": (3, 4, 4),
    "bus": (3, 3, 3),
    "rail": (3, 3, 3),
    "other": (4, 4, 4),
}

legs["_mode_group"] = legs["mode"].map(flag_mode_groups)
legs["_speed_mph"] = legs["distance_miles"] / (
    legs["duration_minutes"].replace(0, np.nan) / 60.0
)

# start all the flags (flag speed, dist, and duration at 0)
legs["flag_speed"] = 0
legs["flag_distance"] = 0
legs["flag_duration"] = 0


def calculate_zscore(series):
    # 0.6745 consistency constant
    median = series.median()
    mad = (series - median).abs().median()
    if mad == 0:
        return pd.Series(0.0, index=series.index)
    return 0.6745 * (series - median) / mad


for group_name, (spd_cut, dist_cut, dur_cut) in cutoffs.items():
    mask = legs["_mode_group"] == group_name
    if mask.sum() == 0:
        continue
    # dropna before computing z-scores, then reindex back so assignment doesn't misalign
    idx = legs.index[mask]
    spd_z = calculate_zscore(legs.loc[idx, "_speed_mph"].dropna())
    dist_z = calculate_zscore(legs.loc[idx, "distance_miles"].dropna())
    dur_z = calculate_zscore(legs.loc[idx, "duration_minutes"].dropna())
    legs.loc[spd_z.index[spd_z.abs() > spd_cut], "flag_speed"] = 1
    legs.loc[dist_z.index[dist_z.abs() > dist_cut], "flag_distance"] = 1
    legs.loc[dur_z.index[dur_z.abs() > dur_cut], "flag_duration"] = 1

legs["flag_distance"] = legs["flag_distance"].astype(int)
if "time_distance_flag" in legs.columns:
    # combine existing flag with time_distance_flag (1 indicates a distance flag)
    legs["flag_distance"] = np.maximum(
        legs["flag_distance"].fillna(0).astype(int), (legs["time_distance_flag"] == 1).astype(int)
    )

legs = legs.drop(columns=["_mode_group", "_speed_mph"])
logging.debug("Flags done")

# rest of ids
legs["day_num"] = legs["traveldayno"]
legs["day_id"] = legs["person_id"] + legs["day_num"].astype(str).str.zfill(2)
# linked_trip_num is just a sequential counter within each day
legs["linked_trip_num"] = legs.groupby("day_id").cumcount() + 1
legs["linked_trip_id"] = legs["day_id"] + legs["linked_trip_num"].astype(str).str.zfill(
    2
)
logging.debug(" ids done")

# tract info
loc_slim = location_df[["sampno", "locno", "tract_fips"]].copy()

legs = legs.merge(
    loc_slim.rename(columns={"locno": "_o_key", "tract_fips": "o_tract_2020"}),
    left_on=["sampno", "o_locno"],
    right_on=["sampno", "_o_key"],
    how="left",
).drop(columns="_o_key")

legs = legs.merge(
    loc_slim.rename(columns={"locno": "_d_key", "tract_fips": "d_tract_2020"}),
    left_on=["sampno", "locno"],
    right_on=["sampno", "_d_key"],
    how="left",
).drop(columns="_d_key")

logging.debug("Tract merges done")


# d_purpose is just tpurp and .._cateogry can get from translation table
legs["d_purpose"] = legs["tpurp"]
legs["o_purpose_category"] = (
    legs["o_purpose"].astype(str).map(translation.tpurp_detailed_mdt)
)
legs["d_purpose_category"] = (
    legs["d_purpose"].astype(str).map(translation.tpurp_detailed_mdt)
)

# household companion flags
for i in range(1, 11):
    col = f"perno_{i}"
    legs[f"hh_member_{i}"] = (legs[col] > 0).astype(int) if col in legs.columns else 0

# leg struct transfer_count has number of tranfers so n_legs is just + 1, default to 1 in case breaks
if "transfer_count" in legs.columns:
    legs["n_legs"] = (
        legs["transfer_count"].where(legs["transfer_count"] >= 0, other=0) + 1
    )
else:
    legs["n_legs"] = 1
legs["leg_num"] = 1
legs["first_leg"] = 1
# last_leg is 1 only when this is the only/final leg of the trip
legs["last_leg"] = (legs["leg_num"] == legs["n_legs"]).astype(int)

# tours
legs["_from_home"] = (legs["o_purpose"] == 1).astype(int)
legs["tour_num"] = legs.groupby("day_id")["_from_home"].cumsum().clip(lower=1)
legs["tour_id"] = legs["day_id"] + legs["tour_num"].astype(str).str.zfill(2)
legs = legs.drop(columns="_from_home")
legs["outbound"] = (legs["tpurp"] != 1).astype(int)


# joint status
def joint_status(row):
    companions = row.get("companions", -1)
    hhcount = row.get("hhcount", -1)
    nonhhcount = row.get("nonhhcount", -1)
    if pd.isna(companions) or companions <= 0:
        return 1
    if hhcount > 0:
        return 2
    if nonhhcount > 0:
        return 3
    return 1  # companions somehow > 0 but breakdown unknown, call it solo


legs["joint_status"] = legs.apply(joint_status, axis=1)

# mode mapping from 2018 to 2025 so that data can be used interchangably
MODE_MAP = {
    int(k): v
    for k, v in {
        "101": 1,
        "102": 2,
        "103": 2,
        "104": 2,
        "201": 97,
        "202": 3,
        "203": 4,
        "301": 3,
        "401": 11,
        "500": 15,
        "501": 5,
        "502": 10,
        "503": 10,
        "504": 10,
        "505": 6,
        "506": 5,
        "509": 15,
        "601": 9,
        "701": 12,
        "702": 12,
        "703": 12,
        "704": 12,
        "705": 12,
        "801": 97,
        "997": 97,
        "-1": -1,
        "-8": -1,
        "-9": -1,
    }.items()
}

legs["_raw_mode"] = pd.to_numeric(legs["mode"], errors="coerce").fillna(-1).astype(int)
legs["linked_trip_mode"] = legs["_raw_mode"].map(MODE_MAP).fillna(-1).astype(int)
legs = legs.drop(columns="_raw_mode")
logging.debug("Mode remapping done")

# merge person weights in from person_df
legs = legs.merge(
    person_df[["sampno", "perno", "wtperfin"]],
    on=["sampno", "perno"],
    how="left",
)
legs["linked_trip_weight"] = legs["wtperfin"]

# no joint trip table in 2018 mdt (?) so just placeholders
legs["joint_trip_id"] = -1
legs["joint_trip_num"] = np.nan

logging.info("Done calculating stuff, preparing output formatting")

final_columns = [
    "hh_id",
    "person_id",
    "person_num",
    "day_id",
    "day_num",
    "joint_trip_id",
    "joint_trip_num",
    "depart_date",
    "depart_hour",
    "depart_minute",
    "depart_second",
    "arrive_date",
    "arrive_hour",
    "arrive_minute",
    "arrive_second",
    "distance_meters",
    "distance_miles",
    "duration_minutes",
    "dwell_mins",
    "flag_speed",
    "flag_distance",
    "flag_duration",
    "o_tract_2020",
    "d_tract_2020",
    *[f"hh_member_{i}" for i in range(1, 11)],  # love me some syntactic sugar
    "o_purpose",
    "o_purpose_category",
    "d_purpose",
    "d_purpose_category",
    "n_legs",
    "leg_num",
    "first_leg",
    "last_leg",
    "linked_trip_id",
    "linked_trip_num",
    "linked_trip_mode",
    "outbound",
    "joint_status",
    "linked_trip_weight",
    "tour_id",
    "tour_num",
]


final_df = legs[final_columns].copy()
final_df.to_csv(output_path, index=False)
logging.info(f"Done. {len(final_df):,} rows written to {output_path}")
