"""Clean the extracted records and build the tables that the notebooks use.

Usage: python src/clean_data.py data/raw/records.csv reference/exam_periods.csv data/processed
Creates four files:
- walks.csv: one row per walking speed record
- daily_steps.csv: one row per day
- nights.csv: estimated bedtime for each night
- asymmetry.csv: one row per walking asymmetry record
"""
import sys

import numpy as np
import pandas as pd

TIMEZONE = "Europe/Istanbul"
SURGERY_START, SURGERY_END = pd.Timestamp("2025-01-10"), pd.Timestamp("2025-02-20")
SPRING_BREAKS = [("2024-04-08", "2024-04-12"), ("2025-03-31", "2025-04-04"),
                 ("2026-03-19", "2026-03-22")]
MIN_SPEED, MAX_SPEED = 1.0, 10.0  # km/h, outside this range is not normal walking


def load_records(path):
    records = pd.read_csv(path).drop_duplicates()
    for column in ("start", "end"):
        records[column] = (pd.to_datetime(records[column], utc=True)
                           .dt.tz_convert(TIMEZONE).dt.tz_localize(None))
    return records


def merge_intervals(starts, ends):
    """Join overlapping headphone records so audio is not counted twice."""
    merged = []
    for start, end in sorted(zip(starts, ends)):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return np.array(merged, dtype=float)


def audio_before(times, audio):
    """Seconds of audio played before each time."""
    lengths = audio[:, 1] - audio[:, 0]
    total = np.concatenate([[0], np.cumsum(lengths)])
    index = np.searchsorted(audio[:, 0], times, side="right")
    result = total[index]
    started = index > 0
    result[started] -= np.maximum(0, audio[index[started] - 1, 1] - times[started])
    return result


def seconds(column):
    return ((column - pd.Timestamp("2022-01-01")).dt.total_seconds()).to_numpy()


def in_surgery_period(dates):
    return dates.between(SURGERY_START, SURGERY_END)


def build_walks(records):
    walks = records[records["type"] == "WalkingSpeed"].copy()
    audio = records[records["type"] == "HeadphoneAudioExposure"]
    audio = merge_intervals(seconds(audio["start"]), seconds(audio["end"]))
    start, end = seconds(walks["start"]), seconds(walks["end"])
    walks["duration_s"] = end - start
    walks = walks[walks["duration_s"] > 0]
    start, end = seconds(walks["start"]), seconds(walks["end"])
    covered = audio_before(end, audio) - audio_before(start, audio)
    walks["audio_share"] = (covered / (end - start)).round(3)
    walks["group"] = np.select(
        [walks["audio_share"] >= 0.8, walks["audio_share"] == 0],
        ["headphones", "no_headphones"], default="mixed")
    walks["speed_kmh"] = walks["value"]
    walks["date"] = walks["start"].dt.normalize()
    walks["hour"] = walks["start"].dt.hour
    walks["surgery_period"] = in_surgery_period(walks["date"])
    before = len(walks)
    walks = walks[walks["speed_kmh"].between(MIN_SPEED, MAX_SPEED)]
    print(f"Walks: {len(walks)} kept, {before - len(walks)} removed by speed limits")
    return walks[["date", "hour", "duration_s", "speed_kmh", "audio_share",
                  "group", "surgery_period"]]


def build_daily_steps(records, calendar):
    steps = records[records["type"] == "StepCount"]
    daily = steps.groupby(steps["start"].dt.normalize())["value"].sum()
    daily = daily.iloc[:-1]  # the export day is incomplete
    daily = daily.rename("steps").rename_axis("date").reset_index()
    daily["term"], daily["period"] = "", "outside_term"
    for row in calendar.itertuples():
        windows = [("normal", row.classes_start, row.classes_end),
                   ("first_midterms", row.midterm_start, row.midterm_end),
                   ("second_midterms", row.second_midterm_start, row.second_midterm_end),
                   ("finals", row.finals_start, row.finals_end)]
        for name, first, last in windows:
            days = daily["date"].between(first, last)
            daily.loc[days, ["term", "period"]] = [row.term, name]
    for first, last in SPRING_BREAKS:
        daily.loc[daily["date"].between(first, last), "period"] = "spring_break"
    daily["surgery_period"] = in_surgery_period(daily["date"])
    return daily


def describe_night(steps, day):
    """Bedtime is the start of the longest gap without steps, 20:00 to 14:00 next day.

    Times are hours after midnight. Negative values are before midnight.
    """
    hour = pd.Timedelta(hours=1)
    night = steps[(steps["end"] > day + 20 * hour) & (steps["start"] < day + 38 * hour)]
    up_late = night["start"].between(day + 27 * hour, day + 30 * hour).any()
    bedtime = wake_time = np.nan
    if len(night) > 1:
        last_end = night["end"].cummax().to_numpy()[:-1]
        next_start = night["start"].to_numpy()[1:]
        gaps = (next_start - last_end) / np.timedelta64(1, "h")
        longest = gaps.argmax()
        if 3 <= gaps[longest] <= 14:
            bedtime = (pd.Timestamp(last_end[longest]) - day) / hour - 24
            wake_time = (pd.Timestamp(next_start[longest]) - day) / hour - 24
    return {"date": day, "bedtime": bedtime, "wake_time": wake_time, "up_late": int(up_late)}


def build_nights(records, days):
    steps = records[records["type"] == "StepCount"].sort_values("start")
    return pd.DataFrame([describe_night(steps, day) for day in days])


def build_asymmetry(records):
    data = records[records["type"] == "WalkingAsymmetryPercentage"]
    return pd.DataFrame({"date": data["start"].dt.normalize(),
                         "asymmetry_pct": data["value"] * 100})


def main(records_path, calendar_path, out_dir):
    records = load_records(records_path)
    date_columns = [c for c in pd.read_csv(calendar_path, nrows=0) if c != "term"]
    calendar = pd.read_csv(calendar_path, parse_dates=date_columns)
    walks = build_walks(records)
    daily = build_daily_steps(records, calendar)
    walks.to_csv(f"{out_dir}/walks.csv", index=False)
    daily.to_csv(f"{out_dir}/daily_steps.csv", index=False)
    build_nights(records, daily["date"]).to_csv(
        f"{out_dir}/nights.csv", index=False, float_format="%.4f")
    build_asymmetry(records).to_csv(
        f"{out_dir}/asymmetry.csv", index=False, float_format="%.4f")
    print(walks["group"].value_counts().to_string())
    counts = (walks[~walks["surgery_period"]].groupby(["date", "group"]).size()
              .unstack(fill_value=0))
    paired = (counts["headphones"] >= 3) & (counts["no_headphones"] >= 3)
    print(f"Days for the main test: {paired.sum()}")
    print(daily[~daily["surgery_period"]]["period"].value_counts().to_string())


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
