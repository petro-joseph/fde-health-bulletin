# Deliverable 2: Solution Design and Architecture (Problem A)


**Goal:** turn a 40-hour manual process (DHIS2 Excel exports, then hand-built tables) into a repeatable process that the Ministry's data unit can run themselves in under 4 hours. That process should validate the data, calculate the bulletin and publish it.

## 1. Architecture

### 1.1 Prototype (what is built and working)

```mermaid
flowchart LR
    A["DHIS2 CSV exports<br/>(5 files)"] --> B["load.py<br/>fix types once"]
    B --> C["validate.py<br/>10 data-quality checks"]
    C --> R["Data-quality report<br/>(HTML)"]
    C --> D["metrics.py<br/>quarterly metrics<br/>on de-duplicated data"]
    D --> E["build.py<br/>HTML template"]
    E --> F["Quarterly Bulletin<br/>(HTML, printable, offline)"]
```

One command (`python src/build.py`) runs the whole flow in seconds.

### 1.2 Production target (6-week sprint and after)

```mermaid
flowchart LR
    subgraph Sources["Data sources"]
        S1["DHIS2<br/>(monthly aggregate)"]
        S2["Later: OpenMRS,<br/>HealthTrack, CommCare"]
    end
    subgraph Pipeline["Sand HOS pipeline (scheduled)"]
        P1["Extract<br/>DHIS2 Web API,<br/>read-only"]
        P2["Validate<br/>data-quality rules"]
        P3["Transform<br/>HealthOS Data Models"]
        P4[("Analytics<br/>database")]
    end
    subgraph Outputs["Outputs"]
        O1["Analytics Template Toolkit<br/>(Superset bulletin dashboard)"]
        O2["Printable bulletin<br/>(HTML / PDF)"]
        O3["Health Atlas<br/>(facility map,<br/>once GPS verified)"]
        O4["Data-quality report<br/>to facility and district owners"]
    end
    S1 --> P1 --> P2 --> P3 --> P4
    S2 -.-> P1
    P2 --> O4
    P4 --> O1
    P4 --> O2
    P4 --> O3
```

How the prototype maps to production:

| Prototype step | Production step | What changes |
|---|---|---|
| CSV exports in `data/` | DHIS2 Web API extract, scheduled after the monthly reporting deadline | No manual export. Read-only credentials |
| `validate.py` | Same rules, run on every load; results sent to data owners | Rules become shared Sand patterns |
| `metrics.py` (pandas) | HealthOS Data Models (standard transformations) | Use Sand's standard indicator definitions instead of custom code |
| HTML bulletin | Superset dashboard from the Analytics Template Toolkit, plus the HTML/PDF for print and offline | Interactive for analysts, printable for leadership |

## 2. Sand products I would use, and why

| Product | Use in this solution | Why |
|---|---|---|
| **Analytics Template Toolkit (Superset)** | The bulletin dashboard: key figures, trends, top facilities | Pre-built reporting templates, so we don't design dashboards from scratch. Superset is open-source, so the Ministry can run it without licence costs |
| **HealthOS Data Models** | Standard transformations: indicator definitions such as neonatal mortality per 1,000 live births | The same definitions across countries mean the numbers are comparable and the work is reusable |
| **Health Atlas** | Map of facilities by mortality and reporting completeness | Situational awareness by district. **Blocked until GPS is fixed:** 70 of 117 coordinates fail the province check (D-07) |
| **Health Insight Engine** | *Later, not in this sprint:* alerts such as "a district's mortality rose for 2 quarters" | Valuable once the data is trusted. Alerts on bad data would erode trust |
| **Health Outcome Tracker** | *Not used for Problem A* | It is patient-level; the bulletin is aggregate. Relevant to Problem C (TB/HIV) |

## 3. What I built custom, and why

| Custom piece | Why custom |
|---|---|
| **Data-quality checks** (`validate.py`) | The sample data showed problems specific to this export: unreliable month labels, "None" read as missing, tier and GPS conflicts. These rules should be contributed back as reusable Sand patterns (*gravel road → paved road*) |
| **Bulletin metrics** (`metrics.py`) | For the prototype only: to prove the method in days, without access to the HealthOS Data Models. In production, replace with the standard models wherever they exist |
| **Static HTML bulletin** (`build.py`) | Works offline, prints, and can be emailed. That suits leadership and districts with unreliable power and internet (D-12). Superset is the interactive version; the HTML is the printable one |

## 4. Build vs buy

| Component | Decision | Reason |
|---|---|---|
| Data source | **Use existing:** DHIS2 | Already the national system. Never duplicate data entry |
| Extraction | **Use existing:** DHIS2 Web API | Standard, documented API. No custom scraping |
| Validation rules | **Build** (then share as Sand patterns) | Rules are specific to each country's data. Small Python, easy to hand over |
| Transformations | **Use Sand:** HealthOS Data Models | Standard definitions; custom pandas only for the prototype |
| Storage | **Use existing:** the HOS analytics database (PostgreSQL database assumed) | No new infrastructure for the Ministry to maintain |
| Dashboard | **Use Sand:** Analytics Template Toolkit on Superset | Pre-built, open-source, no licence cost |
| Printable bulletin | **Build** (small HTML template) | Tiny, offline-friendly, and it replaces the Word/Excel document staff produce today |
| Scheduling | **Use existing:** the HOS pipeline scheduler, or cron on an MoH server | Simple; no new tool to learn |
| Maps | **Use Sand:** Health Atlas | Only after coordinates are verified |

## 5. Assumptions in this design
- Sand's HOS includes an analytics database and a pipeline scheduler. Their exact names and form are to be confirmed with Central FDEs.
- Read-only DHIS2 API access can be granted to Sand (validate in week 2).
- The Ministry can host the solution, or allows an approved cloud within data-sovereignty rules.
- Aggregate data only: no patient-level data is needed for the bulletin, which keeps privacy risk low.
