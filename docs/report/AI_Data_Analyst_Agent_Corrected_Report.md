# AI Data Analyst Agent
## Major Project Report

**Shri Ram Institute of Technology**  
Jabalpur, Madhya Pradesh  
Department of Artificial Intelligence and Machine Learning

**Degree:** Bachelor of Technology in Artificial Intelligence and Machine Learning  
**Candidates:**
- Ayush Jaiswal - 0205AL231014
- Mehul Vishwakarma - 0205AL231033
- Mahima Barman - 0205AL231030

**Project Guide:** Prof. Siddharth Dutt Choubey  
**Head of Department:** Mr Kahendra Kumar Rai  
**Academic session:** To be confirmed by the project team  
**Report prepared:** 3 December 2026

> Academic session and institutional signatures require confirmation. Test results and dataset findings are not invented; the test plan is marked as not run.

## CANDIDATES' DECLARATION

Draft for team review: retain and sign these statements only if they are true.

We, the undersigned candidates, declare that the Major Project Report entitled "AI Data Analyst Agent" is submitted to Shri Ram Institute of Technology, Jabalpur, Department of Artificial Intelligence and Machine Learning, in partial fulfillment of the requirements for the Bachelor of Technology degree in Artificial Intelligence and Machine Learning.

We confirm that the report describes the project implementation and its limitations as accurately as we can establish. Sources consulted have been acknowledged. We understand that the report should be signed only after the team has reviewed the final text, verified the project facts, and completed the required testing and submission checks.

Place: Jabalpur

Date: ______________________________

Ayush Jaiswal (0205AL231014)   Signature: ______________________________

Mehul Vishwakarma (0205AL231033)   Signature: ______________________________

Mahima Barman (0205AL231030)   Signature: ______________________________

## CERTIFICATE

For authorized institutional completion only. This page is not an approval; the guide, Head of Department, and examiners must verify the work and sign it themselves.

This is to certify that the Major Project Report entitled "AI Data Analyst Agent," submitted by the candidates listed below from the Department of Artificial Intelligence and Machine Learning, Shri Ram Institute of Technology, Jabalpur, has been reviewed as required by the institute. The project work is submitted in partial fulfillment of the requirements for the Bachelor of Technology degree in Artificial Intelligence and Machine Learning.

| Role | Name | Signature / Date |
| --- | --- | --- |
| Project Guide | Prof. Siddharth Dutt Choubey | ______________________________ |
| Head of Department | Mr Kahendra Kumar Rai | ______________________________ |
| Internal Examiner | To be assigned by institute | ______________________________ |
| External Examiner | To be assigned by institute | ______________________________ |

## ACKNOWLEDGEMENT

We express our appreciation to Shri Ram Institute of Technology, Jabalpur, and the Department of Artificial Intelligence and Machine Learning for the academic setting in which this project was undertaken. We thank our project guide, Prof. Siddharth Dutt Choubey, for guidance, and the Head of Department, Mr Kahendra Kumar Rai, for departmental support. We also acknowledge the maintainers of the open-source libraries and services referenced in this report. The project team should edit this section if it does not accurately reflect the support received.

The Project Team

## ABSTRACT

AI Data Analyst Agent is a Python web application intended to make basic dataset exploration accessible through a browser. The current implementation is a single Streamlit application. It accepts CSV and XLSX uploads, reads the data into a Pandas DataFrame, displays basic record and column statistics, and provides a preview and column-information panel. When a Groq API key is configured, a LangChain Pandas DataFrame agent accepts natural-language questions. Additional tabs provide Plotly visualizations, SQL queries through an in-memory DuckDB connection, and an LLM-generated report that can be downloaded as Markdown or plain text.

This report describes only behavior supported by inspection of the supplied application source and dependency manifest. The project does not train or fine-tune a machine-learning model, perform a train/validation/test split, or calculate classification metrics. No dataset or executed test evidence was supplied for this report, so it makes no dataset-specific findings and does not claim that test cases passed. The report also records important limitations: the report-generation prompt receives descriptive statistics and only the first ten rows, AI outputs may be inaccurate, uploaded information may be sent to an external model service, and the Pandas agent is configured with dangerous code execution enabled. The model identifier in source and the model name in the README differ and require verification before release.

Keywords: data analysis, Streamlit, Pandas, DuckDB, Plotly, LangChain, Groq, natural-language interface

## TABLE OF CONTENTS

- [CANDIDATES' DECLARATION](#candidates-declaration)
- [CERTIFICATE](#certificate)
- [ACKNOWLEDGEMENT](#acknowledgement)
- [ABSTRACT](#abstract)
- [LIST OF ABBREVIATIONS](#list-of-abbreviations)
- [CHAPTER 1 - INTRODUCTION](#chapter-1-introduction)
  - [1.1 Background](#11-background)
  - [1.2 Problem Statement](#12-problem-statement)
  - [1.3 Aim and Objectives](#13-aim-and-objectives)
  - [1.4 Scope](#14-scope)
  - [1.5 Out of Scope](#15-out-of-scope)
  - [1.6 Report Organization](#16-report-organization)
- [CHAPTER 2 - REQUIREMENTS AND FEASIBILITY](#chapter-2-requirements-and-feasibility)
  - [2.1 Stakeholders and Users](#21-stakeholders-and-users)
  - [2.2 Functional Requirements](#22-functional-requirements)
  - [2.3 Non-Functional Requirements and Constraints](#23-non-functional-requirements-and-constraints)
  - [2.4 Technical Feasibility](#24-technical-feasibility)
  - [2.5 Economic and Operational Feasibility](#25-economic-and-operational-feasibility)
- [CHAPTER 3 - SYSTEM DESIGN](#chapter-3-system-design)
  - [3.1 High-Level Architecture](#31-high-level-architecture)
  - [3.2 Data Flow](#32-data-flow)
  - [3.3 Data Handling and Trust Boundaries](#33-data-handling-and-trust-boundaries)
  - [3.4 Design Limitations](#34-design-limitations)
- [CHAPTER 4 - IMPLEMENTATION](#chapter-4-implementation)
  - [4.1 Technologies](#41-technologies)
  - [4.2 Upload and Overview Module](#42-upload-and-overview-module)
  - [4.3 Natural-Language Question Module](#43-natural-language-question-module)
  - [4.4 Visualization Module](#44-visualization-module)
  - [4.5 SQL Module](#45-sql-module)
  - [4.6 AI Report Module](#46-ai-report-module)
  - [4.7 Dependency and Documentation Consistency](#47-dependency-and-documentation-consistency)
- [CHAPTER 5 - OPERATION AND USER GUIDE](#chapter-5-operation-and-user-guide)
  - [5.1 Prerequisites](#51-prerequisites)
  - [5.2 Installation and Launch](#52-installation-and-launch)
  - [5.3 Basic Workflow](#53-basic-workflow)
  - [5.4 Error Handling and Safe Use](#54-error-handling-and-safe-use)
- [CHAPTER 6 - TESTING AND EVALUATION](#chapter-6-testing-and-evaluation)
  - [6.1 Testing Status](#61-testing-status)
  - [6.2 Recommended Functional Test Plan](#62-recommended-functional-test-plan)
  - [6.3 Appropriate Evaluation Measures](#63-appropriate-evaluation-measures)
  - [6.4 Evidence to Add After Testing](#64-evidence-to-add-after-testing)
- [CHAPTER 7 - RESULTS AND DISCUSSION](#chapter-7-results-and-discussion)
  - [7.1 Results Supported by Source Inspection](#71-results-supported-by-source-inspection)
  - [7.2 Evidence and Screenshot Mismatch](#72-evidence-and-screenshot-mismatch)
  - [7.3 Interpretation](#73-interpretation)
- [CHAPTER 8 - CONCLUSION AND FUTURE WORK](#chapter-8-conclusion-and-future-work)
  - [8.1 Conclusion](#81-conclusion)
  - [8.2 Limitations](#82-limitations)
  - [8.3 Future Enhancements](#83-future-enhancements)
  - [8.4 Final Note](#84-final-note)
- [REFERENCES](#references)
- [APPENDIX A - USER MANUAL](#appendix-a-user-manual)
  - [A.1 Configure and Start](#a1-configure-and-start)
  - [A.2 Use the Application](#a2-use-the-application)
  - [A.3 Troubleshooting](#a3-troubleshooting)
- [APPENDIX B - SUBMISSION CONFIRMATION CHECKLIST](#appendix-b-submission-confirmation-checklist)
- [COMPARISON WITH ORIGINAL REPORT](#comparison-with-original-report)
- [EXACT IMPROVEMENTS REQUIRED IN THE ORIGINAL REPORT](#exact-improvements-required-in-the-original-report)

## LIST OF ABBREVIATIONS

| Abbreviation | Meaning |
| --- | --- |
| AI | Artificial Intelligence |
| API | Application Programming Interface |
| CSV | Comma-Separated Values |
| DataFrame | Tabular data structure used by Pandas |
| LLM | Large Language Model |
| SQL | Structured Query Language |
| UI | User Interface |
| XLSX | Excel Open XML spreadsheet format |

## CHAPTER 1 - INTRODUCTION

### 1.1 Background

Tabular datasets are commonly examined using spreadsheets, programming libraries, or database queries. This project combines a browser-based interface with standard data-analysis libraries and an optional natural-language interface backed by an external large language model (LLM). It is intended for exploratory analysis of a user-provided table, not autonomous decision-making or validated predictive modelling.

### 1.2 Problem Statement

A user with a CSV or XLSX file may need a quick overview, a chart, a SQL result, or help formulating an analytical question. The project addresses this usability need by presenting those operations in one Streamlit interface. Natural-language answers and generated reports are probabilistic outputs and should be checked against the data.

### 1.3 Aim and Objectives

- Provide a browser-based interface for uploading CSV and XLSX datasets.
- Display basic dataset dimensions, missing-value and duplicate-row counts, preview rows, and column information.
- Offer optional natural-language analysis using a Groq-hosted chat model through LangChain.
- Create interactive Plotly visualizations for supported column types.
- Allow SQL queries against the uploaded DataFrame through in-memory DuckDB and export query results.
- Generate an LLM-written exploratory report for Markdown or text download.
- Document operational, privacy, security, and accuracy limitations without implying unverified guarantees.
### 1.4 Scope

The current scope is one uploaded table at a time; CSV and XLSX reading through Pandas; basic data overview; conversational analysis when credentials and service access are available; selected Plotly charts; SQL execution using a transient DuckDB connection; and prompted LLM report generation. The app does not expose a persistent project database or a user-account system.

### 1.5 Out of Scope

- Model training, fine-tuning, or predictive-model evaluation.
- Automatic data cleaning or permanent edits to the uploaded dataset.
- Guarantees that AI-generated answers are correct or exhaustive.
- Authentication, role-based access, or enterprise-grade isolation.
- Formats beyond the file extensions accepted by the uploader.
- A verified benchmark of latency, scalability, or analytical accuracy.
### 1.6 Report Organization

Chapter 2 states requirements and feasibility; Chapter 3 describes architecture and data flow; Chapter 4 documents implementation; Chapter 5 explains operation; Chapter 6 defines a truthful testing approach; Chapter 7 discusses evidence and limitations; and Chapter 8 concludes with improvements. Appendices contain setup guidance and submission checks.

## CHAPTER 2 - REQUIREMENTS AND FEASIBILITY

### 2.1 Stakeholders and Users

Primary users are people who need to inspect a tabular dataset and are comfortable uploading it to the application environment. A maintainer configures Python dependencies and the Groq API key. Instructors or reviewers assess the implementation and its evidence. No user roles or authentication flows are implemented in the source.

### 2.2 Functional Requirements

| ID | Requirement | Implementation status from source inspection |
| --- | --- | --- |
| FR-01 | Accept CSV and XLSX uploads. | Implemented by uploader and Pandas readers. |
| FR-02 | Handle unreadable or empty datasets with visible feedback. | Read errors are displayed; empty input receives a warning. |
| FR-03 | Show row, column, missing-value, and duplicate-row counts. | Implemented in dataset overview. |
| FR-04 | Preview up to 100 rows and show dtype, missing and unique counts. | Implemented in expanders. |
| FR-05 | Allow natural-language questions when API/agent are available. | Implemented through LangChain Pandas agent. |
| FR-06 | Render interactive charts. | Six chart choices; some require suitable column types. |
| FR-07 | Run SQL against table data and display/download results. | Implemented with DuckDB and CSV download. |
| FR-08 | Generate and download an AI report. | Markdown and TXT downloads are implemented. |
| FR-09 | Maintain and clear chat history during a session. | Streamlit session state; no durable history store. |

### 2.3 Non-Functional Requirements and Constraints

| Concern | Accurate project statement |
| --- | --- |
| Usability | Streamlit provides a browser UI; no formal user study was supplied. |
| Reliability | Several errors are surfaced; no reliability test results were supplied. |
| Performance | No benchmark or explicit dataset-size limit is defined in project code. |
| Compatibility | Dependencies are listed but versions and supported Python version are not pinned. |
| Privacy | Dataset-derived content may be sent to an external model; review authorization and provider terms. |
| Security | Agent allows dangerous code execution; SQL acceptance is a basic text-prefix check. |
| Maintainability | Most functionality is in one app.py; no dedicated automated test suite was found in the inspected root. |

### 2.4 Technical Feasibility

The implementation uses Python packages listed in requirements.txt, including Streamlit, LangChain, langchain-groq, langchain-experimental, Pandas, DuckDB, python-dotenv, openpyxl, and Matplotlib. Plotly is imported by app.py but is not explicitly listed in requirements.txt; add it before treating a clean installation as reproducible. Matplotlib is listed but not imported by the inspected app.py. AI functionality also requires network access and valid provider credentials.

### 2.5 Economic and Operational Feasibility

The application uses open-source packages and an external API service. Costs, limits, privacy terms, and service availability depend on the Groq account and deployment. This report does not claim zero-cost or production-ready operation. Confirm operational feasibility by installing in a clean environment and completing the Chapter 6 test plan.

## CHAPTER 3 - SYSTEM DESIGN

### 3.1 High-Level Architecture

The current source is a single Streamlit script. The following is a logical description of the source flow, not a claim that independently deployed services exist.

| Stage | Component | Role |
| --- | --- | --- |
| 1. Interface | Streamlit in app.py | Accept upload, credentials, questions, chart selections and SQL; render results. |
| 2. In-memory data | Pandas DataFrame | Supplies metrics, preview, statistics, charts, SQL registration and agent context. |
| 3. Natural language | LangChain agent + ChatGroq | Handles questions when configured; generated operations may execute as Python. |
| 4. SQL | DuckDB in-memory connection | Registers the DataFrame as data, executes the query, and closes connection. |
| 5. Visualization | Plotly Express | Builds six chart types from the uploaded DataFrame. |
| 6. AI report | ChatGroq invocation | Receives shape, columns, descriptive statistics and first ten rows. |
| 7. Output | Streamlit and downloads | Shows results and offers SQL CSV, report Markdown and TXT. |

### 3.2 Data Flow

1. The user uploads CSV or XLSX through st.file_uploader.
1. Pandas reads the upload. An empty DataFrame stops further processing; read failures are displayed.
1. The app computes overview counts and displays a preview and column information.
1. If a Groq key is present, the app initializes ChatGroq and a DataFrame agent; otherwise AI features show a configuration message.
1. Questions go to the agent; charts are generated locally; SQL is run in DuckDB; report text is requested from the LLM.
1. Results appear in the UI and selected outputs can be downloaded.
### 3.3 Data Handling and Trust Boundaries

The uploaded data is held in the running process and passed to local operations. The natural-language DataFrame agent has access to the DataFrame. For report generation, the prompt explicitly includes a textual statistical summary and the first ten records. Dataset-derived content is therefore sent to the configured external model provider. Review provider terms and applicable data-handling obligations before using confidential or personally identifiable information.

### 3.4 Design Limitations

- No explicit schema validation, upload-size limit, persistent storage, or authentication layer is implemented in the inspected source.
- The SQL SELECT/WITH check tests the beginning of query text; it is not a hardened SQL security mechanism.
- The Pandas agent is created with allow_dangerous_code=True; this is unsuitable for untrusted users without isolation and safeguards.
- A chart-theme widget exists, while chart construction uses a hard-coded dark template; the selection is not consistently applied.
- The LLM is asked not to invent facts, but returned claims are not mechanically verified.
## CHAPTER 4 - IMPLEMENTATION

### 4.1 Technologies

| Technology | Use in current implementation |
| --- | --- |
| Python | Application language. |
| Streamlit | Page configuration, uploader, tabs, inputs, session state, charts, tables and downloads. |
| Pandas | File reading, DataFrame overview, descriptive summary and agent input. |
| LangChain / langchain-experimental | Pandas DataFrame agent and LLM integration. |
| langchain-groq / Groq | ChatGroq interface and external inference service. |
| DuckDB | In-memory SQL execution against a registered DataFrame. |
| Plotly Express | Interactive chart generation. |
| python-dotenv | Loads local environment variables. |
| openpyxl | Excel-reading dependency for XLSX. |
| Matplotlib | Listed in requirements.txt; not imported by inspected app.py. |

### 4.2 Upload and Overview Module

The uploader accepts csv and xlsx. CSV is read with pandas.read_csv; XLSX is read with pandas.read_excel. Empty data receives a warning; read errors are displayed. Overview values are computed using len(df), len(df.columns), df.isnull().sum().sum(), and df.duplicated().sum(). The preview shows df.head(100). Column information reports name, dtype, missing count and unique count. This flow does not clean or transform the DataFrame.

### 4.3 Natural-Language Question Module

The app reads GROQ_API_KEY from the environment, then Streamlit secrets, and otherwise provides a password input. It configures ChatGroq with temperature zero and the model identifier written in app.py. The README names a different model. Verify the identifier with the active provider account and reconcile the README before claiming a tested model configuration. Chat history is held in Streamlit session state, not a database.

The agent is created with allow_dangerous_code=True and handle_parsing_errors=True. This allows agent-generated code execution and is a security-sensitive design choice; this report does not recommend it for untrusted users.

### 4.4 Visualization Module

Chart choices are Histogram, Bar Chart, Line Chart, Scatter Plot, Box Plot and Pie Chart. Numeric columns are identified using Pandas numeric dtypes; categorical columns use object, category or bool dtypes. Histogram, line and box require numeric data; scatter requires at least two numeric columns; pie requires a categorical column. Bar charts convert a selected column to strings and plot frequent values up to the selected count. The statistical summary is df.describe(include='all').T.

### 4.5 SQL Module

A DuckDB in-memory connection is created on query submission. The DataFrame is registered as data. The code strips a trailing semicolon and checks that the query text starts with SELECT or WITH before calling DuckDB. Successful results are rendered and downloadable as CSV. Exceptions are displayed. This prefix check is only a basic restriction, not proof of safe query isolation.

### 4.6 AI Report Module

The report selector offers Complete Executive Report, Business Insights, Trend Analysis, and Anomaly Analysis. The prompt contains DataFrame shape, column names, df.describe(include='all'), and df.head(10). It requests an overview, findings, trends, data quality, potential anomalies, recommendations and conclusion. Markdown and TXT downloads are offered. The prompt cannot guarantee correctness, completeness, or analysis of every row.

### 4.7 Dependency and Documentation Consistency

The README advertises a Dataset Profiling tab, memory usage, cached uploads and model details that do not all match current app.py. Repository screenshots show an older interface, including a separate Dataset Info tab and memory metric absent from current source. Plotly is imported but absent from requirements.txt. This report therefore treats app.py and the dependency manifest as the implementation baseline and does not use the screenshots as current-version test evidence. Update README.md, synchronize dependencies and capture fresh screenshots from the version being submitted.

## CHAPTER 5 - OPERATION AND USER GUIDE

### 5.1 Prerequisites

- A supported Python installation and pip.
- Project dependencies installed from requirements.txt; add Plotly to that manifest if it remains required.
- A valid Groq API key for AI question answering and report generation; local overview, charts and SQL do not depend on AI initialization.
- Network connectivity for calls to the external model provider.
### 5.2 Installation and Launch

```text
python -m pip install -r requirements.txt
streamlit run app.py
```

Configure GROQ_API_KEY through the local environment, Streamlit secrets, or sidebar. Do not put a real key in source code, screenshots, this report, or a public repository. Check that .env is ignored before using it. Never copy a real key into this document.

### 5.3 Basic Workflow

1. Start Streamlit and open the local URL shown in the terminal.
1. Upload a CSV or XLSX file and confirm the overview counts.
1. Use the preview and column-information expanders to inspect loaded data.
1. For AI questions, configure the key and ask a specific question; verify answers against the data.
1. Select a chart type and required columns; check the chart matches the intended interpretation.
1. In SQL Lab, query the registered table named data and inspect the result before downloading.
1. In AI Reports, select a report type, generate a draft, review every claim, and download Markdown or TXT.
### 5.4 Error Handling and Safe Use

Upload errors and several AI/SQL failures are displayed. For AI errors, verify key configuration, model availability, network and provider status without sharing the key. If a chart is unavailable, inspect dtypes and required columns. Treat generated summaries as drafts. Do not upload sensitive data to an external provider unless authorized. Do not expose the current dangerous-code-enabled agent or basic SQL gate to untrusted users.

## CHAPTER 6 - TESTING AND EVALUATION

### 6.1 Testing Status

No dataset or executed test log was supplied for this report. The cases below are a test plan, not completed results. Each status is explicitly "Not run for this report." No pass rate, runtime, model accuracy, or successful end-to-end execution is claimed. No dedicated automated test suite was found in the inspected project root.

### 6.2 Recommended Functional Test Plan

| ID | Input/action | Expected behavior | Status |
| --- | --- | --- | --- |
| T-01 | Upload valid CSV with numeric and categorical columns. | Load overview, preview and column information. | Not run |
| T-02 | Upload valid XLSX. | Read with Pandas and display overview. | Not run |
| T-03 | Upload empty or malformed file. | Show warning/error without success output. | Not run |
| T-04 | Use file with nulls and duplicate rows. | Counts match independent expected values. | Not run |
| T-05 | Select numeric and categorical charts. | Render supported charts or explain missing prerequisites. | Not run |
| T-06 | Run valid read query against data. | Display result and provide CSV download. | Not run |
| T-07 | Run malformed SQL. | Display query error without crashing. | Not run |
| T-08 | Submit query not beginning SELECT/WITH. | Display current restriction message. | Not run |
| T-09 | Ask AI question with valid credentials. | Return answer or visible error; verify answer independently. | Not run |
| T-10 | Generate and download AI report. | Show text and provide Markdown/TXT; review factual claims. | Not run |
| T-11 | Use AI without a key. | Show configuration guidance; local features remain accessible. | Not run |
| T-12 | Clear chat history. | Remove current session chat messages. | Not run |

### 6.3 Appropriate Evaluation Measures

Accuracy, precision, recall, F1-score and confusion matrices are not applicable because the implementation does not train or evaluate a classifier. Suitable evaluation includes functional correctness, data-count agreement with an independent calculation, SQL agreement for known queries, chart rendering, error handling, usability feedback and human review of LLM factuality. For AI answer evaluation, preserve the question, dataset version, expected and observed answers, model configuration and reviewer judgment; do not report an accuracy score without a defined dataset and protocol.

### 6.4 Evidence to Add After Testing

- Record operating system, Python and dependency versions, and model identifier tested.
- Use a documented, non-sensitive sample dataset; record source/license, shape, schema and expected values.
- Capture current-version screenshots only after checking they match submitted source.
- Record each test input, expected and observed output, date and pass/fail result.
- Redact credentials and personal information from logs and screenshots.
## CHAPTER 7 - RESULTS AND DISCUSSION

### 7.1 Results Supported by Source Inspection

The source implements the feature paths listed in Chapter 4. This is a code-inspection description, not a claim that the app ran successfully in the present evaluation. No dataset-specific aggregate, chart interpretation, AI answer or timing measurement is included because no dataset or test evidence was provided.

| Capability | Can state accurately | Cannot claim from current evidence |
| --- | --- | --- |
| Upload/overview | Code accepts CSV/XLSX and calculates record, column, missing and duplicate counts. | Successful processing of a particular dataset or scale. |
| Natural-language Q&A | Code initializes an optional LangChain Pandas agent when configured. | Answer accuracy, latency or safety. |
| Visualization | Code contains six Plotly chart paths with type-dependent checks. | All chart paths tested or theme selector works as intended. |
| SQL | Code registers DataFrame in DuckDB as data and displays/downloads results. | Robust security isolation or tested read-only enforcement. |
| AI report | Code prompts the configured LLM and offers Markdown/TXT downloads. | Completeness, factual correctness or comprehensive full-dataset analysis. |

### 7.2 Evidence and Screenshot Mismatch

The repository PNG files show an older interface variant with a separate Dataset Info tab and memory-usage metric. Those elements are absent from current app.py, whose tabs are Ask AI, Visualizations, SQL Lab and AI Reports. Do not insert these screenshots as proof of the current application unless the team confirms that they correspond to the submitted source. Recapture from the exact submitted version or exclude them from results.

### 7.3 Interpretation

The project contribution is an integrated interface for exploratory data work, not a novel statistical model. Practical value depends on correct file parsing, suitable user questions, compatible provider configuration and verification of generated outputs. LLMs can produce plausible but mistaken statements; users should check numerical claims with a query or direct calculation. SQL, agent execution, external data transfer and absent tests are material limitations.

## CHAPTER 8 - CONCLUSION AND FUTURE WORK

### 8.1 Conclusion

AI Data Analyst Agent combines a Streamlit UI with Pandas file handling, optional Groq/LangChain natural-language analysis, Plotly visualizations, DuckDB SQL and LLM-generated report text. It is accurately described as an exploratory data-analysis assistant. It is not a trained machine-learning system and it does not provide verified business conclusions. This report intentionally omits empirical results because none were provided.

### 8.2 Limitations

- AI features depend on external API availability, configuration and internet access.
- The report prompt receives summary statistics and only the first ten rows.
- No cleaning, robust schema validation, persistent storage, authentication or explicit file-size policy is implemented.
- The DataFrame agent allows dangerous code execution; isolation or a safer design is needed before untrusted deployment.
- The SQL restriction is a basic string-prefix check, not a security guarantee.
- Source and README model descriptions conflict; Plotly is imported but absent from requirements.txt.
- Current source and existing screenshots/README descriptions are inconsistent.
- No executed test evidence or dataset-specific findings were supplied.
### 8.3 Future Enhancements

- Add Plotly to requirements.txt, define supported dependency versions and reconcile README model details with verified configuration.
- Replace any actual-looking API-key placeholder with generic text; rotate the key if it was real.
- Use a safer constrained analysis approach or hardened isolation instead of exposing dangerous-code execution.
- Use a SQL parser/read-only connection strategy and query limits, with explicit tests.
- Add upload size and schema validation, clear error handling and privacy notices.
- Ground generated reports in calculated facts and label uncertainty.
- Add tests for file parsing, metrics, SQL, chart prerequisites and report formatting.
- Conduct accessibility, user and performance testing using documented non-sensitive data.
- Recapture screenshots from submitted source and synchronize README with implementation.
### 8.4 Final Note

Before submission, complete Appendix B, confirm academic session and institutional details, run and document tests, and obtain required signatures. Unknown information is intentionally not fabricated.

## REFERENCES

[1] Python Software Foundation, "Python 3 Documentation." https://docs.python.org/3/ (accessed 3 Dec. 2026).

[2] Streamlit, "Streamlit Documentation." https://docs.streamlit.io/ (accessed 3 Dec. 2026).

[3] The pandas Development Team, "pandas Documentation." https://pandas.pydata.org/docs/ (accessed 3 Dec. 2026).

[4] DuckDB Foundation, "Python API." https://duckdb.org/docs/stable/clients/python/overview (accessed 3 Dec. 2026).

[5] LangChain, "Python Documentation." https://docs.langchain.com/oss/python/ (accessed 3 Dec. 2026).

[6] Groq, "API Documentation." https://console.groq.com/docs/ (accessed 3 Dec. 2026).

[7] Plotly, "Plotly Python Documentation." https://plotly.com/python/ (accessed 3 Dec. 2026).

[8] Project source, "app.py," supplied project repository, inspected 3 Dec. 2026.

[9] Project source, "requirements.txt," supplied project repository, inspected 3 Dec. 2026.

[10] Project documentation, "README.md," supplied project repository, inspected 3 Dec. 2026.

## APPENDIX A - USER MANUAL

### A.1 Configure and Start

Install dependencies from the project directory. Add Plotly to requirements.txt first because app.py imports plotly.express.

```text
python -m pip install -r requirements.txt
streamlit run app.py
```

Set GROQ_API_KEY through a local secret-management method. The app reads an environment variable or Streamlit secrets and provides a password input if neither is configured. Never commit a key or paste it into this report.

### A.2 Use the Application

1. Upload one CSV or XLSX file.
1. Review the metrics, data preview and column information.
1. Use Ask AI only after configuring the API key; verify each answer independently.
1. Use Visualizations to select a chart and required columns.
1. Use SQL Lab with the registered table name data; inspect and validate query output.
1. Use AI Reports to generate a draft, review it, and download Markdown or TXT.
### A.3 Troubleshooting

| Symptom | Checks |
| --- | --- |
| App does not start | Check Python environment, dependencies, directory and Streamlit command. |
| Excel read fails | Confirm XLSX format and that openpyxl is installed. |
| AI unavailable | Verify key, provider access, network and model identifier; do not share the key. |
| Chart not shown | Check column types and required numeric/categorical columns. |
| SQL error | Check syntax and names; the registered table is data. |
| Unexpected AI result | Check values with Pandas/SQL and treat response as unverified. |

## APPENDIX B - SUBMISSION CONFIRMATION CHECKLIST

- [ ] Confirm academic session and final submission date with the institute.
- [ ] Verify names/IDs, guide, HOD, department and degree title against official records.
- [ ] Review and sign the declaration only if true; obtain institutional certificate signatures.
- [ ] Add Plotly to requirements.txt and verify installation from a clean environment.
- [ ] Verify the Groq model identifier and update README.md to match source.
- [ ] Replace the actual-looking API-key placeholder in app.py; rotate the key if it was real.
- [ ] Decide whether dangerous-code execution is acceptable; document safeguards or disable it.
- [ ] Test CSV, XLSX, malformed and empty input, charts, SQL, AI, report downloads and no-key behavior.
- [ ] Record test evidence and report only observed results.
- [ ] Use data only when its source, license/permission, schema and privacy status are known.
- [ ] Recapture screenshots from the exact submitted source; remove images depicting an older UI.
- [ ] Update the Word contents field and review page numbering, references, spelling and formatting.
Prepared from the supplied project source and original report details. Unknown session and test information is marked for confirmation rather than invented.

## COMPARISON WITH ORIGINAL REPORT

The page references below identify sections in the original report that need correction, evidence, or review. The first page number is the number printed in that report; the PDF page is shown in parentheses. A listed page is not necessarily wholly incorrect.

| Original report page (PDF page) | Difference or issue | Treatment in this corrected report |
| --- | --- | --- |
| vii (7) | The table of contents says to update the field. | Replaced with a linked contents list. |
| viii–ix (8–9) | Figure and table lists contain `[Update]` placeholders. | Omitted from this Markdown report, which has no fixed page numbering. |
| 13–14 (23–24) | Dataset fields are placeholders; the train/validation/test split heading does not describe this project's implemented workflow. | No dataset-specific facts or model-training split are claimed. |
| 15–16 (25–26) | The text describes cleaning/preprocessing as though performed, while the inspected app reports data characteristics and does not automatically clean or transform the dataset. | Describes the implemented overview without claiming automatic cleaning. |
| 19 (29) | Describes a testing approach, not evidence that tests were executed. | Test cases are clearly marked “Not run for this report.” |
| 22 (32) | The architecture figure is an insertion placeholder. | Architecture is described from the source flow; no missing figure is presented as evidence. |
| 24–26 (34–36) | DFD/UML diagrams and explanations need confirmation against the submitted implementation. | The design description is limited to the inspected application's actual flow. |
| 30 (40) | LLM configuration values are placeholders; source and README model descriptions differ. | The mismatch is disclosed and model configuration is flagged for verification. |
| 36 (46) | Confusion matrices and classification metrics are not applicable to the app's primary workflow because it does not train a classifier. | Evaluation measures focus on functional correctness and human review of LLM outputs. |
| 37–39 (47–49) | Test cases and summary do not establish pass/fail results. | No test pass rate or successful execution is claimed without evidence. |
| 40–45 (50–55) | Results are not supported by supplied dataset/test evidence. The sales example on page 44 (PDF 54) is illustrative, not a verified project result. | Results are limited to source-inspection findings; dataset-specific results are omitted. |
| 52 and 57 (62 and 67) | References are repeated, and the original includes stray search-result-like text. | References are consolidated and formatted consistently. |
| 53–56 (63–66) | Manual content and visuals need verification against the current submitted interface. | The user guide describes the inspected app; screenshots should be recaptured from the final version. |
| 58 (68) | A duplicate “Appendix A - User Manual” heading appears at the end of the report with no content following it. | A complete user guide and submission checklist are provided in this report. |

This comparison is based on the original PDF and inspection of the supplied project source/documentation. It does not replace running the application, executing the test plan, or confirming institutional details.

## EXACT IMPROVEMENTS REQUIRED IN THE ORIGINAL REPORT

Use the following page-by-page actions when revising the original report. Page numbers are the printed numbers in the original; PDF page numbers are in parentheses.

| Original page (PDF page) | Exact improvement to make | Evidence or decision needed |
| --- | --- | --- |
| Cover and front matter (1–6) | Complete the academic session and submission date. Verify names, enrollment numbers, degree, department, guide and HOD. Keep declarations conditional on the candidates' review; do not state that the work is approved or satisfactory until authorized staff sign. | Official institute details and genuine signatures/dates. |
| vii–ix (7–9) | Update the contents field and page numbers. Remove empty figure/table-list entries; retain only figures and tables that actually appear in the final report. | Final pagination and inserted figures/tables. |
| 13–14 (23–24) | Replace dataset placeholders with the actual dataset name, source/license, format, dimensions, schema and privacy status. If no dataset was evaluated, say so and remove dataset-specific claims. Delete train/validation/test split content because this project does not train a predictive model. | A real, permitted dataset and recorded metadata—or an explicit statement that no dataset results are available. |
| 15–18 (25–28) | Rewrite preprocessing and analysis descriptions to match the code. State that the app reads CSV/XLSX and displays overview information; do not claim it automatically cleans data or verified trends. Label example questions as examples, not completed analyses. | Confirm each described operation against the submitted `app.py`. |
| 19–20 (29–30) | Keep the testing approach as a proposed plan unless tests have actually been run. Replace general statements that imply testing was completed with dated test results, or clearly mark them “Not run.” | Test inputs, expected and observed outputs, pass/fail, environment and screenshots/logs. |
| 21–27 (31–37) | Replace architecture, workflow, DFD and UML placeholders with diagrams that reflect the actual single Streamlit application. Show Pandas, optional LangChain/Groq, Plotly and DuckDB as used; do not depict unimplemented services or a trained model. Remove any diagram that cannot be verified. | Diagrams checked against the submitted source and current UI. |
| 28–33 (38–43) | Describe only implemented features and the actual interface. Fill model configuration from verified source/provider settings; reconcile the README model name with the source. Correct the dependency list: Plotly is imported but absent from `requirements.txt`, while Matplotlib is listed but not used in the inspected app. | Clean-environment installation and verified model configuration. Never include a real API key. |
| 34–39 (44–49) | Replace generic “testing/evaluation” language with actual test evidence or mark every case “Not run.” Remove confusion matrix, precision/recall/F1 and classifier-evaluation claims; use functional checks, known-value comparisons, SQL checks, chart rendering and reviewed AI output instead. | Executed tests with recorded results; no invented scores or pass rates. |
| 40–45 (50–55) | Rewrite results to separate source-inspection findings from runtime results. Remove the sample sales table/calculations as project results, or label them prominently as illustrative. Do not mark objectives “achieved” without evidence. Add only screenshots from the exact submitted version. | Real dataset, reproducible calculations, executed tests and current screenshots—or state that empirical results are not available. |
| 46–51 (56–61) | Keep conclusions limited to the implemented exploratory-analysis assistant. Separate existing features from proposed future work; do not describe planned capabilities as already implemented. Include limitations around external LLM accuracy, data transfer, dangerous-code execution and the basic SQL prefix check. | Final source review and privacy/security review before deployment. |
| 52 and 57 (62 and 67) | Merge references into one list, remove duplicate entries and stray search-result text, and apply the institute's required citation style. Ensure every cited source is actually used. | Check source details, URLs and access dates. |
| 53–56 (63–66) | Update the manual to match the current tabs and workflow. Replace old or placeholder screenshots. Clarify setup prerequisites and mention the Plotly dependency issue until it is fixed. | Test the instructions from a clean environment and recapture screenshots. |
| 58 (68) | Remove the trailing duplicate Appendix A heading or provide the missing appendix content in the correct location. | Final page-by-page proofreading. |

Do not fill missing facts with estimates or examples presented as actual results. When evidence is unavailable, state that it was not supplied or not run, and complete the relevant verification before final submission.
