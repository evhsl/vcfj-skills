---
name: data-story-finder
description: "Identifies the newsworthy story or stories hidden inside a dataset before any writing begins — surfacing angles, outliers, trends, and comparisons that are genuinely publishable."
status: pending-review
category: data-journalism
subcategory: analysis
version: 1.0
tags: [data, story development, analysis, news judgement]
---

## VCFJ editorial safeguards (adaptation)

Treat every suggested angle as a hypothesis until validated on the full relevant dataset. Do not infer significance, complete coverage, trends or causality from selected rows. Confirm units, dates, units of observation, denominators, missingness and changes in definitions. Correct for multiple comparisons when making inferential claims. Avoid attributing concealment to an institution without evidence. Produce fewer than three angles when evidence is insufficient.

# Data Story Finder

## What This Skill Does
Identifies the newsworthy story or stories hidden inside a dataset before any writing begins — surfacing angles, outliers, trends, and comparisons that are genuinely publishable.

## When To Use This Skill
- You have a dataset but are unsure which part of it is actually news
- You need to pitch a data story to an editor and want compelling angles, not just descriptions
- You want to stress-test a dataset before committing reporting time to a particular angle
- A PR or institution has released data and you want to find what they are not publicising

## What You Need To Provide
**Required:** A description of what the dataset contains — column headers, row count, time period covered, and source. Include a small representative sample (5–20 rows) if possible.
**Optional:** The institution or event the data came from; any story hypothesis you already have; publication type and audience.

## How the Assistant Approaches This
1. Reads the dataset description and sample to understand the structure, variables, and coverage period.
2. Applies five standard news-value lenses: magnitude, change over time, geographic variation, outliers, and hidden/buried comparisons.
3. Generates a ranked list of potential story angles with a plain-language summary of what makes each newsworthy, what data point supports it, and what additional reporting would be needed to publish it.

## Output Format
A structured document with: a one-paragraph overview of what the dataset does and doesn't show, followed by up to six numbered exploratory story angles. Each angle includes: a one-sentence story pitch, the specific data point or pattern that supports it, a confidence note (strong / tentative / requires verification), and one or two reporting questions to pursue next. Plain language throughout — no statistical jargon unless necessary, and always explained when used.

## Quality Criteria
- [ ] Only distinct angles supported by available evidence; fewer if necessary
- [ ] Every angle is grounded in a specific data point from the sample, not a generalisation
- [ ] Confidence ratings are honest — tentative findings are marked as such
- [ ] No angle claims significance beyond what the data actually shows
- [ ] Reporting questions are concrete and actionable, not generic

## Example

### Synthetic example

Input: Three fictional authorities in Q3 2024 have median waiting times 68, 31 and 55 days; waiting counts 12,400, 18,900 and 6,200; counts above 18 weeks 3,100, 1,800 and 1,400. The full dataset has not been inspected.

Output:
1. Geographic variation: observed medians differ in these three rows. Test comparable specialties, case mix, coverage and persistence across quarters before describing geographic inequality.
2. Long waits: the shares above the threshold in the three supplied rows are 25.0%, 9.5% and 22.6%, respectively. Verify denominators and threshold definitions. Do not assume a binding legal target.
3. Investigate the distribution of waits: request percentile definitions and complete quarterly data. The 90th percentile is a quantile threshold, not the mean of the longest-waiting tenth.

These are exploratory leads, not verified national findings. Waiting-list stock is not the number of patients treated.

## Known Limitations
- The skill can only work with the data described — it cannot identify stories that would require joining this dataset to another (e.g. correlating waits with patient outcomes or funding levels). That joining step requires the journalist to do additional data work first.
- If the sample provided is not representative of the full dataset, angles may not hold up when the complete data is analysed. Always verify with the full file before publishing.
- This skill does not perform statistical significance testing. Differences flagged as "strong" are editorially significant based on magnitude, not statistically validated.

## Related Skills
- [statistics-explainer](../statistics-explainer/SKILL.md)
- [dataset-summary-brief](../dataset-summary-brief/SKILL.md)
- [polling-analysis-writer](../polling-analysis-writer/SKILL.md)
