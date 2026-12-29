# Do I Walk Faster with Headphones On?

DSA210 course project, Emre Duman, Sabancı University

**Status:** all hypothesis tests done, prediction model is next.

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

Raw data is not published here because it is personal health data.

## Data cleaning

- `src/extract_health.py` reads the export and keeps only the records needed.
- `src/clean_data.py` removes duplicate records, measures how much of each walk
  had audio, and labels every day by exam period.
- Of 71,297 walking records, 2,839 are with headphones, 67,759 without, and 699
  are mixed and left out.

## Exploration

[Notebook 1](notebooks/01_exploration.ipynb) shows my daily steps, when I use
headphones, my walking speed, and how my walking recovered after surgery.

## Hypotheses

Written before running any test on the outcomes.

**Main: headphones and walking speed**
- H0: My mean walking speed is the same with and without headphones.
- H1: My mean walking speed is higher with headphones.

**Secondary: exam periods**
- H0: My daily step count is the same in exam periods and other days of the same term.
- H1: My daily step count is lower in exam periods.

Midterms and finals are tested separately, from Spring 2024 to Fall 2026.
- Finals use the official dates. First midterms are approximated as teaching weeks 5 to 8.
- Second midterms usually come about three weeks later, so weeks 9 to 11 are not counted as normal days.
- Dates are in `reference/exam_periods.csv`, from the university's academic calendar.
- `reference/exam_dates.csv` has my real exam dates, which I collected after this test.
- Spring breaks, 10 January to 20 February 2025 (surgery and crutches) and days
  between the end of classes and finals are left out.
- Fall 2023 is left out because I was in the preparatory year, which had a different schedule.
- I had seen monthly step totals, including a low November 2026, before defining
  this test. I will report it with and without Fall 2026.

**Secondary: bedtime in exam periods**
- H0: I go to bed at the same time in exam periods and other days of the same term.
- H1: I go to bed later in exam periods.

I estimate bedtime from step records: it is the start of the longest gap without steps
between 20:00 and 14:00 the next day.
- The gap must last 3 to 14 hours. This gives a bedtime for 88% of nights.
- Periods and excluded days are the same as in the step count test above.
- Nights are missing more often in finals, so I will also report the share of missing
  nights. Some of them may be nights with little or no sleep.
- The step and bedtime questions give four exam tests, so I will correct their p-values
  with the Holm method.

**Secondary: recovery after leg surgery**

I had leg surgery on 10 January 2025 and used crutches for six weeks.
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
   20 February 2025 (surgery and crutches) meets this rule, so that period does not
   affect the main test.
3. Check whether the result holds after accounting for walk duration and hour.
4. Train a model that predicts headphone use from speed, duration and hour.

## Results so far

**Headphones and speed** ([Notebook 2](notebooks/02_headphones_and_speed.ipynb),
[Notebook 3](notebooks/03_checks.ipynb))
- On the same day I walk 0.09 km/h (2%) faster with headphones (one-sided p < 0.001, 385 days).
- After accounting for walk length and hour, the average effect is weaker: 0.04 km/h.
- The average hides a change. At university before my surgery I was about 0.4 km/h faster
  with headphones. Since the surgery I am about 0.3 km/h slower.

**Exams** ([Notebook 4](notebooks/04_exams.ipynb))
- I walk about 680 steps a day less in first midterm weeks (Holm p = 0.011). Without
  Fall 2026 the difference is about 500 steps and is no longer significant.
- There is no clear change in steps during finals or in bedtime during midterm weeks.
- I go to bed about 27 minutes later in finals, but this is not significant (Holm p = 0.098).

**The night before an exam** ([Notebook 5](notebooks/05_exam_eves.ipynb), exploratory)
- I replaced the guessed midterm weeks with the real dates of 65 exams. Only 23 of my 41
  midterms fell in the weeks I had assumed.
- The night before an exam I go to bed about one hour later (95% CI 0.5 to 1.5 hours,
  Holm p < 0.001).
- I am up between 03:00 and 06:00 on 75% of these nights, against 46% of normal nights.

**Recovery after leg surgery** ([Notebook 6](notebooks/06_recovery.ipynb))
- On crutches I walked about 40% slower: 2.6 km/h, against 4.3 km/h before (Holm p < 0.001).
- Asymmetry rose from 2% to 78% (Holm p = 0.002). Crutches affect this measurement.
- Speed and asymmetry were back in their earlier range in week 9, the third week without
  crutches.

## Known limitations

- Headphone records do not show whether the audio was music, a podcast or a video.
- Bedtime is an estimate: I may lie awake, or be up without carrying my phone.
- The midterm window is four weeks long, so a few very late nights can disappear in the average.
- Midterm dates are approximate, so real differences may look smaller than they are.
- I started driving at about the same time as I stopped using crutches, so changes after
  early 2025 cannot be assigned to one or the other.
- I exercise more in summer, which may raise my steps around the spring finals in June.
- This is observational data, so it cannot prove that headphones cause a change.
- The phone only records walks when I carry it.

## AI assistance

I used Claude (Anthropic) for planning, code and drafting.
