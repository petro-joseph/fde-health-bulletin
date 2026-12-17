# Deliverable 4: Handover and Deployment


The goal is that handover is not a cliff. The Ministry team runs the bulletin from week 5, with Sand shadowing them rather than the other way round.

## The 3 things I would document for the MoH IT team

1. **Runbook: "Producing the quarterly bulletin"**
   - Step by step: when to run, how to run, how to read the data-quality report, and what to do when a check fails (who to contact, how to re-run).
   - Common failures and fixes: DHIS2 unreachable, a facility reports late, a server restart.
   - Written in English with key steps in Kinyarwanda, and tested by having an MoH officer follow it without help.
2. **Data dictionary and indicator definitions**
   - Every indicator: formula, numerator, denominator, source data element, target.
   - Every validation rule: what it checks, its severity and who owns the fix.
   - The **decision log** (why things are calculated the way they are), so future changes are deliberate.
3. **System guide: architecture and administration**
   - Where it runs, how it is deployed (container), credentials and who holds them, schedules, backups and monitoring.
   - How to add a new indicator or a new validation rule.
   - Who to escalate to at Sand (Central FDEs) after the engagement.

## Who needs training, and on what

| Who | Topics | Format |
|---|---|---|
| **Data unit officers** (bulletin owners) | Running the bulletin; reading and acting on the data-quality report; using the Superset dashboard; changing thresholds | **Train by doing:** they produce the week-5 bulletin with me shadowing, then the week-6 one alone |
| **MoH IT team** | Deployment, monitoring, backups, credentials, updating the system | Hands-on: rebuild the system from scratch on a test server using only the system guide |
| **District health information officers** | Reading their district's data-quality list; fixing data at source in DHIS2; why completeness matters | Short session per province, plus a one-page guide |
| **Director and programme managers** | Reading the bulletin: rates vs totals, partial quarters, quality flags; using it in review meetings | 30-minute briefing, then use it live in one review meeting |

I would also identify **one or two local champions** in the data unit and mentor them closely. They become the first line of support after Sand steps back.

## Exit criteria: how I know it is time to transition out

- [ ] The MoH team has produced **at least one quarterly bulletin end to end without Sand's help**, in **under 4 hours** of staff time.
- [ ] The bulletin's numbers are **reconciled** with the last manual bulletin; any differences are explained and signed off.
- [ ] Every open data-quality issue has a **named owner** in the Ministry.
- [ ] MoH IT has **redeployed the system from the documentation alone**.
- [ ] The runbook has been **used by someone other than its author**.
- [ ] A **support model is agreed**: Ministry first line, Sand second line, with escalation contacts.
- [ ] The **success metrics** (time saved, adoption) are measured and shared with the Director, and the next problem (B or C) is scoped.
