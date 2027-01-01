# Do I Walk Faster with Headphones On?

DSA210 course project, Emre Duman, Sabancı University

My phone has recorded how I walk for more than four years. I used this data to answer three
questions about myself.

| Question | Answer |
|---|---|
| Do I walk faster with headphones? | I did until my leg surgery in January 2025. Since then I walk slower with them. |
| Do I stay up late before exams? | Yes. I go to bed about one hour later on the night before an exam. |
| How did I recover from the surgery? | My walking speed was back in its earlier range in week 9. |

### Headphones: the effect changed direction

![Headphone effect on walking speed in four periods](figures/headphones.png)

I compare walks with and without headphones on the same day. Over all 385 days I am 2% faster
with headphones, but this average hides two opposite patterns. The surgery, driving and new
habits came at about the same time, so I cannot say which one caused the change.

### Exams: later nights

![Bedtime and late nights before exams](figures/exam_nights.png)

I estimate bedtime from the longest gap without steps. Against comparable nights of the same
term, I go to bed one hour later before an exam (95% CI 0.5 to 1.5 hours).

### Surgery: nine weeks back to normal

![Walking speed before and after surgery](figures/recovery.png)

In the first six weeks after the surgery I walked about 40% slower than before.

## Motivation

My phone has recorded how I walk since April 2022, and also when I listen to
audio through headphones. I want to know whether the two are connected.

## Data

All data is my own, exported from Apple Health (April 2022 to December 2026).

| Record | Count | Used for |
|---|---|---|
| Walking speed | 71,310 | Main outcome |
| Headphone audio exposure | 30,114 | Detecting headphone use during a walk |
| Step count | 61,040 | Daily activity |
| Walking asymmetry | 43,642 | Recovery after surgery |

The notebooks run on four cleaned files in `data/processed/`:

| File | One row per |
|---|---|
| `walks.csv` | Walking speed record: date, hour, length, speed and headphone use |
| `daily_steps.csv` | Day: steps and exam period |
| `nights.csv` | Night: estimated bedtime and wake time |
| `asymmetry.csv` | Walking asymmetry record: date and value |

I chose to publish these files so that others can check my results. The raw export is not
published, because it also holds device details and health records that the project does not
use. The files have no location, exact walking times or device names.

## Data cleaning

- `src/extract_health.py` reads the export and keeps only the records needed.
- `src/clean_data.py` builds the files in `data/processed/`. It removes duplicate records,
  measures how much of each walk had audio, and labels every day by exam period.
- Of 71,297 walking records, 2,839 are with headphones, 67,759 without, and 699
  are mixed and left out.

## Exploration

[Notebook 1](notebooks/01_exploration.ipynb) shows my daily steps, when I use
headphones, my walking speed, and how my walking recovered after surgery.

## How to run

I used Python 3.13.

```bash
pip install -r requirements.txt
jupyter notebook
```

Open any file in `notebooks/` and run it from top to bottom. Random seeds are fixed. To
rebuild the processed files from your own Apple Health export:

```bash
python src/extract_health.py data/raw/export.zip data/raw/records.csv
python src/clean_data.py data/raw/records.csv reference/exam_periods.csv data/processed
```

The charts at the top come from `python figures/make_figures.py`.

## Hypotheses

Written before running any test on the outcomes.

**Main: headphones and walking speed**
- H0: My mean walking speed is the same with and without headphones.
- H1: My mean walking speed is higher with headphones.

**Secondary: exams**
- H0: My daily steps and my bedtime are the same around exams and on other days of the term.
- H1: I walk less and go to bed later around exams.

I tested this twice, from Spring 2024 to Fall 2026.
- **With real exam dates** ([Notebook 5](notebooks/05_exam_eves.ipynb)). I collected the dates of
  65 exams from course announcements. This is the version I rely on. I added it after
  seeing the first test, so it is exploratory.
- **First test, with estimated exam weeks** ([Notebook 4](notebooks/04_exams.ipynb)). This was the
  original plan, before I had the dates. The estimate was poor: only 23 of my 41 midterms
  fell in the weeks I had assumed. I keep it to show what I planned first.

Rules for both tests:
- Bedtime is the start of the longest gap without steps between 20:00 and 14:00 the next day.
  The gap must last 3 to 14 hours.
- Spring breaks and 10 January to 20 February 2025 (the first six weeks after surgery) are
  left out.
- Fall 2023 is left out because I was in the preparatory year, which had a different schedule.
- I had seen monthly step totals, including a low November 2026, before testing steps. I
  report that test with and without Fall 2026.

**Secondary: recovery after leg surgery**

I had leg surgery on 10 January 2025. I did not walk for about two weeks, then used crutches
until the end of the sixth week.
- H0: My walking speed and asymmetry in those six weeks match the three months before.
- H1: I walked more slowly and less evenly in those six weeks.
- I will also plot weekly medians to see when they returned to the earlier level.

**Exploratory: driving**

I did not drive in Istanbul before the surgery. I started driving about six weeks after
it and have had my own car since September 2025. I will compare daily steps in September
to December 2024 (no driving) and the same months of 2025 (own car). I had already seen
monthly step totals when I added this question, so it is exploratory and not a formal test.

## Planned method

1. Label a walking record "headphones" if audio covers at least 80% of it, and
   "no headphones" if there is no audio. Leave out records in between.
2. Keep days with at least 3 records of each kind (385 days) and compare the
   two daily means with a paired test. No day between 10 January and
   20 February 2025 (the first six weeks after surgery) meets this rule, so that period does not
   affect the main test.
3. Check whether the result holds after accounting for walk duration and hour.
4. Train a model that predicts headphone use from speed, duration and hour.

## Results in detail

**Headphones and speed** ([Notebook 2](notebooks/02_headphones_and_speed.ipynb),
[Notebook 3](notebooks/03_checks.ipynb))
- On the same day I walk 0.09 km/h (2%) faster with headphones (one-sided p < 0.001, 385 days).
- After accounting for walk length and hour, the average effect is weaker: 0.04 km/h.
- The average hides a change. At university before my surgery I was about 0.4 km/h faster
  with headphones. Since the surgery I am about 0.3 km/h slower.

**Exams, with my real exam dates** ([Notebook 5](notebooks/05_exam_eves.ipynb), exploratory)
- The night before an exam I go to bed about one hour later (95% CI 0.5 to 1.5 hours,
  Holm p < 0.001).
- I am up between 03:00 and 06:00 on 75% of these nights, against 46% of normal nights.
- In the 7 days before an exam I walk about 600 steps a day less (one-sided p = 0.010).
  Without Fall 2026 the difference is about 370 steps and is not significant (p = 0.089).

**Exams, first test with estimated weeks** ([Notebook 4](notebooks/04_exams.ipynb))
- This test also found fewer steps in midterm weeks (about 680 a day), but no significant
  change in bedtime. It missed the late nights because the estimated weeks were wrong and a
  few late nights disappear in a four-week average.

**Recovery after leg surgery** ([Notebook 6](notebooks/06_recovery.ipynb))
- In the first six weeks I walked about 40% slower: 2.6 km/h, against 4.3 km/h before (Holm p < 0.001).
- Asymmetry rose from 2% to 78% (Holm p = 0.002). Crutches affect this measurement.
- Speed and asymmetry were back in their earlier range in week 9, the third week without
  crutches.

**Predicting headphone use** ([Notebook 7](notebooks/07_model.ipynb))
- From speed, walk length and hour, a random forest tells headphone walks from others only
  weakly: ROC AUC 0.65 on unseen weeks (0.5 is guessing).
- Trained on the time before the surgery, it is no better than guessing afterwards
  (ROC AUC 0.51). My habits changed, which fits the result in Notebook 3.

## Known limitations

- Headphone records do not show whether the audio was music, a podcast or a video.
- Bedtime is an estimate: I may lie awake, or be up without carrying my phone.
- I started driving at about the same time as I stopped using crutches, so changes after
  early 2025 cannot be assigned to one or the other.
- This is observational data, so it cannot prove that headphones cause a change.
- The phone only records walks when I carry it.

## AI assistance

I used Claude (Anthropic) for planning, code and drafting.
