import json
import os
import re
import time
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import requests
import streamlit as st
from plotly import express as px


@st.cache_data()
def get_token() -> str | None:
    token_path = os.path.expanduser("~/.config/aoc/token")
    if not os.path.exists(token_path):
        return None
    with open(token_path) as f:
        return f.read().strip()


@st.cache_data()
def get_leaderboard_ids() -> list[str] | None:
    fn = ".leaderboards/leaderboard_ids.txt"
    if not os.path.exists(fn):
        token = get_token()
        if token is None:
            return None
        url = "https://adventofcode.com/2015/leaderboard/private"
        print(f"[{datetime.now().strftime('%d.%m.%Y %H:%M:%S')}] Fetching {url}")
        req = requests.get(url, cookies={"session": token})
        req.raise_for_status()
        all_ids = set()
        for match in re.findall(
            'href="/2015/leaderboard/private/view/[0-9]+"', req.text
        ):
            all_ids.add(match.split("/")[-1][:-1])
        print(f"Found {all_ids} leaderboard_ids")
        with open(fn, "w") as file:
            file.write("\n".join(sorted(all_ids)) + "\n")
    with open(fn) as f:
        return f.read().strip().split("\n")


@st.cache_data(ttl="16m")
def load_json(fn: str | None, year: int, leaderboard_id: str | None) -> dict:
    if fn is None:
        assert leaderboard_id, (
            "Failed to asses leaderboard_id, please provide a "
            "session cookie to continue"
        )
        fn = f".leaderboards/{year}/{leaderboard_id}.json"
        print(time.time(), os.path.getmtime(fn), time.time() - os.path.getmtime(fn))
        refresh = (not os.path.exists(fn)) or (
            (time.time() - os.path.getmtime(fn)) > 900
        )

        if refresh:
            token = get_token()
            assert token is not None, (
                "Can't auto-retrieve without setting the session cookie"
            )
            url = f"https://adventofcode.com/{year}/leaderboard/private/view/{leaderboard_id}.json"
            print(f"[{datetime.now().strftime('%d.%m.%Y %H:%M:%S')}] Fetching {url}")
            req = requests.get(url, cookies={"session": token})
            req.raise_for_status()
            os.makedirs(os.path.dirname(fn), exist_ok=True)
            with open(fn, "w") as file:
                file.write(req.text)

    with open(fn) as file:
        content = json.load(file)
    return content


def json_to_dataframe(data_json: dict, year: int) -> pd.DataFrame:
    def tokey(k: int, p: int) -> str:
        return f"{k}_{p}"

    index = []
    data = {f"{k}_{p}": [] for k in range(26) for p in range(1, 3)}
    data.update({f"{k}_{p}_delta": [] for k in range(26) for p in range(1, 3)})
    data.update({f"{k}_{p}_formatted": [] for k in range(26) for p in range(1, 3)})
    other_keys = ["local_score", "global_score", "stars", "last_star_ts"]
    for key in other_keys:
        data[key] = []
    ignore_empty_members = st.checkbox(
        "Ignore members without participation", value=True
    )
    for member in data_json["members"].values():
        if member["stars"] == 0 and ignore_empty_members:
            continue
        index.append(member["name"])
        for key in other_keys:
            if key in member:
                data[key].append(member[key])
            else:
                data[key].append(None)
        completions = member["completion_day_level"]
        for k in range(1, 26):
            start_time = (datetime(year, 12, k) + timedelta(hours=6)).timestamp()
            for p in range(1, 3):
                if str(k) in completions and str(p) in completions[str(k)]:
                    time = completions[str(k)][str(p)]["get_star_ts"]
                    data[tokey(k, p)].append(time)
                    data[tokey(k, p) + "_delta"].append(time - start_time)
                    if datetime.fromtimestamp(time).day == k:
                        data[tokey(k, p) + "_formatted"].append(
                            datetime.fromtimestamp(time).strftime("%H:%M:%S")
                        )
                    else:
                        data[tokey(k, p) + "_formatted"].append(
                            datetime.fromtimestamp(time).strftime("%Y-%m-%d %H:%M:%S")
                        )
                else:
                    data[tokey(k, p)].append(None)
                    data[tokey(k, p) + "_delta"].append(None)
                    data[tokey(k, p) + "_formatted"].append(None)
    for k in range(26):
        if np.all(np.array(data[tokey(k, 1)]) == None):
            del data[tokey(k, 1)]
            del data[tokey(k, 2)]
            del data[tokey(k, 1) + "_delta"]
            del data[tokey(k, 2) + "_delta"]
            del data[tokey(k, 1) + "_formatted"]
            del data[tokey(k, 2) + "_formatted"]
    return pd.DataFrame(data, index)


def add_dt(df: pd.DataFrame):
    for k in range(26):
        if f"{k}_1" not in df.columns:
            continue
        df[f"{k}_dt"] = df[f"{k}_2"] - df[f"{k}_1"]


def custom_score(df: pd.DataFrame, format_key: str):
    scores = list(range(len(df), 0, -1))
    format_score = format_key + "_score"
    df[format_key.format("total") + "_score"] = 0
    for k in range(26):
        if format_key.format(k) not in df.columns:
            continue

        df[format_score.format(k)] = 0
        sorted_vals = df[format_key.format(k)].sort_values()
        for nu, (name, val) in enumerate(sorted_vals.items()):
            if not pd.isna(val):
                df.at[name, format_score.format(k)] = scores[nu]
        df[format_score.format("total")] += df[format_score.format(k)]


def chart(df: pd.DataFrame, format_key: str, ylog: bool):
    data = {}
    for k in range(26):
        if format_key.format(k) not in df.columns:
            continue

        data[k] = df[format_key.format(k)]
    df = pd.DataFrame(data)
    long = df.T.melt(ignore_index=False)
    long.index.name = "Day"
    long = long.rename(columns={"value": "Score", "variable": "Name"})
    fig = px.line(long, x=long.index, y="Score", color="Name", log_y=ylog)
    st.plotly_chart(fig)


def main(fn: str | None = None):
    # load data
    now = datetime.now()
    max_year = now.year - (now.month < 12)
    year = st.number_input("Current year", 2015, max_year, max_year)
    leaderboard_ids = get_leaderboard_ids()
    if leaderboard_ids is not None:
        leaderboard_id = st.selectbox("Which leaderboard to use?", leaderboard_ids)
    else:
        leaderboard_id = None

    data_json = load_json(fn, year=year, leaderboard_id=leaderboard_id)
    df = json_to_dataframe(data_json, year)

    # add custom score
    add_dt(df)
    custom_score(df, "{}_dt")
    custom_score(df, "{}_1")
    custom_score(df, "{}_2")
    for k in range(26):
        if f"{k}_1_score" not in df.columns:
            continue
        df[f"{k}_local_score"] = df[f"{k}_1_score"] + df[f"{k}_2_score"]
    df["total_local_score"] = df["total_1_score"] + df["total_2_score"]
    df = df.sort_values(
        by=["stars", "total_dt_score", "total_local_score"], ascending=False
    )

    # display table
    print_keys = st.multiselect(
        "Which keys should be shown?",
        df.columns,
        [
            "stars",
            "local_score",
            "global_score",
            "total_dt_score",
        ],
    )
    if len(print_keys) == 0:
        print_keys = df.columns
    st.write(df[print_keys])

    # display over time
    chart_keys = {
        "Local score": "{}_local_score",
        "Score part 1": "{}_1_score",
        "Time to part 1": "{}_1_delta",
        "Score part 2": "{}_2_score",
        "Time to part 2": "{}_2_delta",
        "Time diff score": "{}_dt_score",
        "Time diff": "{}_dt",
    }
    options = list(chart_keys.keys())
    chart_key = st.selectbox("What to plot?", options, index=options.index("Time diff"))
    ylog = st.checkbox("Y-Log-Scale", chart_key == "Time diff")
    chart(df, chart_keys[chart_key], ylog)


if __name__ == "__main__":
    from fire import Fire

    Fire(main)
