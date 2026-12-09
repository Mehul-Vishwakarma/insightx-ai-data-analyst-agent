# Diagrams - AI Data Analyst Agent

Mermaid sources and rendered PNGs for the AI Data Analyst Agent major project. Every diagram was derived from `app.py` and the corrected project report, so the set describes what the code actually does - a single Streamlit script with in-memory data and no database.

| # | Diagram | Kind | Source | Image |
| --- | --- | --- | --- | --- |
| 1 | Context Diagram (DFD Level 0) | Context | [`dfd-level0.mmd`](diagrams/dfd-level0.mmd) | [`dfd-level0.png`](diagrams/dfd-level0.png) |
| 2 | DFD Level 1 | DFD | [`dfd-level1.mmd`](diagrams/dfd-level1.mmd) | [`dfd-level1.png`](diagrams/dfd-level1.png) |
| 3 | Use Case Diagram | Behaviour | [`usecase.mmd`](diagrams/usecase.mmd) | [`usecase.png`](diagrams/usecase.png) |
| 4 | Component Diagram | Structure | [`component.mmd`](diagrams/component.mmd) | [`component.png`](diagrams/component.png) |
| 5 | Logical Data Model | Data | [`data-model.mmd`](diagrams/data-model.mmd) | [`data-model.png`](diagrams/data-model.png) |
| 6 | Sequence - Natural-Language Question | Behaviour | [`sequence-ask.mmd`](diagrams/sequence-ask.mmd) | [`sequence-ask.png`](diagrams/sequence-ask.png) |
| 7 | Sequence - SQL Lab Query | Behaviour | [`sequence-sql.mmd`](diagrams/sequence-sql.mmd) | [`sequence-sql.png`](diagrams/sequence-sql.png) |
| 8 | Activity Diagram | Behaviour | [`activity.mmd`](diagrams/activity.mmd) | [`activity.png`](diagrams/activity.png) |
| 9 | Class Diagram | Structure | [`class.mmd`](diagrams/class.mmd) | [`class.png`](diagrams/class.png) |
| 10 | Deployment Diagram | Infrastructure | [`deployment.mmd`](diagrams/deployment.mmd) | [`deployment.png`](diagrams/deployment.png) |
| 11 | State Diagram | Behaviour | [`state.mmd`](diagrams/state.mmd) | [`state.png`](diagrams/state.png) |
| 12 | Trust Boundary and Risk Map | Security | [`trust-boundary.mmd`](diagrams/trust-boundary.mmd) | [`trust-boundary.png`](diagrams/trust-boundary.png) |

---

## 1. Context Diagram (DFD Level 0)

The whole application as a single process, the two external entities it talks to, and the data that crosses the system boundary. Groq is optional: without an API key every non-AI feature still works.

![Context Diagram (DFD Level 0)](diagrams/dfd-level0.png)

```mermaid
%%{init: {"themeVariables": {"fontSize": "15px"}}}%%
flowchart LR
    User(["<b>User</b><br/>(External Entity)"])
    Sys(("<b>0.0</b><br/>AI Data Analyst<br/>Agent"))
    Groq(["<b>Groq API</b><br/>(External Entity - optional)"])

    User -- "CSV / XLSX file, question,<br/>chart choice, SQL, report type" --> Sys
    Sys -- "Metrics, answers, charts,<br/>query results, report" --> User
    Sys -- "Question prompt /<br/>report prompt" --> Groq
    Groq -- "Generated code /<br/>report text" --> Sys

    classDef entity fill:#0f172a,stroke:#020617,color:#ffffff,stroke-width:2px
    classDef process fill:#e0e7ff,stroke:#4338ca,color:#1e1b4b,stroke-width:2px
    class User,Groq entity
    class Sys process
```

## 2. DFD Level 1

Six processes, three data stores and the numbered flows between them. D1 is the Pandas DataFrame in process memory, D2 is <code>st.session_state</code> (chat history, latest report), and D3 is the transient DuckDB registration of the same frame. Nothing is written to disk.

![DFD Level 1](diagrams/dfd-level1.png)

```mermaid
%%{init: {"themeVariables": {"fontSize": "14px"}}}%%
flowchart TD
    U(["<b>User</b><br/>External Entity"])

    P1(("<b>1.0</b><br/>Upload &amp;<br/>Parse"))
    P2(("<b>2.0</b><br/>Overview &amp;<br/>Profiling"))
    P3(("<b>3.0</b><br/>Natural-Language<br/>Analysis (agent)"))
    P4(("<b>4.0</b><br/>Visualization<br/>(Plotly)"))
    P5(("<b>5.0</b><br/>SQL Execution<br/>(DuckDB)"))
    P6(("<b>6.0</b><br/>Executive<br/>Report"))

    D1[("<b>D1</b> | In-memory<br/>DataFrame")]
    D2[("<b>D2</b> | Session state<br/>chat | report")]
    D3[("<b>D3</b> | DuckDB table<br/>data (transient)")]

    G(["<b>Groq API</b><br/>External - optional"])
    U2(["<b>User</b><br/>(return flows)"])

    U -- "1. CSV / XLSX" --> P1
    P1 -- "2. Parsed DataFrame" --> D1
    P1 -- "3. Empty / read error" --> U2

    D1 -- "4. DataFrame" --> P2
    P2 -- "5. Metrics, preview,<br/>column info" --> U2

    U -- "6. Question / suggestion" --> P3
    D1 -- "7. Data context" --> P3
    P3 -- "8. Prompt, code, observations" --> G
    G -- "8. Code / reasoning" --> P3
    P3 -- "9. Q&amp;A messages" --> D2

    U -- "10. Chart choice" --> P4
    D1 -- "11. Data" --> P4
    P4 -- "12. Figure +<br/>statistical summary" --> U2

    U -- "13. SQL query" --> P5
    D1 -- "14. DataFrame" --> P5
    P5 -- "15. Register as data" --> D3
    P5 -- "16. Result table / CSV<br/>or SQL error" --> U2

    U -- "17. Report type" --> P6
    D1 -- "18. Shape, describe(),<br/>head(10)" --> P6
    P6 -- "19. Report prompt" --> G
    G -- "19. Report text" --> P6
    P6 -- "20. Stored report" --> D2
    P6 -- "21. Markdown / TXT<br/>download" --> U2

    D2 -- "22. Conversation" --> U2

    classDef entity fill:#0f172a,stroke:#020617,color:#ffffff,stroke-width:2px
    classDef process fill:#e0e7ff,stroke:#4338ca,color:#1e1b4b,stroke-width:2px
    classDef store fill:#cffafe,stroke:#0e7490,color:#083344,stroke-width:2px

    class U,U2,G entity
    class P1,P2,P3,P4,P5,P6 process
    class D1,D2,D3 store
```

## 3. Use Case Diagram

What the analyst can do and where the LLM sits. <i>Ask question</i> and <i>generate report</i> use the Groq actor; the remaining use cases run locally.

![Use Case Diagram](diagrams/usecase.png)

```mermaid
%%{init: {"themeVariables": {"fontSize": "15px"}}}%%
flowchart LR
    U(["<b>User</b><br/>analyst / student"])
    G(["<b>Groq API</b><br/>secondary actor"])

    subgraph Box["AI Data Analyst Agent"]
        UC1(["Upload CSV / XLSX"])
        UC2(["View dataset overview"])
        UC3(["Preview rows and columns"])
        UC4(["Ask question in English"])
        UC5(["Execute generated<br/>pandas code"])
        UC6(["Build visualization"])
        UC7(["Run SQL query"])
        UC8(["Generate executive report"])
        UC9(["Download results / report"])
        UC10(["Clear chat history"])
    end

    U --- UC1
    U --- UC2
    U --- UC3
    U --- UC4
    U --- UC6
    U --- UC7
    U --- UC8
    U --- UC9
    U --- UC10

    UC4 -. "&lt;&lt;include&gt;&gt;" .-> UC5
    UC5 -. "&lt;&lt;uses&gt;&gt;" .-> G
    UC8 -. "&lt;&lt;uses&gt;&gt;" .-> G

    classDef actor fill:#0f172a,stroke:#020617,color:#ffffff,stroke-width:2px
    classDef usecase fill:#e0e7ff,stroke:#4338ca,color:#1e1b4b,stroke-width:2px
    classDef boundary fill:#f8fafc,stroke:#a5b4fc,color:#312e81,stroke-width:1px
    class U,G actor
    class UC1,UC2,UC3,UC4,UC5,UC6,UC7,UC8,UC9,UC10 usecase
    class Box boundary
```

## 4. Component Diagram

One Streamlit UI in the browser, one Python process, and the libraries inside it. Note the single-process box: there is no separate API tier, worker or database service.

![Component Diagram](diagrams/component.png)

```mermaid
%%{init: {"themeVariables": {"fontSize": "14px"}}}%%
flowchart LR
    subgraph Client["Browser"]
        UI["<b>Streamlit UI</b><br/>Ask AI | Visualizations<br/>SQL Lab | AI Reports"]
    end

    subgraph Proc["Single Python process - streamlit run app.py"]
        UP["<b>Upload &amp; Overview</b><br/>st.file_uploader<br/>pd.read_csv / read_excel"]
        AG["<b>Ask AI</b><br/>LangChain pandas agent<br/>allow_dangerous_code=True"]
        VZ["<b>Visualizations</b><br/>Plotly Express<br/>6 chart types"]
        SQ["<b>SQL Lab</b><br/>DuckDB :memory:<br/>SELECT/WITH prefix check"]
        RP["<b>AI Reports</b><br/>ChatGroq prompt<br/>describe() + head(10)"]
        SS[("<b>st.session_state</b><br/>chat_history | latest_report")]
        DF[("<b>Pandas DataFrame</b><br/>in process memory")]
    end

    LLM["<b>Groq API</b><br/>ChatGroq (optional)"]

    UI -- "upload / interactions" --> UP
    UI -- "question" --> AG
    UI -- "chart choice" --> VZ
    UI -- "SQL text" --> SQ
    UI -- "report type" --> RP

    UP --> DF
    AG --> DF
    VZ --> DF
    SQ --> DF
    RP --> DF

    AG --> SS
    RP --> SS
    SS --> UI

    AG -. "HTTPS" .-> LLM
    RP -. "HTTPS" .-> LLM

    classDef ui fill:#e0e7ff,stroke:#4338ca,color:#1e1b4b,stroke-width:2px
    classDef comp fill:#eef2ff,stroke:#6366f1,color:#1e1b4b,stroke-width:2px
    classDef store fill:#cffafe,stroke:#0e7490,color:#083344,stroke-width:2px
    classDef ext fill:#0f172a,stroke:#020617,color:#ffffff,stroke-width:2px
    classDef grp fill:#f8fafc,stroke:#c7d2fe,color:#312e81,stroke-width:1px
    class UI ui
    class UP,AG,VZ,SQ,RP comp
    class SS,DF store
    class LLM ext
    class Client,Proc grp
```

## 5. Logical Data Model

The entities the running app actually holds. This is a session model, not a database schema: every entity lives in memory and disappears on restart, which is why there are no persistence constraints to draw.

![Logical Data Model](diagrams/data-model.png)

```mermaid
%%{init: {"themeVariables": {"fontSize": "14px"}}}%%
erDiagram
    SESSION ||--|| DATASET : "holds one uploaded file"
    DATASET ||--o{ COLUMN : "is described by"
    SESSION ||--o{ CHAT_MESSAGE : "keeps history"
    SESSION ||--o{ REPORT : "generates"
    SESSION ||--o{ QUERY_RESULT : "produces"

    SESSION {
        string session_id PK "Streamlit session, not persisted"
        string api_key_source "env, secrets or sidebar"
        string active_tab "Ask AI, Charts, SQL, Reports"
    }

    DATASET {
        string file_name
        string file_type "csv or xlsx"
        int rows
        int columns
        int missing_cells
        int duplicate_rows
        float size_bytes
    }

    COLUMN {
        string name
        string dtype
        int missing_values
        int unique_values
    }

    CHAT_MESSAGE {
        string role "user or assistant"
        text content
    }

    REPORT {
        string report_type
        text content
        string saved_as "Markdown or TXT"
    }

    QUERY_RESULT {
        text sql_text
        int row_count
        text csv_export
    }
```

## 6. Sequence - Natural-Language Question

The LangChain agent loop: prompt the model, execute the returned pandas code in-process, feed the observation back, and repeat until a final answer is produced. The <code>allow_dangerous_code=True</code> flag is why this loop is a security boundary.

![Sequence - Natural-Language Question](diagrams/sequence-ask.png)

```mermaid
%%{init: {"themeVariables": {"fontSize": "13px"}}}%%
sequenceDiagram
    autonumber
    actor U as User
    participant UI as Streamlit UI
    participant APP as app.py
    participant SS as Session state
    participant AG as Pandas agent
    participant LLM as Groq API
    participant PY as Python exec
    participant DF as DataFrame

    U->>UI: Type a question (or click a suggestion)
    UI->>APP: chat_input / pending_question
    APP->>SS: Append user message

    alt No GROQ_API_KEY or agent init failed
        APP-->>UI: Error: configure your Groq API key
    else Agent ready
        APP->>AG: invoke({input: question})
        loop Agent reasoning (generate, run, observe)
            AG->>LLM: Prompt + dataframe tool schema
            LLM-->>AG: Pandas / Python code
            AG->>PY: Execute generated code
            PY->>DF: Query or transform data
            DF-->>PY: Result
            PY-->>AG: Observation
        end
        AG-->>APP: Final answer text
        APP->>SS: Append assistant message
        APP-->>UI: Render answer in chat
    end
    UI-->>U: Answer with chat history preserved
```

## 7. Sequence - SQL Lab Query

DuckDB is opened in memory, the DataFrame is registered as <code>data</code>, the query runs, and the connection is closed on both the success and the error path. The SELECT/WITH check happens before execution.

![Sequence - SQL Lab Query](diagrams/sequence-sql.png)

```mermaid
%%{init: {"themeVariables": {"fontSize": "13px"}}}%%
sequenceDiagram
    autonumber
    actor U as User
    participant UI as Streamlit UI
    participant APP as app.py
    participant DDB as DuckDB
    participant DF as DataFrame

    U->>UI: Write SQL and click Execute
    UI->>APP: run_sql = true
    APP->>APP: Strip a trailing semicolon and test the prefix

    alt Query does not start with SELECT or WITH
        APP-->>UI: Error: only SELECT and WITH allowed
    else Prefix check passes
        APP->>DDB: connect(':memory:')
        APP->>DF: Pass df to register
        APP->>DDB: register('data', df)
        APP->>DDB: execute(query).df()
        alt Query succeeds
            DDB-->>APP: Result DataFrame
            APP->>DDB: close()
            APP-->>UI: Success, N rows, table + CSV download
            UI-->>U: Rendered result and download button
        else Query raises an exception
            DDB-->>APP: Exception
            APP->>DDB: close()
            APP-->>UI: SQL Error message
        end
    end
```

## 8. Activity Diagram

One end-to-end session: upload, overview, then the four tabs with their validation branches. Every branch terminates, so no path leaves the user without feedback.

![Activity Diagram](diagrams/activity.png)

```mermaid
%%{init: {"themeVariables": {"fontSize": "15px"}}}%%
flowchart TD
    S([Start]) --> A[Open the Streamlit app]
    A --> B[Upload a CSV or XLSX file]
    B --> C{File readable<br/>and non-empty?}
    C -- "No" --> E1([Show read / empty error])
    E1 --> Z([End])
    C -- "Yes" --> D[Compute overview metrics<br/>rows · columns · missing · duplicates]
    D --> F[Show preview and column information]
    F --> T{Which tab?}

    T -- "Ask AI" --> G{Groq agent ready?}
    G -- "No" --> G0([Show configure-key message])
    G0 --> Z
    G -- "Yes" --> G1[Agent plans and runs pandas code]
    G1 --> G2[Answer rendered in chat]
    G2 --> G3[Append to session history]
    G3 --> Z

    T -- "Visualizations" --> V1[Pick chart type and column]
    V1 --> V2{Suitable column<br/>for this chart?}
    V2 -- "No" --> V3([Info: no numeric /<br/>categorical columns])
    V3 --> Z
    V2 -- "Yes" --> V4[Render Plotly figure<br/>and statistical summary]
    V4 --> Z

    T -- "SQL Lab" --> Q1[Write a SQL query]
    Q1 --> Q2{Starts with<br/>SELECT or WITH?}
    Q2 -- "No" --> Q3([Reject query])
    Q3 --> Z
    Q2 -- "Yes" --> Q4[DuckDB registers data<br/>and executes the query]
    Q4 --> Q5{Execution OK?}
    Q5 -- "No" --> Q6([Show SQL error])
    Q6 --> Z
    Q5 -- "Yes" --> Q7[Show result table<br/>and CSV download]
    Q7 --> Z

    T -- "AI Reports" --> R1[Pick report type]
    R1 --> R2{Groq key set?}
    R2 -- "No" --> R3([Error: configure key])
    R3 --> Z
    R2 -- "Yes" --> R4["Send describe() and head(10)<br/>to the LLM"]
    R4 --> R5[Render report]
    R5 --> R6[Download as MD or TXT]
    R6 --> Z

    classDef term fill:#0f172a,stroke:#020617,color:#ffffff,stroke-width:2px
    classDef step fill:#e0e7ff,stroke:#4338ca,color:#1e1b4b,stroke-width:2px
    classDef decide fill:#fef3c7,stroke:#b45309,color:#3b2503,stroke-width:2px
    class S,Z,E1,G0,V3,Q3,Q6,R3 term
    class A,B,D,F,G1,G2,G3,V1,V4,Q1,Q4,Q7,R1,R4,R5,R6 step
    class C,T,G,V2,Q2,Q5,R2 decide
```

## 9. Class Diagram

Code-level responsibilities extracted from <code>app.py</code>. The single script is modelled as a facade over loader, overview, agent, chart, SQL and report helpers, plus the external libraries they call.

![Class Diagram](diagrams/class.png)

```mermaid
%%{init: {"themeVariables": {"fontSize": "14px"}}}%%
classDiagram
    direction LR

    class StreamlitApp {
        +render()
        +sidebar()
        +tabs()
    }

    class DataLoader {
        +load(file) DataFrame
        +checkEmpty(df) bool
        +formatBytes(size) str
    }

    class Overview {
        +metrics(df) dict
        +preview(df) DataFrame
        +columnInfo(df) DataFrame
    }

    class PandasAgent {
        +invoke(question) str
        +history list
    }

    class ChartBuilder {
        +numericColumns(df) list
        +categoricalColumns(df) list
        +build(chartType, column) Figure
    }

    class SqlEngine {
        +isReadOnly(sql) bool
        +execute(sql, df) DataFrame
    }

    class ReportGenerator {
        +buildPrompt(df, reportType) str
        +generate(df, reportType) str
    }

    class SessionStore {
        +chat_history list
        +latest_report str
        +clearChat()
    }

    class ChatGroq {
        +invoke(prompt) Message
    }

    class DuckDB {
        +connect()
        +register(name, df)
        +execute(sql)
        +close()
    }

    class PlotlyExpress {
        +histogram()
        +bar()
        +line()
        +scatter()
        +box()
        +pie()
    }

    StreamlitApp *-- DataLoader
    StreamlitApp *-- Overview
    StreamlitApp *-- PandasAgent
    StreamlitApp *-- ChartBuilder
    StreamlitApp *-- SqlEngine
    StreamlitApp *-- ReportGenerator
    StreamlitApp *-- SessionStore

    DataLoader --> Overview : dataframe
    PandasAgent ..> ChatGroq : question
    ReportGenerator ..> ChatGroq : prompt
    SqlEngine ..> DuckDB : SQL
    ChartBuilder ..> PlotlyExpress : figure
    PandasAgent ..> SessionStore : messages
    ReportGenerator ..> SessionStore : report
```

## 10. Deployment Diagram

Browser and one Streamlit server process, either on the user's machine or on Hugging Face Spaces. The only outbound network dependency is the optional Groq API; all data stays in RAM.

![Deployment Diagram](diagrams/deployment.png)

```mermaid
%%{init: {"themeVariables": {"fontSize": "15px"}}}%%
flowchart LR
    subgraph PC["User machine or Hugging Face Spaces"]
        B["<b>Web browser</b><br/>http://localhost:8501"]
        subgraph Host["Streamlit server"]
            S["<b>streamlit run app.py</b><br/>single process"]
            RT["<b>Python runtime</b><br/>pandas · numpy<br/>plotly · duckdb<br/>langchain + langchain-groq"]
            MEM[("<b>RAM only</b><br/>DataFrame · session_state<br/>no database, no disk store")]
        end
    end

    G["<b>Groq API</b><br/>HTTPS 443 (optional)"]

    B -- "HTTP / WebSocket" --> S
    S --> RT
    RT --> MEM
    RT -. "API request / response" .-> G

    NOTE["Uploaded data and chat history are lost<br/>when the process restarts"]

    classDef node fill:#e0e7ff,stroke:#4338ca,color:#1e1b4b,stroke-width:2px
    classDef store fill:#cffafe,stroke:#0e7490,color:#083344,stroke-width:2px
    classDef ext fill:#0f172a,stroke:#020617,color:#ffffff,stroke-width:2px
    classDef grp fill:#f8fafc,stroke:#c7d2fe,color:#312e81,stroke-width:1px
    classDef note fill:#fff7ed,stroke:#c2410c,color:#431407,stroke-width:1px
    class B,S,RT node
    class MEM store
    class G ext
    class PC,Host grp
    class NOTE note
```

## 11. State Diagram

The session lifecycle as the user moves between tabs and AI availability. Charts and SQL are reachable without a Groq key, so <i>AI unavailable</i> is a parallel state rather than a dead end.

![State Diagram](diagrams/state.png)

```mermaid
%%{init: {"themeVariables": {"fontSize": "15px"}}}%%
stateDiagram-v2
    [*] --> NoDataset
    NoDataset --> Loaded : CSV / XLSX parsed
    NoDataset --> LoadError : read fails or file empty
    LoadError --> [*]

    Loaded --> AIUnavailable : no GROQ_API_KEY
    Loaded --> AIReady : agent created
    AIUnavailable --> AIReady : key entered in sidebar

    AIReady --> Answering : question sent
    Answering --> AIReady : answer appended to history

    Loaded --> ChartReady : chart type and column chosen
    Loaded --> SqlResult : SELECT / WITH query executed
    Loaded --> ReportGenerating : generate report
    AIReady --> ReportGenerating : generate report
    ReportGenerating --> ReportReady : report stored in session

    ReportReady --> AIReady : next question
    ChartReady --> Loaded : change chart
    SqlResult --> Loaded : run another query

    note right of Loaded
        DataFrame held in process memory;
        nothing is persisted to disk
    end note

    note right of AIReady
        AI features need a Groq key;
        charts and SQL work without it
    end note
```

## 12. Trust Boundary and Risk Map

Where untrusted input crosses into the host: model output is executed as Python, raw rows are sent to a third-party API, and the SQL prefix check is a convenience guard rather than a sandbox.

![Trust Boundary and Risk Map](diagrams/trust-boundary.png)

```mermaid
%%{init: {"themeVariables": {"fontSize": "14px"}}}%%
flowchart LR
    Q["User question"] --> L1["<b>Groq LLM</b><br/>external, untrusted output"]
    L1 --> CODE["Generated Python /<br/>pandas code"]
    CODE --> EXEC["<b>In-process execution</b><br/>allow_dangerous_code=True"]
    EXEC --> DATA[("<b>DataFrame and<br/>process environment</b>")]
    EXEC --> ANS["Answer to user"]

    DF["describe() +<br/>first 10 rows"] --> L2["<b>Groq LLM</b><br/>report prompt"]
    L2 --> RPT["Report prose<br/>not mechanically verified"]
    RPT --> U2["Report to user"]

    SQL["User SQL text"] --> CHK{"Prefix check<br/>SELECT / WITH"}
    CHK -- "pass" --> DDB["<b>DuckDB :memory:</b>"]
    CHK -- "fail" --> REJ["Query rejected"]
    DDB --> RES["Result table"]

    R1["⚠ LLM output executes as code<br/>no sandbox and no isolation"]
    R2["⚠ Raw rows leave the host<br/>to a third-party API"]
    R3["⚠ Prefix check is not<br/>a SQL security control"]

    EXEC -.- R1
    L2 -.- R2
    CHK -.- R3

    classDef ext fill:#fee2e2,stroke:#b91c1c,color:#450a0a,stroke-width:2px
    classDef risk fill:#fff1f2,stroke:#be123c,color:#4c0519,stroke-width:2px,stroke-dasharray: 5 3
    classDef safe fill:#e0e7ff,stroke:#4338ca,color:#1e1b4b,stroke-width:2px
    classDef store fill:#cffafe,stroke:#0e7490,color:#083344,stroke-width:2px
    classDef step fill:#f8fafc,stroke:#94a3b8,color:#0f172a,stroke-width:1px
    class L1,L2,EXEC,DDB ext
    class R1,R2,R3 risk
    class Q,CODE,DF,SQL,RES,ANS,RPT,U2,REJ,CHK step
    class DATA store
```

---

## What these diagrams deliberately do not show

- **No database.** There is no table, migration or ORM anywhere in the source, so no ER schema of persisted tables is drawn. The data model is a session model and says so.
- **No separate backend service.** The report describes a logical flow, not deployed microservices; the component and deployment diagrams keep everything inside one Python process.
- **No unverified claims.** Chart paths, SQL behaviour and the agent configuration are taken from the source, not from screenshots or from the aspirational feature list.

## Rendering

```powershell
npx -y @mermaid-js/mermaid-cli@11 -i diagrams\<name>.mmd -o diagrams\<name>.png -b white -s 2
```

PNGs are rendered at scale 2 on a white background with the shared class palette: dark external entities, indigo processes, cyan data stores.

---

## 13. Extra diagrams (`diagrams/extra/`)

These five diagrams were added because the report needed them but they were not in the original set. Sources and PNGs are in [`diagrams/extra/`](diagrams/extra/) with a README.

| Figure | Diagram | Source | Image |
| --- | --- | --- | --- |
| 1.1 | Project Timeline (Gantt) | [`gantt.mmd`](diagrams/extra/gantt.mmd) | [`gantt.png`](diagrams/extra/gantt.png) |
| 1.2 | Development Methodology | [`methodology.mmd`](diagrams/extra/methodology.mmd) | [`methodology.png`](diagrams/extra/methodology.png) |
| 3.7 | DFD Level 2 — AI Q&A | [`dfd-level2-ai.mmd`](diagrams/extra/dfd-level2-ai.mmd) | [`dfd-level2-ai.png`](diagrams/extra/dfd-level2-ai.png) |
| 4.5 | Sequence — AI Report | [`sequence-report.mmd`](diagrams/extra/sequence-report.mmd) | [`sequence-report.png`](diagrams/extra/sequence-report.png) |
| 6.1 | Testing Workflow | [`test-workflow.mmd`](diagrams/extra/test-workflow.mmd) | [`test-workflow.png`](diagrams/extra/test-workflow.png) |

On this machine, rendering needs the installed Chrome because Puppeteer does not have `chrome-headless-shell`:

```powershell
$env:PUPPETEER_EXECUTABLE_PATH='C:\Program Files\Google\Chrome\Application\chrome.exe'
npx -y @mermaid-js/mermaid-cli@11 -i diagrams\extra\gantt.mmd -o diagrams\extra\gantt.png -b white -s 2
```

---

## 14. Simplified diagrams (`diagrams/simplified/`)

Shorter, easier-to-read versions of the six most complex diagrams. Same figure numbers as the originals, so they can be swapped in without touching any caption. See [`diagrams/simplified/README.md`](diagrams/simplified/README.md).

| Figure | Replaces | Simpler version | Trimmed |
| --- | --- | --- | --- |
| 3.2 | [`dfd-level1.png`](diagrams/dfd-level1.png) | [`dfd-level1-simple.png`](diagrams/simplified/dfd-level1-simple.png) | 9 processes → 4, 3 stores → 1 |
| 3.3 | [`component.png`](diagrams/component.png) | [`component-simple.png`](diagrams/simplified/component-simple.png) | Services collapsed to 3 boxes |
| 4.1 | [`activity.png`](diagrams/activity.png) | [`activity-simple.png`](diagrams/simplified/activity-simple.png) | One validation check, one tab switch |
| 4.2 | [`sequence-ask.png`](diagrams/sequence-ask.png) | [`sequence-ask-simple.png`](diagrams/simplified/sequence-ask-simple.png) | 7 participants → 5, one loop |
| 4.4 | [`class.png`](diagrams/class.png) | [`class-simple.png`](diagrams/simplified/class-simple.png) | Attributes dropped, 7 classes |
| 7.1 | [`trust-boundary.png`](diagrams/trust-boundary.png) | [`trust-boundary-simple.png`](diagrams/simplified/trust-boundary-simple.png) | Three grouped rows, one risk each |

The originals are kept so you can choose per figure. `trust-boundary-simple.mmd` declares its blocks 3‑2‑1 on purpose — Mermaid draws the last-declared subgraph first.
