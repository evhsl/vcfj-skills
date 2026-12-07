---
name: methodology-explainer
description: "Writes a plain-language explanation of a data journalism methodology — what data was used, where it came from, how it was processed, and what the analysis found — suitable for publication alongside a data story."
status: pending-review
category: data-journalism
subcategory: publishing
version: 1.0
tags: [methodology, transparency, data journalism, publication, editorial]
---

## VCFJ editorial safeguards (adaptation)

Describe only procedures actually carried out and documented. Never invent acquisition dates, row counts, exclusions, verification, software, definitions or availability of data/code. Explicitly flag contradictory inputs and unresolved methods. Distinguish completed waits from current waiting lists only if documentation supports that distinction. Explain calculation units, denominators, joins, exclusions and uncertainty. Preserve confidentiality and disclose sharing restrictions.

# Methodology Explainer

## What This Skill Does
Writes a plain-language explanation of a data journalism methodology — what data was used, where it came from, how it was processed, and what the analysis found — suitable for publication alongside a data story.

## When To Use This Skill
- You have completed a data analysis and need a methodology box or explainer to accompany the published article
- An editor requires a methodology statement for editorial transparency or legal protection
- You are preparing a data story for a publication that requires published methodologies as standard
- You want to write the methodology in language that non-specialist readers can understand, without omitting the detail that expert readers need

## What You Need To Provide
**Required:** A description of the data used (source, time period, scope). The analysis steps you performed (what you calculated, how you grouped or filtered data, any joins or merges with other datasets). The key findings. Any known limitations or caveats in the data or analysis.
**Optional:** How the data was obtained (FOI, open data, licensed); what software or tools were used; whether the data was independently verified; whether any external expert reviewed the methodology.

## How the Assistant Approaches This
1. Structures the methodology in the order a reader needs it: what data was used, how it was obtained, what was done with it, and what the results mean — followed by honest caveats.
2. Writes for two audiences simultaneously: the general reader who wants a short, reassuring summary that the journalism is solid, and the specialist reader who needs enough detail to reproduce or challenge the methodology.
3. Balances transparency with accessibility — avoids statistical jargon unless necessary, and always explains it when used.

## Output Format
A methodology statement of 300–500 words structured under four headings: Data Sources, How We Analysed It, What We Found, and Caveats and Limitations. Tone: clear, direct, confident but honest. Written in first-person plural ("we obtained," "we analysed") or third-person ("the analysis used"), according to publication style. No jargon unexplained.

## Quality Criteria
- [ ] Every data source is identified with institution name and time period
- [ ] The analysis steps are described in plain language that a non-statistician can follow
- [ ] At least one genuine limitation is disclosed — not a generic disclaimer
- [ ] The key finding is stated clearly and connected to the methodology
- [ ] The statement is short enough to be read alongside a news article (not an academic paper)

## Example

### Synthetic example

Input: Fictional hospital waiting records obtained via an information request, Q1 2019–Q3 2024. The journalist compared reported authority-level medians in Q3 2019 and Q3 2024 and divided the largest median by the smallest. Reported ratios: 1.4 and 2.2. Python used; no other verification documented.

Output: We compared authority-level median waiting times for the third quarters of 2019 and 2024 using records obtained through an information request. We divided the largest reported authority-level median by the smallest in each quarter. The supplied analysis reports a ratio of 1.4 in 2019 and 2.2 in 2024. The calculation was conducted in Python. Before publication, confirm coverage, the definition of waiting time, comparability of specialties, and the original values and code used for both ratios. The data provided do not establish effects on patient health. The acquisition date and data/code availability have not been supplied.

## Known Limitations
- This skill writes the methodology from the analysis description provided. If the analysis contained errors that are not disclosed in the input, the methodology statement will not flag them. The journalist is responsible for the accuracy of the underlying analysis.
- For highly technical analyses (regression models, machine learning, complex spatial joins), the plain-language summary may not provide sufficient detail for statistical experts to fully reproduce the work. A separate technical appendix may be needed for peer review or academic publication.
- First-person and passive-voice conventions differ by publication. The skill defaults to first-person plural ("we analysed") — adjust to match house style.

## Related Skills
- [statistics-explainer](../statistics-explainer/SKILL.md)
- [data-corrections-writer](../data-corrections-writer/SKILL.md)
- [data-footnote-writer](../data-footnote-writer/SKILL.md)
