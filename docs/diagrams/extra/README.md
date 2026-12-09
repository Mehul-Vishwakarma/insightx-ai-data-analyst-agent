# Extra Diagrams — previously missing from the report

These diagrams were created because the project report needed them but they did not exist in `diagrams\`. Each one has a Mermaid source (`.mmd`) and a rendered PNG (`.png`) at scale 2 on a white background, matching the style of the original 12 diagrams.

| Figure | Diagram | Source | Image | Insert in section |
| --- | --- | --- | --- | --- |
| **Figure 1.1** | Project Timeline (Gantt chart) | [`gantt.mmd`](gantt.mmd) | [`gantt.png`](gantt.png) | 1.3 Aim and Objectives / Methodology |
| **Figure 1.2** | Development Methodology (SDLC) | [`methodology.mmd`](methodology.mmd) | [`methodology.png`](methodology.png) | 1.3 / new section 1.7 Methodology |
| **Figure 3.7** | DFD Level 2 — AI Q&A process | [`dfd-level2-ai.mmd`](dfd-level2-ai.mmd) | [`dfd-level2-ai.png`](dfd-level2-ai.png) | 3.2 Data Flow |
| **Figure 4.5** | Sequence — AI Report generation | [`sequence-report.mmd`](sequence-report.mmd) | [`sequence-report.png`](sequence-report.png) | 4.6 AI Report Module |
| **Figure 6.1** | Testing Workflow | [`test-workflow.mmd`](test-workflow.mmd) | [`test-workflow.png`](test-workflow.png) | 6.2 Recommended Functional Test Plan |

## Captions to type in Word

- **Figure 1.1:** Project Timeline (Gantt Chart)
- **Figure 1.2:** Development Methodology
- **Figure 3.7:** Data Flow Diagram — Level 2 (AI Question Answering)
- **Figure 4.5:** Sequence Diagram — AI Report Generation
- **Figure 6.1:** Testing Workflow

## Why each one was missing

| Diagram | Why the report needs it |
| --- | --- |
| Gantt chart | Standard requirement for a major project report; shows the project schedule. |
| Methodology | Shows the SDLC followed: requirements → design → implementation → testing → deployment → documentation. |
| DFD Level 2 | Chapter 3 only had DFD Levels 0 and 1; the AI Q&A process had no detailed decomposition. |
| Sequence — Report | The report module was described in text but had no sequence diagram, unlike the Ask-AI module. |
| Test workflow | Chapter 6 is a test plan; the workflow shows how each test is run and recorded. |

## Re-render after editing a `.mmd`

```powershell
$env:PUPPETEER_EXECUTABLE_PATH='C:\Program Files\Google\Chrome\Application\chrome.exe'
npx -y @mermaid-js/mermaid-cli@11 -i diagrams\extra\gantt.mmd -o diagrams\extra\gantt.png -b white -s 2
```

The `PUPPETEER_EXECUTABLE_PATH` line is required on this machine because Puppeteer uses the installed Chrome instead of downloading `chrome-headless-shell`.
