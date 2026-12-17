# Deliverable 2, Section 3: Implementation Notes


## Shortcuts I took to move fast

| Shortcut | Why it was fine for a prototype | Production answer |
|---|---|---|
| Read **CSV exports**, not the DHIS2 API | Same data staff use today; no credentials needed | Scheduled DHIS2 Web API extract (Part 3, #1) |
| Indicators calculated in **pandas** | Proves the method in hours | HealthOS Data Models (standard definitions) |
| **Repeated month labels:** kept the first row for each label, used the labels as given (D-01) | Simple, traceable rule until the likely cause (wrong labels) is confirmed | Confirm with the DHIS2 administrator, then correct the labels in the loader |
| **Performance = completeness only** (D-08) | It's what the brief defines and the data supports | Composite score agreed with the data unit |
| **GPS check** with approximate province centres (D-07) | Good enough to show the problem (70/117 fail) | Point-in-polygon check against official boundaries |
| **Simple hand-drawn chart**, static HTML (D-12) | No dependencies; works offline | Superset dashboard for analysts; HTML/PDF for print |
| **Only 6 automated tests**, for the core rules and formulas | Covers the parts most likely to corrupt a number silently | A test for every rule and metric, plus a reconciliation test (Part 3, #3) |

## What I would show in Week 3

**What works:**
- One command produces the full bulletin in seconds: key figures, the quarterly trend against targets, the top 10 facilities, causes of death, reporting performance and the district table.
- A data-quality report runs *before* any number is published. Each problem found comes with a recommended action.
- Every method decision is written down (`docs/6-decisions.md`), so the Ministry can challenge or change it.

**What is not working yet (and I would say so):**
- **ANC visits and maternal complications** are missing: they are not in this export. The bulletin needs them; ask the DHIS2 administrator for the data elements.
- **Reporting timeliness:** no submission dates in the export.
- **Month labels are unreliable.** January and March appear twice, and February and December never appear. The pattern matches a 30-day date step in the export, so all 12 months are probably there but mislabelled. Until the DHIS2 administrator confirms, Q1 and Q4 are marked partial and the top 10 is provisional (3 of 10 would change). It also means "Q3" may really cover August to October. The mortality rates hold either way (D-01).
- **Map (Health Atlas)** is held back: GPS coordinates are unreliable.
- **Facility tiers** conflict with names for 28 facilities. Rankings by tier wait for the master list to be corrected.
- Still **manual input** (CSV files), not yet connected to DHIS2.

What I would ask the data unit in that demo:
- "Does this match what you produce by hand?"
- "Which section would you use first?"
- "What is missing?"

## What I learned from building this

1. **Profile the data before trusting the tools.** Two problems would have silently corrupted the bulletin:
   - pandas reading "None" as missing, which hides the 63 facilities with no night-shift cover;
   - the repeated January and March labels, which would be double-counted, and which point to wrong month labels across the year.

   Neither shows up unless you look.
2. **The hard part is decisions, not code.**
   - What counts as "patient volume"?
   - Which quarter do you rank on?
   - What do you do with conflicting rows?

   These are judgement calls that need the client's agreement. So I wrote each one down with the reason and what would change it.
3. **Rates, not totals.** When months are missing or mislabelled, quarterly totals mislead. Rates per 1,000 births and deliveries per month stay comparable.
4. **Data quality is itself a finding for leadership:**
   - 77 of 117 facilities report below 80% completeness;
   - "Other" is the largest cause of neonatal death.

   Both tell the Director where the health information system needs investment, not only where babies are dying.
