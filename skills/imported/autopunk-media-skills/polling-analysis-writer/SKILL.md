---
name: polling-analysis-writer
description: "Analyses poll or survey results and writes a clear, accurate, publication-ready explanation for a general audience — covering the headline finding, key subgroup breakdowns, methodology caveats, and what the numbers do and do not mean."
status: pending-review
category: data-journalism
subcategory: analysis
version: 1.0
tags: [polling, surveys, public opinion, statistics, analysis]
---

## VCFJ editorial safeguards (adaptation)

Use the original questionnaire, sampling design, weighting, fieldwork dates, denominator, sponsor and comparable waves. Never invent polling history or methodology. A margin of error for a single proportion is not a significance test for differences or changes; account for covariance, weighting and design effects. Do not assign probability-sampling margins to opt-in samples without a defensible model. Small subgroups require effective sample size and uncertainty assessment, not an arbitrary universal cutoff. Polls describe responses at fieldwork, not election predictions. For election reporting verify jurisdiction-specific publication requirements before use.

# Polling Analysis Writer

## What This Skill Does
Analyses poll or survey results and writes a clear, accurate, publication-ready explanation for a general audience — covering the headline finding, key subgroup breakdowns, methodology caveats, and what the numbers do and do not mean.

## When To Use This Skill
- A polling firm or research organisation has released survey results and you need to write them up quickly and accurately
- You want to check your draft poll write-up for errors in interpretation (particularly subgroup misuse)
- You have multiple polls on the same question and need to contextualise the latest against previous findings
- An editor needs a plain-language explainer of a complex survey methodology to accompany a polling story

## What You Need To Provide
**Required:** The poll results — key headline figures, subgroup figures if relevant, sample size, fieldwork dates, and polling organisation. The question(s) asked, verbatim if possible.
**Optional:** Previous poll figures on the same question; the commission source (who paid for the poll); the publication's audience register.

## How the Assistant Approaches This
1. Reviews the results for the five most common polling reporting errors: cherry-picking subgroups, ignoring margin of error, treating non-significant differences as meaningful, misrepresenting question wording, and omitting who commissioned the poll.
2. Writes a plain-language summary that leads with the headline finding and places it in context — comparison to previous polls, margin of error, and any relevant methodology caveats.
3. Flags any result in the data that appears to be a subgroup finding and warns if the subsample is too small to report reliably.

## Output Format
A structured analysis document in three parts: (1) Headline summary — two to four sentences suitable for use as the opening of a news article. (2) Key findings — bullet list of three to six findings, each with the figure and a one-line plain-language gloss. (3) Methodology and caveats — two to five sentences on sample size, margin of error, fieldwork dates, question wording issues, and commissioning source. Readability target: accessible to any adult reader. No statistical jargon without immediate plain-language explanation.

## Quality Criteria
- [ ] Headline summary leads with the most newsworthy finding, not the most flattering one for any party
- [ ] Uncertainty is stated only when supported by the sampling design and documented methodology
- [ ] Subgroup uncertainty, effective sample size and design are assessed; no universal cutoff
- [ ] Question wording is reproduced or summarised accurately
- [ ] Commissioning source is disclosed if known
- [ ] No difference is described as statistically established without an appropriate comparison and uncertainty analysis

## Example

### Synthetic example

Input: Online survey of 1,847 registered voters, 12–14 March 2026, fictional polling organization. A 38%, B 31%, C 18%, combined other/undecided/nonvoting 13%. Previous wave: A 36%, B 33%, C 17%. Subgroup aged 18–24 (203 respondents): A 29%, B 24%, C 34%. Sampling and weighting details are unavailable.

Output: In the latest survey A is at 38%, seven percentage points above B. In the previous wave the reported gap was three points. A rose two points and B fell two points. Whether the differences reflect actual changes in opinion cannot be assessed without comparable methodology and uncertainty estimates. Among the 203 younger respondents C has the largest reported share; avoid declaring a reliable lead without design-specific uncertainty. The combined 13% category cannot be described as undecided alone. Obtain full methodology and questionnaire before publication; do not invent sponsor or weighting details.

## Known Limitations
- This skill cannot assess whether the polling firm's weighting methodology is sound — that requires access to full methodology tables, which are often published separately. Always check the tables before writing up subgroup findings.
- The skill works from the figures provided. If the pollster has suppressed unfavourable subgroups or released only selected cross-tabs, the analysis will reflect only what was shared.
- International polling conventions vary. Margin-of-error guidance in this skill assumes a standard simple random sampling formula; complex weighted designs may have different effective sample sizes.

## Related Skills
- [statistics-explainer](../statistics-explainer/SKILL.md)
- [data-story-finder](../data-story-finder/SKILL.md)
- [dataset-summary-brief](../dataset-summary-brief/SKILL.md)
