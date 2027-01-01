"""Draw the three README charts from the processed data.

Usage: python figures/make_figures.py
The calculations are the same as in notebooks 3, 5 and 6.
"""
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, "src")
from clean_data import SPRING_BREAKS

BLUE, GRAY, INK, MUTED = "#257de0", "#b5b5b5", "#191919", "#666666"
plt.rcParams.update({
    "font.size": 12, "text.color": INK, "axes.edgecolor": "#d0d0d0",
    "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": "#ececec", "axes.axisbelow": True, "axes.titlelocation": "left",
    "axes.titleweight": "bold", "axes.titlesize": 13,
})
SURGERY = pd.Timestamp("2025-01-10")


def save(fig, name):
    fig.tight_layout()
    fig.savefig(f"figures/{name}.png", dpi=160, facecolor="white")
    plt.close(fig)


def recovery(walks):
    data = walks[walks["date"] != SURGERY]
    week = (data["date"] - SURGERY).dt.days // 7
    table = data.groupby(week)["speed_kmh"].agg(["median", "size"]).reindex(range(-13, 26))
    speed = table["median"].where(table["size"] >= 5)
    before = speed.loc[-13:-1]

    fig, ax = plt.subplots(figsize=(10, 4.6))
    ax.axvspan(0, 2, color="#dcdcdc", lw=0)
    ax.axvspan(2, 6, color="#eeeeee", lw=0)
    ax.axhspan(before.min(), before.max(), color=BLUE, alpha=0.12, lw=0)
    ax.plot(speed.index + 0.5, speed, color=BLUE, lw=2.2, marker="o", ms=6)
    ax.set_xlim(-13.5, 26)
    ax.set_ylim(1.9, 5.0)
    ax.text(1, 4.93, "Almost no\nwalking", ha="center", va="top", color=MUTED, fontsize=8)
    ax.text(4, 4.93, "Crutches", ha="center", va="top", color=MUTED, fontsize=9.5)
    ax.text(25.7, 4.56, "Range before surgery", ha="right", color=MUTED, fontsize=10.5)
    ax.annotate("Week 9: back in\nthe earlier range", (8.5, speed.loc[8]), (10.5, 3.05),
                arrowprops={"arrowstyle": "-", "color": MUTED})
    ax.grid(axis="x", visible=False)
    ax.set_xlabel("Weeks since surgery")
    ax.set_title("My walking speed after leg surgery (weekly median, km/h)", pad=12)
    save(fig, "recovery")


def headphones(walks):
    data = walks[(walks["group"] != "mixed") & ~walks["surgery_period"]]
    table = data.groupby(["date", "group"])["speed_kmh"].agg(["mean", "size"]).unstack()
    means = table.loc[(table["size"] >= 3).all(axis=1), "mean"]
    difference = means["headphones"] - means["no_headphones"]
    edges = pd.to_datetime(["2022-01-01", "2023-10-02", "2024-10-22", "2025-01-10", "2027-01-01"])
    names = ["Before university", "University, old AirPods", "University, new AirPods",
             "After surgery"]
    phase = pd.cut(difference.index, edges, labels=names, right=False)
    table = difference.groupby(phase, observed=True).agg(["size", "mean", "sem"])

    fig, ax = plt.subplots(figsize=(10, 3.9))
    y = np.arange(len(table))[::-1]
    ax.axvline(0, color=MUTED, lw=1, ls="--")
    ax.hlines(y, table["mean"] - 1.96 * table["sem"], table["mean"] + 1.96 * table["sem"],
              color=BLUE, lw=2.5)
    ax.plot(table["mean"], y, "o", color=BLUE, ms=10)
    for height, value in zip(y, table["mean"]):
        ax.text(value, height + 0.2, f"{value:+.2f}".replace("-", "\u2212"), ha="center")
    ax.set_yticks(y, [f"{n} ({d} days)" for n, d in zip(table.index, table["size"])], color=INK)
    ax.set_ylim(-0.5, len(table) - 0.35)
    ax.set_xlim(-0.65, 0.65)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Slower with headphones          Faster with headphones\n(km/h, same day, 95% CI)")
    ax.xaxis.set_label_coords((0 + 0.65) / 1.3, -0.12)
    ax.set_title("What headphones do to my walking speed", pad=12)
    save(fig, "headphones")


def exam_nights(daily, nights):
    exams = pd.read_csv("reference/exam_dates.csv", parse_dates=["date"])
    calendar = pd.read_csv("reference/exam_periods.csv",
                           parse_dates=["classes_start", "finals_end"])
    exam_type = exams.groupby("date")["type"].first()
    days = daily.loc[~daily["surgery_period"], ["date"]].merge(nights, on="date")
    for first, last in SPRING_BREAKS:
        days = days[~days["date"].between(first, last)]
    in_term = np.zeros(len(days), dtype=bool)
    for row in calendar.itertuples():
        in_term |= days["date"].between(row.classes_start, row.finals_end).to_numpy()
    days = days[in_term]
    position = exam_type.index.searchsorted(days["date"], side="right")
    upcoming = pd.Series(exam_type.index).reindex(position).to_numpy()
    wait = (upcoming - days["date"].to_numpy()) / np.timedelta64(1, "D")
    kind = np.where(wait == 1, pd.Series(exam_type.to_numpy()).reindex(position), "")
    days["kind"] = np.where(~(wait <= 7), "normal", kind)
    table = days[days["kind"] != ""].groupby("kind").agg(
        bedtime=("bedtime", "mean"), up_late=("up_late", "mean"), nights=("date", "size"))
    table = table.loc[["normal", "midterm", "final"]]

    names = [f"{n}\n({c} nights)" for n, c in zip(
        ["Normal nights", "Before a midterm", "Before a final"], table["nights"])]
    minutes = (table["bedtime"] * 60).round().astype(int)
    panels = [(table["bedtime"], [f"{m // 60:02d}:{m % 60:02d}" for m in minutes],
               "Average estimated bedtime\n(hours after midnight)"),
              (table["up_late"] * 100, [f"{v:.0%}" for v in table["up_late"]],
               "Nights I was up between\n03:00 and 06:00 (%)")]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.4))
    for ax, (values, texts, title) in zip(axes, panels):
        bars = ax.bar(names, values, color=[GRAY, BLUE, BLUE], width=0.55)
        ax.bar_label(bars, texts, padding=4, fontsize=13, color=INK)
        ax.set_title(title)
        ax.tick_params(axis="x", colors=INK, labelsize=10.5, length=0)
        ax.grid(axis="x", visible=False)
        ax.margins(y=0.15)
    save(fig, "exam_nights")
    print(table.round(2).to_string())


if __name__ == "__main__":
    folder = "data/processed"
    walks = pd.read_csv(f"{folder}/walks.csv", parse_dates=["date"])
    recovery(walks)
    headphones(walks)
    exam_nights(pd.read_csv(f"{folder}/daily_steps.csv", parse_dates=["date"]),
                pd.read_csv(f"{folder}/nights.csv", parse_dates=["date"]))
