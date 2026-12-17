# Deliverable 1: Problem Decomposition and Scoping


## Section 1: Discovery Process

### 1.1 Who I would talk to in Week 1, and what I would ask

My aim for week 1: understand which **decisions** are hard today, then trace each one back to the data, and the data back to its source.

**Being realistic about access.** In my experience with government clients, access comes through the sponsor. Senior staff travel often, district officers are far from headquarters, and field visits need approval, transport and budget. So week 1 focuses on the people inside the Ministry, and I ask the Director to introduce me to them. Problem A also helps here: everyone it depends on works at headquarters.

**Week 1, must do (all at the Ministry):**

| When | Who | Why them | Key questions |
|---|---|---|---|
| Day 1 | **The Director** (sponsor) | Owns the agreement with Sand (MoU). Defines success and opens doors | "What is a decision you had to make recently without the data you needed?" "In 6 weeks, what would make you say this was worth it?" "Could you introduce me to the people who produce the bulletin and run DHIS2?" |
| Day 1 | **Sand country team** (Solutions Manager, Country Director, other FDE, Operations Specialist) | Knows what was promised and what access already exists | "What does the MoU commit us to?" "Which relationships and data access do we already have?" "What has been tried before?" |
| Days 2-4 | **The data unit staff who compile the Quarterly Bulletin** | They spend the 40 hours a month and know where the pain is. My most important week-1 relationship: I sit with them, not just interview them | "Show me how you made the last bulletin." "Which step takes longest?" "What do you fix by hand?" |
| Days 2-3 | **The DHIS2 administrator** | Controls data access and knows the data flow | "How does a facility report reach DHIS2?" "Can we get read-only access to the data (API)?" "Where are the known gaps?" |
| Day 5 | **Playback to the Director** | Confirm the problem before building | What I saw, 3 problem options, my recommendation. Agree the 6-week target and who in the Ministry will own the bulletin. |

**If possible, in weeks 1-3 (when people are available):**

| Who | How | What I want to learn |
|---|---|---|
| **Programme managers** (maternal and newborn health, TB, HIV, immunisation) | When they are in the office, with the Director's introduction | Which indicators they use, and which numbers they don't trust |
| **The Ministry's IT team** | Short meeting at headquarters | Where the tool can be hosted, and the security and data-protection rules |
| **District data officers** | Phone or WhatsApp, or when they come to headquarters for meetings | How the monthly report is filled and sent, and what happens when power or network is down |
| **A facility visit** | Only by joining a trip that is already planned (for example a supervision visit) | How the paper register becomes the monthly report |

### 1.2 Patterns I would look for when decomposing "our data is a mess"

"Our data is a mess" usually means "we don't trust the numbers enough to act on them". I would sort every complaint into one of these buckets:

| Pattern | Question it answers | Example in this scenario |
|---|---|---|
| **Timeliness** | Does data arrive in time for the decision? | DHIS2 data arrives with a 2-3 week delay |
| **Completeness** | Are all facilities reporting? | 175 paper-only facilities; missing monthly reports |
| **Accuracy / consistency** | Do the numbers agree? | In the sample data, the month labels look wrong: January and March appear twice with different values, and February and December never appear |
| **Fragmentation** | Can records be linked across systems? | DHIS2, HealthTrack, OpenMRS, CommCare and Excel have no shared facility or patient ID |
| **Definitions** | Is an indicator calculated the same way everywhere? | Different denominators for mortality rates |
| **Manual process** | How much depends on people copying data? | A 40-hour Excel bulletin, often depending on one or two people |
| **Use** | Is anyone acting on the data? | Reports are produced but not linked to a decision or an owner |
| **Infrastructure** | Can the data physically move? | 4-6 hours of power a day in rural areas; spotty 3G/4G |

Then I would ask, for each bucket: is this a **data** problem, a **process** problem, or a **decision/ownership** problem? Each needs a different fix.

### 1.3 What I would observe directly (not just hear about)

All of these can be done at headquarters in week 1:
- **Sit with the staff who compile the bulletin** while they build it. Time each step and count the manual copy-paste and fix-ups. This gives a real baseline for the "40 hours".
- **Open the actual DHIS2 exports and the Excel workbook.** Look at the formulas, the hidden manual corrections and last quarter's bulletin.
- **Profile a sample of the data myself** (row counts, repeated rows, months covered, value ranges). On the sample data I found month labels that look wrong (two months repeated, two never used), facility types that conflict with their names, GPS points that don't match provinces, and text values ("None") that tools read as missing.
- **Look at DHIS2's own reporting-rate screens** to see which facilities report late or not at all, without needing to travel.

If the opportunity comes up later: attend a programme review meeting to see which numbers are actually used in decisions, and watch a facility fill its monthly report.

## Section 2: Problem Selection

### 2.1 Which problem I would solve in a 6-week sprint, and why

**I would choose Problem A: automate the Quarterly Health Bulletin.**

| | A: Quarterly Bulletin | B: Real-time facility status | C: TB/HIV unified view |
|---|---|---|---|
| Data already exists? | Yes, in DHIS2 | No. Real-time data does not exist (2-3 week delay, 175 paper facilities) | Yes, but in separate systems with no shared patient ID |
| Can we prove value in 6 weeks? | Yes. 40 hours/month saved is easy to measure | Hard. Needs new data collection at facilities first | Hard. Needs patient matching, data-sharing agreements and privacy approvals |
| Risk | Low | High (infrastructure, power, connectivity) | High (sensitive patient-level HIV data) |
| Fits Sand's products? | Analytics Template Toolkit (Superset), HealthOS Data Models, Health Atlas | Health Atlas, Insight Engine (later) | Health Outcome Tracker (later) |
| Builds a foundation? | Yes. The pipeline and data checks are reused for B and C | Partly | Partly |

Why A:
1. **Fast, visible value.** The Ministry feels the pain every quarter. Saving 40 hours a month is a result the Director can repeat to the Minister.
2. **It earns trust.** A first win makes the harder problems (B and C) easier to get approved and supported.
3. **It builds the foundation.** A clean, validated DHIS2 pipeline with data-quality checks is the base that B and C both need.
4. **It supports the main priority.** The bulletin includes maternal and newborn indicators, so it gives leaders regular situational awareness on maternal and neonatal mortality.

B and C are not dropped. They become the next phase, and I would use the 6 weeks to prepare them (for example, start the data-sharing conversation for C).

### 2.2 The specific, measurable outcome I will deliver

By the end of week 6:
- The Ministry's data unit produces the quarterly bulletin **themselves**, by running one process, in **under 4 hours instead of 40**.
- The bulletin covers the same content as today:
  - the top 10 facilities by volume;
  - maternal and newborn indicators;
  - facility performance (reporting completeness, timeliness);
  - quarter-on-quarter trends.
- It adds a **data-quality section**: which facilities did not report, repeated or mislabelled records, and values that fail checks.
- Its numbers **match the last manually produced bulletin**, or every difference is explained.

### 2.3 Out of scope (for this sprint)

- Real-time facility status (Problem B) and the TB/HIV unified view (Problem C).
- Digitising the 175 paper-only facilities.
- Fixing or replacing HealthTrack, or integrating OpenMRS and CommCare directly.
- Fixing data at the source. We **flag** problems and report them to the data owners; we do not change facility records.
- New indicators beyond the current bulletin (except the data-quality section).
- AI or predictive alerts (Health Insight Engine). A good candidate for later.

### 2.4 Key assumptions to validate in week 2

| Assumption | How I would check it |
|---|---|
| We can get read-only access to DHIS2 (API, or at least the same exports staff use today) | Request from the DHIS2 administrator in week 1; confirm in week 2 |
| Indicator definitions are written down and agreed | Review last 2 bulletins with the data unit; write a short data dictionary they sign off |
| The 40 hours/month figure is accurate | Time the compiler during week 1-2 |
| The last 2 manual bulletins and their source files are available | Ask the compiler; needed to test our numbers against theirs |
| We are allowed to host the tool (MoH server or approved cloud), within data-protection and data-sovereignty rules | MoH IT and Sand Ops |
| The quality issues seen in the sample (e.g., wrong month labels) come from the export, not from DHIS2 itself | Compare one export with DHIS2 directly, together with the DHIS2 administrator |
| There is a named MoH owner for the bulletin after handover | Agree with the Director in the week 1 playback |

### 2.5 Success metric

- **Primary: time to produce the bulletin.** Today about 40 hours a month; target **under 4 hours** (a 90% reduction), measured on the first real quarter produced with the tool.
- **Accuracy:** 100% of indicators reconciled with the last manual bulletin, with any differences explained.
- **Adoption:** the next official bulletin is produced by MoH staff using the tool, without Sand doing it for them.
- **Data quality made visible:** the number of facilities with missing or failed reports is shown each quarter, so it can be tracked and reduced.

### 2.6 Fallback plan

| If... | Then... |
|---|---|
| DHIS2 API access is delayed | Work from the same Excel/CSV exports staff use today. Same value, and the API connection comes later |
| Teams disagree on indicator definitions | Ship the sections that are agreed first (e.g., top facilities and maternal indicators). Keep the disputed ones manual and escalate through the Director |
| Data quality is too poor for some indicators | Publish them with clear quality flags and completeness rates, rather than hiding them. This makes the problem visible to leadership |
| Hosting approval is slow | Run the tool on an MoH laptop or server as a scheduled job that produces the HTML/PDF bulletin |
| Everything is harder than expected | Minimum deliverable: a validation script plus a pre-built template that at least halves the 40 hours, with a clear plan for the rest |

### 2.7 Six-week plan (summary)

| Week | Focus |
|---|---|
| 1 | Discovery and playback to the Director |
| 2 | Validate assumptions; get data access; agree indicator definitions |
| 3 | Working prototype on real data; demo to the data unit and Director |
| 4 | Iterate on feedback; run in parallel with the manual process and reconcile numbers |
| 5 | Harden (hosting, scheduling, error handling); train the data unit |
| 6 | MoH team produces the bulletin themselves; handover and plan for Problems B and C |
