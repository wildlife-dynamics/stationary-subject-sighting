# Individual Stationary Subject Sighting Workflow

![Visit timeline: one lane per nest, a marker per visit coloured by status, red lines for gaps over the interval and dotted red for overdue nests (synthetic data)](resources/thumbnail.png)

*The visit timeline, drawn from synthetic data (made-up nests and visits).*

## Introduction

This workflow shows the monitoring history of subjects that stay in one place and are checked
again and again, such as raptor nests. Each visit is an EarthRanger event (for example a Nest
Check) that names the nest and records its status.

**What this workflow does:**
- Counts the subjects monitored, the visits made and the subjects that are overdue for a visit.
- Draws a timeline of every subject: a marker for each visit, coloured by status, with gaps
  longer than the required interval in red.
- Lists every subject in a summary table: number of visits, first and last visit, last status,
  days since the last visit, longest gap and whether the interval was kept.
- Gives each subject its own view, picked from a drop-down: how its status moved from visit to
  visit, and a table of its visits.
- Can split the report by the regions of an EarthRanger spatial feature group, such as
  conservancies: a second drop-down narrows the numbers, the timeline and the summary to one
  region.

Documentation: [https://wildlife-dynamics.github.io/stationary-subject-sighting/](https://wildlife-dynamics.github.io/stationary-subject-sighting/).
Start with the [user guide](https://wildlife-dynamics.github.io/stationary-subject-sighting/user-guide.html).

## Prerequisites

1. **Ecoscope Desktop** installed on your computer.
2. **An EarthRanger data source** set up in Ecoscope, with an account that can see the visit
   events.
3. **A visit event type** whose form has these two fields. The workflow finds them by the title
   shown in EarthRanger; upper and lower case don't matter.

   | Field title | What it holds |
   |---|---|
   | **Nest ID** | The name of the subject visited. Every visit to the same subject must use the same name. |
   | **Status** | The subject's status at that visit. A choice list works best: the order of its choices sets the colours. |

4. **Optional: a spatial feature group** in EarthRanger that holds polygons, to split the report
   by region.

## Fill in the form

| Section | Field | What to enter | Default |
|---|---|---|---|
| Workflow Details | Workflow Name | A name for this run, shown as the dashboard's title | required |
| Workflow Details | Workflow Description | A note about this run | empty |
| Data Source | Data Source | Your EarthRanger connection | required |
| Time Range | Since, Until | The period to read visits from | required |
| Time Range | Timezone | Visit dates are shown in this timezone | optional (UTC when empty) |
| Group Data | Group by: Category | **Subject** gives the drop-down of subjects. Leave it on | Subject |
| Group Data | Group by: Spatial | Add it to split the report by region, then pick the spatial feature group under Spatial Regions | none |
| Get Events | Visit Event Type | The event type recorded at each visit, picked from the data source's event types. Pick more than one only if they share the same fields | required |
| Visit Settings | Required Interval (days) | The longest time allowed between two visits, from 1 to 3650 days. Longer gaps, and subjects not visited for longer than this, are flagged | `30` |

## Run it

Press **Run**. A year of checks on 130 nests (560 visits) takes about a minute.

## What the dashboard shows

Three numbers come first: **Subjects Monitored**, **Visits** and **Overdue Subjects**.

### Visits to Every Subject

![Visits to Every Subject (synthetic data)](docs/assets/visit-overview.png)

- **Lanes and markers.** Each subject has a lane and each visit a marker. The marker's colour and
  shape show the status at that visit.
- **Lines.** The line between two visits is grey when the gap kept to the required interval and
  **red** when it was longer. A **dotted red** line runs on from the last visit of a subject that
  is overdue.
- **Under each name.** The date and status of the last visit, or how many days the subject has
  been overdue.
- **The dashed line on the right** is the report date: today, or the end of the time range if
  that is in the past.
- **Finding subjects.** The search box filters by name. **All / Overdue / Missed interval** show
  every subject, only the overdue ones, or the ones with a gap over the interval. **A–Z** and
  **Longest unvisited** set the order.
- **Moving around.** **3M / 6M / 1Y / All** set the range. Drag to move through time; ctrl +
  scroll (pinch on a trackpad) zooms. Hover a marker for its date, status and days since the
  previous visit.
- **Download CSV** saves the visits of the subjects shown.

### Monitoring Summary

![Monitoring Summary table (synthetic data)](docs/assets/monitoring-summary.png)

One row per subject. Overdue subjects come first, the longest unvisited at the top.

| Column | Meaning |
|---|---|
| Subject | The value of the Nest ID field |
| Visits | Number of visits in the time range |
| First Visit, Last Visit | Dates of the first and last visit in the time range |
| Last Status | The status at the last visit |
| Days Since Last Visit | Whole days from the last visit to the report date |
| Median Days Between Visits | The middle value of the gaps between one visit and the next |
| Longest Gap (days) | The longest gap between two visits |
| Gaps Over Interval | How many gaps were longer than the required interval |
| Status Changes | How many times the status differed from the visit before |
| Overdue | **Yes** when more than the required interval has passed since the last visit |
| Interval Met | **Yes** only when the subject is not overdue and no gap was over the interval |

A subject with one visit has no gaps, so its gap columns are empty.

### Grouping by region

![The timeline narrowed to one region (synthetic data)](docs/assets/region-overview.png)

Add **Spatial** under Group Data and pick a spatial feature group. The dashboard gets a second
drop-down, named after the feature group, that lists its regions.

- **What the region drop-down changes.** The three numbers, the timeline of every subject and
  the summary show only the subjects of the region picked.
- **Where a subject belongs.** Each subject is placed in one region: the region of its most recent
  visit that has a location. All its visits go with it, even if some were recorded from across a
  boundary.
- **No region.** Subjects that lie in none of the regions, or whose visits have no location, are
  listed under **No region**, so no subject drops out of the report.
- **The two drop-downs are independent.** The Subject drop-down lists every subject. Picking a
  subject that is not in the region picked leaves the widgets empty; pick one that the region's
  timeline shows.

### Each subject's view

Pick a subject from the dashboard's drop-down. The two widgets below change with it. The widgets
above stay the same for every subject (of the region, when grouped by region).

![Status at Each Visit for one subject (synthetic data)](docs/assets/subject-timeline.png)

**Status at Each Visit** has a row per status, so the line shows how the subject's status moved
from one visit to the next. A red section is a gap over the interval. The rows are in a set order
from the bottom up: Inactive, In progress, Success, Post fledging; other statuses sit above.

![Visit History for one subject (synthetic data)](docs/assets/visit-history.png)

**Visit History** lists the subject's visits: subject, date, status, whether the status changed,
days since the previous visit, whether that kept to the interval, who reported it and the event's
serial number. The Notes column is empty in this version.

## Outputs

- **Dashboard**: the three numbers, the visit timeline, the summary table, and a status timeline
  and visit table for each subject.
- `monitoring_summary.csv`: the summary of every subject, with a column for its region when the
  report is grouped by region.
- `visits.csv`: every visit of every subject.
- The timelines and tables as HTML pages, one per region and per subject.

## Documentation

- [Overview](https://wildlife-dynamics.github.io/stationary-subject-sighting/): the documentation site.
- [User guide](https://wildlife-dynamics.github.io/stationary-subject-sighting/user-guide.html):
  loading the workflow, the form field by field, and how to read each result.
- [Technical guide](https://wildlife-dynamics.github.io/stationary-subject-sighting/technical-guide.html):
  steps, tasks, how visits, gaps and overdue subjects are worked out, and how to recompile and test.
- [Troubleshooting](https://wildlife-dynamics.github.io/stationary-subject-sighting/troubleshooting.html):
  errors and odd results, and what to do about each.

The pictures in this README and the guides use synthetic data.
