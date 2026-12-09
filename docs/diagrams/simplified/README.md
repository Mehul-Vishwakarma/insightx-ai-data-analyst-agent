# Simplified Diagrams

These are shorter, easier-to-read versions of the six most complex diagrams. Each keeps the **same figure number** as the original, so you can swap them into the report without changing any caption.

| Figure | Original (complex) | Simplified | What got trimmed |
| --- | --- | --- | --- |
| **Figure 3.2** | `..\dfd-level1.png` | [`dfd-level1-simple.png`](dfd-level1-simple.png) | 9 processes → 4; 3 data stores → 1; 17 flows → 13 numbered flows |
| **Figure 3.3** | `..\component.png` | [`component-simple.png`](component-simple.png) | Services collapsed to 3 boxes + one shared DataFrame |
| **Figure 4.1** | `..\activity.png` | [`activity-simple.png`](activity-simple.png) | Long decision chain → 1 validation check + 1 tab switch |
| **Figure 4.2** | `..\sequence-ask.png` | [`sequence-ask-simple.png`](sequence-ask-simple.png) | 7 participants → 5; inner details replaced by one loop |
| **Figure 4.4** | `..\class.png` | [`class-simple.png`](class-simple.png) | Attributes dropped; only public methods kept, 7 classes |
| **Figure 7.1** | `..\trust-boundary.png` | [`trust-boundary-simple.png`](trust-boundary-simple.png) | 3 grouped rows instead of a full boundary drawing, one risk per row |

## Captions to use in Word

- **Figure 3.2:** Data Flow Diagram — Level 1
- **Figure 3.3:** Component and Deployment Overview
- **Figure 4.1:** Activity Diagram — Upload to Output
- **Figure 4.2:** Sequence Diagram — AI Question Answering
- **Figure 4.4:** Class Diagram
- **Figure 7.1:** Trust Boundary and Risk Map

## Re-render after editing

```powershell
$env:PUPPETEER_EXECUTABLE_PATH='C:\Program Files\Google\Chrome\Application\chrome.exe'
npx -y @mermaid-js/mermaid-cli@11 -i diagrams\simplified\activity-simple.mmd -o diagrams\simplified\activity-simple.png -b white -s 2
```

`PUPPETEER_EXECUTABLE_PATH` is required on this machine because Puppeteer has no `chrome-headless-shell` installed.

## Note on the trust map

Mermaid draws the **last-declared subgraph at the top/left**, so `trust-boundary-simple.mmd` declares its three blocks as 3‑2‑1 to display them as 1‑2‑3. A comment in the file says so — don't "fix" the order.
