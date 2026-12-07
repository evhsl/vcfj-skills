---
name: statistics-fact-checker
description: "Analyzes statistics used in a draft article and flags any that are misrepresented, lack context, use misleading framing, or require additional sourcing before publication."
status: pending-review
category: magazine-journalism
subcategory: fact-checking
version: 1.1
tags: [journalism, fact-checking, statistics, data, numeracy]
---

## VCFJ editorial safeguards (adaptation)

A claim is verified only against an inspected source and reproducible calculation where appropriate. Plausibility is not verification. Separate unverified, contradicted, verified and misleading claims. Never infer that an odds ratio is a risk ratio; report absolute risks if available. Causal interpretation depends on research design, assumptions, biases and evidence, not merely the randomized versus observational label. Do not substitute an unsourced approximation for an unverifiable number. Verify current source and definitions without inventing reports.

# Statistics Fact Checker

## What This Skill Does
Analyzes statistics used in a draft article and flags any that are misrepresented, lack context, use misleading framing, or require additional sourcing before publication.

## When To Use This Skill
- Your draft includes statistics from external reports, studies, or databases and you want a systematic check before publication
- A data point feels significant but you're not confident the framing is accurate or contextually honest
- You are an editor reviewing a data-heavy piece and want a fast assessment of numerical risk areas
- You want to catch common statistical errors — conflating correlation with causation, percentage vs. percentage-point confusion, cherry-picked baselines

## What You Need To Provide
**Required:** The specific statistics used in the article (quoted verbatim from the draft) along with their attributed sources; the story context
**Optional:** The full draft text; any known methodological notes about the data sources; the publication audience (general vs. technically literate)

## How the Assistant Approaches This
1. Reads each statistic and assesses whether the attributed source plausibly produces this type of data, and whether the statistic has been reproduced accurately (correct figure, correct unit, correct year)
2. Checks for common misrepresentation patterns: reversed causality presented as fact, relative vs. absolute risk conflation, percentage vs. percentage-point errors, non-representative sample presented as universal, outdated data, and inappropriate comparisons across different measurement methodologies
3. Flags missing context that would change how a reader interprets the statistic — base rate, sample size, margin of error, comparison period
4. For each flagged item, specifies the type of issue and the minimum correction or clarification needed
5. Closes with a "Next Step" note: which statistic to verify first (typically the highest-risk item or the one the story's argument depends on most), and whether claim-verification-checklist should be run on the full draft after statistical issues are resolved

## Output Format
Numbered list, one item per statistic. Each item: Statistic (exact quote) | Issue Type | Description of Problem | Recommended Fix (drawn from the Remediation Steps below). Issue Types: Unverified / plausible (source check required), Context Missing, Methodology Concern, Possible Misquote, Misleading Framing, or High Risk (do not publish without legal/editorial review). Followed by a brief Summary of overall statistical quality. Output ends with a "Next Step" note: which statistic to verify first and whether to run claim-verification-checklist on the full draft after statistics are cleared.

## Remediation Steps By Issue Type
The Recommended Fix for each statistic must be drawn from the following standard remediation pattern for its Issue Type. Each pattern is a short ordered list a reporter can follow without further interpretation.

**Unverified / plausible**
1. Identify the most authoritative public-record source document (e.g., Surgeon General report, peer-reviewed journal article, federal agency dataset) and add the year and page or table reference to the citation.
2. Confirm the figure has not been superseded by a more recent edition of the same source.
3. Mark as verified only after checking the exact claim against the source.

**Context Missing**
1. Name the missing context element (base rate, sample size, comparison period, denominator, or unit of measurement).
2. Add a clause or footnote that supplies that element in the same sentence or the sentence immediately following.
3. If the missing context would change the reader's interpretation materially (e.g., a percentage-point vs. percentage-change distinction), rewrite the sentence to make the comparison explicit.
4. Confirm the most recent data year covered by the source and add it to the sentence.

**Methodology Concern**
1. Identify the specific methodological weakness (self-report vs. objective measurement, undisclosed sample frame, retrospective vs. longitudinal design, varying inclusion criteria across reports).
2. Replace the figure with one from a stronger primary source if available (e.g., FTC annual reports for industry marketing spend instead of advocacy-group estimates).
3. If no stronger source exists, qualify the figure in-text: name the source, the year, and the methodological scope (e.g., "based on a 2024 industry watchdog estimate that excludes point-of-sale spending").
4. Add the source's full name and report year to the citation.

**Possible Misquote**
1. Pull the original source document and reproduce the exact figure, unit, and time frame.
2. If the article's figure differs from the original, correct the article to match.
3. If the original cannot be obtained before deadline, remove the claim unless a separately verified source supports the replacement.

**Misleading Framing**
1. Rewrite the sentence so that the framing matches the underlying measurement: risk ratio → report the ratio and absolute risks if available; distinguish odds ratios and hazard ratios; correlation → "associated with" not "causes"; selected baseline → state the baseline year and explain why.
2. Remove rhetorical intensifiers ("skyrocketed," "exploded," "doubled") unless the underlying figure supports them after relative-vs.-absolute correction.
3. Add a one-clause caveat naming the limitation the original framing concealed.

**High Risk**
1. Do not publish without naming the specific study or document, year of publication, and sample size.
2. Replace causal language ("leads to," "causes") with associative language ("is associated with," "correlated with") unless the evidence and design justify the causal claim.
3. Send the passage to legal/editorial review before publication regardless of how strong the verification becomes.
4. If the original source cannot be named or verified, remove the figure entirely — do not retain a vague version.

## Quality Criteria
- [ ] Every statistic in the provided draft is assessed — no omissions
- [ ] Issue types are correctly applied — not everything is flagged as high-risk
- [ ] Recommended fixes are specific and actionable, not generic ("needs more context" is insufficient; "needs the sample size and confidence interval" is correct)
- [ ] The skill correctly distinguishes between statistics that are wrong vs. statistics that are accurate but misleadingly framed
- [ ] Summary gives an accurate proportional picture of the draft's statistical quality
- [ ] Output includes at least one concrete next action the user can take immediately (verify the highest-risk statistic, apply the recommended fix, or run claim-verification-checklist)

## Example

### Synthetic example

Input: Fictional town reports a decline in recorded incidents from 200 to 150 while its population increases from 10,000 to 12,000. Draft: "Crime fell 25% thanks to the new mayor."

Output:
- Recorded incident count: (150−200)/200 = −25%, verified arithmetically against supplied figures only.
- Recorded incident rate per 1,000 residents: 20 versus 12.5, a 37.5% relative decline.
- "Crime" is broader than recorded incidents. Confirm offense definitions, time periods and reporting practices.
- "Thanks to the new mayor" is unsupported causal attribution. Remove or investigate separately.
- Source document and population estimates still require verification. Suggested wording: "According to the supplied figures, recorded incidents fell from 200 to 150."

## Known Limitations
- This skill assesses statistics based on general knowledge of common data sources and statistical methodology. It cannot access the specific study or database cited to verify the exact number — that verification requires the reporter to pull the original source.
- For statistics from highly specialized or proprietary datasets (industry market research, internal company data), the assistant may not be familiar with the specific methodology and will flag for verification rather than providing a confident assessment.
- This skill identifies statistical misrepresentation patterns but cannot resolve empirical disputes in contested scientific fields — where multiple peer-reviewed studies disagree, the brief will note the disagreement but cannot adjudicate it.
- Margin of error and confidence interval checks require the original study data; the skill flags when these should be added but cannot supply them.

## Related Skills
- [claim-verification-checklist](../claim-verification-checklist/SKILL.md)
- [source-credibility-brief](../source-credibility-brief/SKILL.md)
- [libel-check-brief](../libel-check-brief/SKILL.md)
