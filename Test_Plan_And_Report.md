# Week 9 Hackathon – Software Test Plan and Execution Report

## 1. Test execution details

| Field | Details |
| --- | --- |
| Project | Document Search App – RAG and Summarization |
| Test phase | Component and post-merge regression testing |
| Repository | [Week-9-Hackathon](https://github.com/barryhammer/Week-9-Hackathon/) |
| Branch | main |
| Commit / build under test | |
| Tester(s) | Barry Hammer, Yehoudit Bellahsen|
| Execution date | 14-December-2026|
| Operating system | |
| Python version | 3.13.7|
| Test environment | Local CPU / Python virtual environment |

### Purpose and scope

Verify the merged application from document ingestion through preprocessing, embeddings, FAISS retrieval, summarization, ROUGE evaluation and the Streamlit interface. Execute component tests before integration and end-to-end regression tests.

### Recording results

- **Pass:** Actual result meets the expected result.
- **Fail:** Actual result differs from the expected result, including accepted known defects.
- **Blocked:** A prerequisite or dependency prevents execution.
- **Not Run:** Test has not yet been executed.

Record the actual result, relevant output, defect reference or screenshot location in the comments. Leave all results unfilled until the tests are executed. Unless stated otherwise, run commands from the project root in the same PowerShell terminal.

## 2. Initial setup

### SET-01 – Update the local repository

Before switching branches, ensure any local changes are committed or otherwise safely preserved.

```powershell
git status
git checkout main
git pull origin main
git status
git rev-parse --short HEAD
```

**Expected result:** Local main is up to date with GitHub. Record the tested commit in section 1.

**Result (Pass / Fail / Blocked / Not Run):** $\color{green}{\text{**Pass:**}}$

**Comments / actual result / evidence:**

______________________________________________________________________

______________________________________________________________________

### SET-02 – Activate the virtual environment

Use the command matching the existing environment (run only one):

```powershell
.\.venv313\Scripts\Activate.ps1
```

Alternatives: `.\.venv\Scripts\Activate.ps1` or `.\venv\Scripts\Activate.ps1`.

**Expected result:** The active virtual environment name appears in the terminal prompt.

**Result (Pass / Fail / Blocked / Not Run):** $\color{green}{\text{**Pass:**}}$

**Comments / actual result / evidence:**

______________________________________________________________________

______________________________________________________________________

### SET-03 – Verify the Python interpreter

```powershell
python --version
python -c "import sys; print(sys.executable)"
```

**Expected result:** Python 3.13 when using the existing 3.13 environment; executable path points inside the active environment.

**Result (Pass / Fail / Blocked / Not Run):** ____________________

**Comments / actual result / evidence:**

______________________________________________________________________

______________________________________________________________________

### SET-04 – Install and verify dependencies

```powershell
python -m pip install -r requirements.txt
python -m pip check
```

**Expected result:** Dependencies install successfully and pip reports `No broken requirements found.`

**Result (Pass / Fail / Blocked / Not Run):** ____________________

**Comments / actual result / evidence:**

______________________________________________________________________

______________________________________________________________________

### SET-05 – Verify Streamlit

```powershell
python -m streamlit --version
```

**Expected result:** The Streamlit version is displayed without errors. Keep the virtual environment active for subsequent tests.

**Result (Pass / Fail / Blocked / Not Run):** ____________________

**Comments / actual result / evidence:**

______________________________________________________________________

______________________________________________________________________

## 3. Component and functional tests

### Test 1 – Python imports and dependencies (TC-02)

**Objective:** Verify all required libraries can be imported.

```powershell
python -c "import streamlit, faiss, numpy, torch, transformers, sentence_transformers, docx, rouge_score, sentencepiece, pypdf; print('All required imports successful')"
```

**Expected result:** `All required imports successful`

**Result (Pass / Fail / Blocked / Not Run):** ____________________

**Comments / actual result / evidence:**

______________________________________________________________________

______________________________________________________________________

### Test 2 – Document availability and extraction (TC-03)

**Files:** `data/samples/sample_handbook.txt`, `src/upload.py`

**Objective:** Verify the sample handbook exists and can be read.

```powershell
python -c "from pathlib import Path; text = Path('data/samples/sample_handbook.txt').read_text(encoding='utf-8'); print(text[:500])"
```

**Expected result:** The first 500 characters of the Brightleaf Analytics employee handbook are displayed. Actual upload behavior is tested in Test 8.

**Result (Pass / Fail / Blocked / Not Run):** ____________________

**Comments / actual result / evidence:**

______________________________________________________________________

______________________________________________________________________

### Test 3 – Text cleaning and chunking (TC-04)

**File:** `src/chunking.py`

**Objective:** Verify the source text is cleaned and divided into manageable, overlapping chunks.

```powershell
python -m src.chunking
```

| ID | Expected result | Pass / Fail | Comments / actual result |
| --- | --- | --- | --- |
| CH-01 | Cleaned word count is displayed. |  |  |
| CH-02 | Number of chunks is displayed. |  |  |
| CH-03 | Each chunk has a unique ID. |  |  |
| CH-04 | Chunks contain up to 150 words. |  |  |
| CH-05 | Page markers and repeated headers are removed. |  |  |
| CH-06 | Adjacent full-sized chunks overlap by 30 words. |  |  |

### Test 4 – Document and query embeddings (TC-05, TC-06)

**File:** `src/embeddings.py`

**Objective:** Verify that all-MiniLM-L6-v2 converts text and questions into numerical vectors on the CPU. First execution may require a model download.

```powershell
python -m src.embeddings
```

| ID | Test | Expected result | Pass / Fail | Comments / actual result |
| --- | --- | --- | --- | --- |
| EM-01 | Document embeddings | Shape (2, 384) |  |  |
| EM-02 | Query embedding | Shape (1, 384) |  |  |

### Test 5 – FAISS index and search (TC-07 through TC-12)

**File:** `src/vector_store.py`

**Objective:** Verify index creation, relevant retrieval, invalid and unrelated inputs, and repeated questions.

```powershell
python -m src.vector_store
```

**Expected startup:** `Document ready. Enter a question or type 'exit' to quit.`

**Index creation and startup:**

**Result (Pass / Fail / Blocked / Not Run):** ____________________

**Comments / actual result / evidence:**

______________________________________________________________________

______________________________________________________________________

Enter each input separately. Restart the program before VS-15 so uppercase exit can be tested independently. Equivalent factual wording is acceptable.

| ID | Question or input | Expected answer / behavior | Pass / Fail | Comments / actual result |
| --- | --- | --- | --- | --- |
| VS-01 | What are the working hours? | 37.5 hours per week |  |  |
| VS-02 | How many paid leave days do employees receive? | 25 days per year |  |  |
| VS-03 | How many days must employees work in the office? | At least two days per week |  |  |
| VS-04 | What is the home-office budget? | 400 euros |  |  |
| VS-05 | What is the annual training budget? | 1,200 euros |  |  |
| VS-06 | How often are laptops replaced? | Every three years |  |  |
| VS-07 | Is two-factor authentication mandatory? | Yes |  |  |
| VS-08 | Tell me about the company. | Relevant information about Brightleaf Analytics |  |  |
| VS-09 | What is the capital of Australia? | Information not available |  |  |
| VS-10 | Empty input | Please enter a valid question |  |  |
| VS-11 | Input containing only spaces | Please enter a valid question |  |  |
| VS-12 | What are some important information I should know? | Relevant handbook information |  |  |
| VS-13 | Several consecutive questions | Program continues without restarting |  |  |
| VS-14 | exit | Goodbye! Program terminates |  |  |
| VS-15 | EXIT | Goodbye! Program terminates |  |  |

**Known limitation:** VS-12 previously returned “Information not available.” Record a failure if the issue persists, even if accepted for the class delivery.

**Optional diagnostic:** Temporarily set `DEBUG = True` in `src/vector_store.py` to inspect similarity scores, embeddings count and retrieved chunks. Restore `DEBUG = False` before the final run or presentation.

### Test 6 – Text summarization (TC-13)

**File:** `src/summarizer.py`

**Objective:** Verify that T5-small produces a concise, faithful summary.

```powershell
python src/summarizer.py
```

| ID | Expected result | Pass / Fail | Comments / actual result |
| --- | --- | --- | --- |
| SUM-01 | T5-small loads successfully. |  |  |
| SUM-02 | Sample document is processed. |  |  |
| SUM-03 | A readable summary is generated. |  |  |
| SUM-04 | Summary is shorter than the source passage. |  |  |
| SUM-05 | Important facts and numerical values are preserved. |  |  |
| SUM-06 | No unsupported information is introduced. |  |  |

Exact wording need not match a reference if the meaning is correct.

### Test 7 – ROUGE evaluation and CPU performance (TC-14, TC-15)

**Files:** `evaluation/evaluate_summarizer.py`, `evaluation/summary_references.json`

**Objective:** Compare summary quality and average generation time for one and four beams.

```powershell
python -m evaluation.evaluate_summarizer
```

**Expected result:** Evaluation completes for `num_beams=1` and `num_beams=4`, reporting average ROUGE-1, ROUGE-2, ROUGE-L and generation time for both settings. No minimum score or speed threshold was specified.

| ID | Expected result | Pass / Fail | Comments / actual result |
| --- | --- | --- | --- |
| EV-01 | Both beam configurations finish and report all ROUGE scores. |  |  |
| EV-02 | Average generation time is reported for both settings; compare results. |  |  |

#### Recorded evaluation metrics

| Metric | 1 beam | 4 beams |
| --- | --- | --- |
| ROUGE-1 (individual words) |  |  |
| ROUGE-2 (consecutive word pairs) |  |  |
| ROUGE-L (longest common subsequence) |  |  |
| Average generation time (seconds) |  |  |

**Performance observations / quality trade-offs:**

______________________________________________________________________

______________________________________________________________________

### Test 8 – Streamlit application (TC-16 through TC-18)

**File:** `app.py`

**Objective:** Verify startup, document upload, validation, searching, and summarization.

```powershell
python -m streamlit run app.py
```

If the browser does not open automatically, navigate to [http://localhost:8501](http://localhost:8501). Prepare an empty .txt file, a different nonempty .txt file, a PDF and a Word document for negative and replacement tests.

#### Document upload tests

| ID | Test | Expected result | Pass / Fail | Comments / actual result |
| --- | --- | --- | --- | --- |
| UI-01 | Open the application | Document Search App title is displayed |  |  |
| UI-02 | Upload sample_handbook.txt | File is uploaded successfully |  |  |
| UI-03 | Verify the chunk count | Number of created chunks is displayed |  |  |
| UI-04 | Upload an empty text file | An appropriate error message is displayed |  |  |
| UI-05 | Attempt to upload a PDF | Unsupported file type |  |  |
| UI-06 | Attempt to upload a Word document | Unsupported file type |  |  |
| UI-07 | Upload a different text document | Old document chunks are replaced |  |  |
| UI-08 | Remove the uploaded document | Question interface is cleared |  |  |

The current version is expected to support .txt only. Rejection of PDF and Word uploads is expected behavior. Reload the sample handbook before the next tests.

#### Search and summarization tests

| ID | Test | Expected result | Pass / Fail | Comments / actual result |
| --- | --- | --- | --- | --- |
| UI-09 | Search using a valid question | Relevant passages are displayed |  |  |
| UI-10 | Click Search with no question | Validation warning appears |  |  |
| UI-11 | Expand a retrieved passage | Passage text is displayed |  |  |
| UI-12 | Generate summary | Readable summary appears |  |  |
| UI-13 | Verify performance information | Summary generation time is displayed |  |  |
| UI-14 | Ask another question | New results are displayed |  |  |
| UI-15 | Ask an unrelated question | Application indicates that information is unavailable |  |  |

Keep Streamlit running for integration tests. Stop it afterward with Ctrl+C in the terminal.

## 4. Integration and end-to-end regression

### Test 9 – Streamlit–FAISS integration (TC-19)

**Files:** `app.py`, `src/vector_store.py`, `src/embeddings.py`

**Prerequisite:** Streamlit is running and the handbook is available.

**Steps:**
1. Inspect the search invocation in `app.py` to verify that it invokes actual FAISS retrieval rather than `mock_search`.
2. Upload the handbook and search for “What are the working hours?”
3. Search for an unrelated question, such as “What is the capital of Australia?”
4. Upload a different text document and verify that searches use the replacement document's index rather than the previous document.

**Expected result:** The UI uses actual document and query embeddings and FAISS search. The valid question retrieves the 37.5-hour working week; the unrelated question produces an unavailable-information response; document replacement does not expose stale results.

**Known integration issue to verify:** The earlier merged baseline used `from src.mock_search import mock_search` and `results = mock_search(question, chunks)`. Verify whether this has been resolved on the tested commit. If the UI still uses mock search, record this test as failed; downstream tests requiring real retrieval may be blocked. Do not treat successful CLI retrieval as proof of UI integration.

**Result (Pass / Fail / Blocked / Not Run):** ____________________

**Comments / actual result / evidence:**

______________________________________________________________________

______________________________________________________________________

### Test 10 – Complete end-to-end workflow (TC-20)

**Objective:** Verify the full user journey using the final integrated application.

**Steps:**
1. Start Streamlit and upload `sample_handbook.txt`.
2. Verify ingestion, cleaning, chunk creation and successful indexing.
3. Ask “What are the working hours?” and inspect the retrieved passage.
4. Generate a summary and verify its accuracy and generation time.
5. Ask a second relevant question, such as annual paid leave, and check the result.
6. Ask an unrelated question and verify the unavailable-information response.
7. Replace the document and verify results are based only on the new document.
8. Remove the document and verify that the question interface clears.

**Expected result:** The complete workflow operates without crashes, returns relevant handbook passages, produces concise and factually faithful summaries, handles repeated questions and prevents stale-document retrieval.

**Result (Pass / Fail / Blocked / Not Run):** ____________________

**Comments / actual result / evidence:**

______________________________________________________________________

______________________________________________________________________

## 5. Master test execution report

Use this 20-item summary to consolidate the detailed results above. A group passes only when all its required checks pass; mark it failed when any required check fails. Otherwise record Blocked or Not Run as appropriate. Do not count the detailed subcases again in these totals.

| ID | Area | Test group | Pass / Fail / Blocked / Not Run | Comments / defect reference |
| --- | --- | --- | --- | --- |
| TC-01 | Environment | Virtual environment and interpreter (SET-01 to SET-03) |  |  |
| TC-02 | Dependencies | Install, Streamlit version and imports (SET-04, SET-05, Test 1) |  |  |
| TC-03 | Extraction | Sample document extraction |  |  |
| TC-04 | Preprocessing | Text cleaning and chunking |  |  |
| TC-05 | Embeddings | Document embeddings |  |  |
| TC-06 | Embeddings | Query embeddings |  |  |
| TC-07 | Vector database | FAISS index creation |  |  |
| TC-08 | Search | Relevant retrieval (VS-01–VS-08) |  |  |
| TC-09 | Search | Unrelated question (VS-09) |  |  |
| TC-10 | Search | Broad question (VS-12) |  |  |
| TC-11 | Search | Empty and invalid input (VS-10–VS-11) |  |  |
| TC-12 | Search | Multiple questions and exit (VS-13–VS-15) |  |  |
| TC-13 | Summarization | T5-small summary generation |  |  |
| TC-14 | Evaluation | ROUGE evaluation |  |  |
| TC-15 | Performance | Beam comparison and CPU performance |  |  |
| TC-16 | Interface | Streamlit startup (UI-01) |  |  |
| TC-17 | Interface | Document upload and replacement (UI-02–UI-08) |  |  |
| TC-18 | Interface | Search, validation and summarization (UI-09–UI-15) |  |  |
| TC-19 | Integration | Streamlit and FAISS integration |  |  |
| TC-20 | Integration | Complete end-to-end workflow |  |  |

| Metric | Result |
| --- | --- |
| Total test groups | 20 |
| Passed |  |
| Failed |  |
| Blocked |  |
| Not Run |  |
| Pass rate (Passed / (Passed + Failed) × 100) |  |

### Known defects and limitations

| Reference | Description | Verified status | Comments / disposition |
| --- | --- | --- | --- |
| VS-12 | Broad-question retrieval may return information unavailable. |  |  |
| TC-19 | Streamlit may still use mock search instead of FAISS. |  |  |
| UI-05 / UI-06 | Only .txt uploads supported (expected limitation). |  |  |
|  |  |  |  |

### Final assessment and sign-off

**Overall outcome (Pass / Fail / Accepted with limitations / Blocked):** ____________________

**Outstanding issues and recommendations:**

______________________________________________________________________

______________________________________________________________________

**Tested by:** ____________________

**Reviewed by:** ____________________

**Date:** ____________________

## 6. Cleanup and quick command reference

After testing, stop Streamlit with Ctrl+C, restore any temporary debug settings, and deactivate the environment when finished.

| Command | Purpose |
| --- | --- |
| `git pull origin main` | Retrieve latest merged code |
| `python --version` | Verify Python version |
| `python -m pip install -r requirements.txt` | Install dependencies |
| `python -m pip check` | Check dependency conflicts |
| `python -m src.chunking` | Test cleaning and chunking |
| `python -m src.embeddings` | Test embedding generation |
| `python -m src.vector_store` | Test FAISS and retrieval |
| `python src/summarizer.py` | Test summarization |
| `python -m evaluation.evaluate_summarizer` | Evaluate summarization |
| `python -m streamlit run app.py` | Launch web application |
| `deactivate` | Exit virtual environment |

---

*Prepared from the supplied application testing instructions. Expected results and known issues are test targets, not evidence of successful execution. Actual results must be recorded against the tested commit.*
