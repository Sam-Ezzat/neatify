# 🧠 AI Folder Organizer - Software Development Life Cycle (SDLC)

## 📋 1. Project Overview

### Goal
Build an AI-driven desktop or web application that automatically scans the user's storage drives, analyzes folders and files, and recommends grouping or merging related folders into unified categories.

### Key Outcomes
- Detect duplicate or similar folders/files.
- Suggest intelligent folder names using AI.
- Generate an organized structure for user approval.
- Provide safe move/merge options.

---

## 🧩 2. Requirements Analysis

### Functional Requirements
1. The system scans all directories or user-selected paths.
2. Collects metadata (name, extension, size, modified date, etc.).
3. Calculates similarity between folder/file names.
4. Analyzes content similarity using embeddings or fuzzy matching.
5. Groups similar items together (via clustering).
6. Suggests unified folder names using AI (GPT or local LLM).
7. Exports the recommendations as a JSON or dashboard view.
8. Allows user confirmation before performing any move or merge.

### Non-Functional Requirements
- Must handle large directories efficiently.
- Should not modify or move any files without user confirmation.
- Cross-platform (Windows, macOS, Linux).
- Modular and extensible code structure.
- Optionally offline for privacy (except for AI naming if cloud-based).

---

## 🧱 3. System Design

### Architecture
**Modular Layered Architecture:**
- **UI Layer:** Command-line or React-based web interface.
- **Core Logic:** File scanning, metadata extraction, and clustering.
- **AI Layer:** Text embeddings and GPT-based naming.
- **Storage Layer:** Caching and output JSON.


### Data Flow
1. User selects root folder.
2. System scans directories and builds a file metadata database.
3. AI Layer computes name/content similarity.
4. Clustering groups related files/folders.
5. AI suggests folder names.
6. Output saved to JSON or shown in dashboard.

### Technologies
| Component | Technology |
|------------|-------------|
| Language | Python |
| Backend Framework | FastAPI (for web version) |
| Frontend | React + TailwindCSS (optional) |
| AI Model | Sentence Transformers / OpenAI GPT |
| Database | SQLite or JSON (for prototype) |
| File Similarity | `difflib`, `fuzzywuzzy`, or cosine similarity |
| Clustering | `scikit-learn` |
| Packaging | PyInstaller for desktop or Docker for web |

---

## ⚙️ 4. Implementation Plan

### Phase 1 – Prototype (CLI)
- [ ] Create folder scanning module.
- [ ] Implement fuzzy matching for file/folder names.
- [ ] Cluster similar folders.
- [ ] Generate suggestions in JSON.

### Phase 2 – AI Enhancement
- [ ] Integrate embeddings model (sentence-transformers).
- [ ] Use GPT API for naming suggestions.
- [ ] Improve grouping with semantic similarity.

### Phase 3 – Web/GUI Application
- [ ] Build FastAPI backend for scan & analysis.
- [ ] Create React dashboard to view groups and suggestions.
- [ ] Add user confirmation & move simulation.

### Phase 4 – Optimization & Testing
- [ ] Optimize scanning speed (multithreading).
- [ ] Add unit & integration tests.
- [ ] Conduct performance testing on large datasets.

### Phase 5 – Deployment
- [ ] Package as desktop app using PyInstaller or Electron.
- [ ] Optionally host web version on Render or Vercel.
- [ ] Provide configuration for user-defined scan paths.

---

## 🧪 5. Testing Strategy

| Test Type | Description |
|------------|--------------|
| Unit Tests | Test folder scanning, similarity functions, and clustering logic. |
| Integration Tests | Test workflow from scan → AI suggestion → output. |
| System Tests | Test full scan of various directory structures. |
| Performance Tests | Measure time taken for 10K+ files. |
| User Acceptance | Verify user satisfaction with AI grouping suggestions. |

---

## 🚀 6. Deployment & Maintenance

### Deployment
- Provide setup executable for Windows and Mac.
- Include environment configuration file (`.env`).
- Enable update checks.

### Maintenance
- Add model update mechanism.
- Provide error logs and reporting.
- Schedule re-scans or incremental updates.

---

## 📈 7. Future Enhancements
- Image similarity detection using perceptual hashing.
- Duplicate content detection by file hash.
- Integration with cloud storage (Google Drive, Dropbox).
- Auto-sorting and cleanup simulation mode.
- Voice or chatbot interface.

---

## ✅ Deliverables
- `scan_engine.py` — Core scanner
- `ai_similarity.py` — Embedding and GPT similarity
- `cluster_manager.py` — File grouping logic
- `main.py` — CLI or FastAPI entry point
- `config.json` — Settings file
- `suggested_folders.json` — Output report

---

## 🧭 8. Success Metrics
- Accuracy of grouping (measured via cosine similarity threshold).
- Time efficiency (scanning 10K files < 2 mins).
- User satisfaction rating.
- Zero data loss during operations.

---

## 🧰 9. Tools & Dependencies
Python >= 3.10
fastapi
uvicorn
scikit-learn
sentence-transformers
fuzzywuzzy
python-Levenshtein
openai
pathlib
os


---

## 💡 10. Project Naming Ideas
- “FolderMind”
- “SmartSort AI”
- “Neatify”
- “Clarity”
- “DeskSense”

---

_This SDLC document provides a full development roadmap for Copilot or any AI assistant to start generating code modules step by step._
