# VerificationPilot 🪪🤖
#STREAMLIT 
https://b5gzfvsx-8501.inc1.devtunnels.ms

### From document image checks to clear, explainable verification feedback.

**VerificationPilot is an AI-powered document review assistant that explains why an identity document image fails a quality check and guides applicants on what to do next.**

Instead of simply flagging a document as failed, VerificationPilot aims to identify the issue, understand the available evidence, retrieve the relevant review guideline, and generate actionable feedback.

> **The idea:** Don't just tell applicants their document failed. Tell them why, what needs fixing, and how to fix it.

🚧 **Status: In Development**

---

## 💡 The Problem

Submitting an identity document online should be straightforward. However, applicants often encounter vague rejection messages without knowing what went wrong.

- Was the image blurry?
- Was important information missing?
- Could the expiry date not be read?
- Does the document actually fail a requirement, or is there simply insufficient evidence?

A system should not confuse an unreadable document field with an invalid document.

**VerificationPilot aims to bridge this gap by making document review more transparent, explainable, and actionable.**

## ⚡ See How It Works

Imagine an applicant uploads a photo of an ID.

\<details> \<summary>\<b>Example: Blurry expiry date\</b>\</summary>

| Review stage    | Finding                                        |
| --------------- | ---------------------------------------------- |
| Image quality   | Blur detected around the expiry date           |
| Text extraction | Date cannot be read reliably                   |
| Expiry status   | Unknown                                        |
| Guideline       | Demo rule Q-02 requires a readable expiry date |
| Recommendation  | Request a new photo                            |

**VerificationPilot's response:**

"We couldn't read the expiry date. Place the ID on a flat surface, tap the date on your screen to focus, and retake the photo with all four corners visible."

\</details>

**An important distinction:** An unreadable expiry date does not mean an ID is expired. VerificationPilot should recognise insufficient evidence rather than make an unsupported decision.

## 🧠 How the AI Agent Works

VerificationPilot follows a multi-stage workflow, selecting tools based on the evidence available.

1. **Image Analysis — OpenCV**
   Inspects document images for blur, poor lighting and other image-quality issues.

2. **Text Extraction — Tesseract OCR**
   Extracts document text and records OCR confidence scores for important fields.

3. **Field Validation — Python**
   Checks for missing or unreadable values and compares reliably extracted expiry dates against the review date.

4. **Guideline Retrieval — ChromaDB**
   Retrieves relevant passages from a collection of fictional document-review guidelines.

5. **AI Reasoning & Feedback — Language Model**
   Combines the extracted evidence and retrieved guidelines to explain the issue and recommend the next step.

6. **Human Review**
   Routes conflicting or insufficient evidence for human assessment rather than forcing an automated conclusion.

### 🔄 Agent Decision-Making

The agent should not blindly execute every tool.

For example:

- If the expiry date is readable, validate its format and compare it with the review date.
- If the expiry date is blurred, skip expiry validation and recommend a new image.
- If extracted information conflicts, flag the case for human review.

The goal is evidence-based decision-making, not simply running a fixed sequence of checks.

## 🏗️ Planned Architecture

```text
        Applicant uploads ID image
                   |
                   v
          Image Quality Analysis
                (OpenCV)
                   |
                   v
             Text Extraction
             (Tesseract OCR)
                   |
                   v
            Field Validation
                (Python)
                   |
                   v
          Agent Decision-Making
                   |
             +-----+-----+
             |           |
             v           v
       Guideline       Evidence
       Retrieval       Assessment
       (ChromaDB)         |
             |           |
             +-----+-----+
                   |
                   v
             AI Explanation
                   |
             +-----+------+
             |            |
             v            v
       Applicant       Human Review
       Feedback        (if needed)
```

## 🛠️ Technology Stack

| Technology       | Purpose                             |
| ---------------- | ----------------------------------- |
| Python           | Core development and validation     |
| OpenCV           | Image processing and quality checks |
| Tesseract OCR    | Document text extraction            |
| ChromaDB         | Guideline retrieval                 |
| LLM              | Reasoning and feedback generation   |
| FastAPI          | Backend API                         |
| Streamlit        | Interactive demo                    |
| Pytest           | Automated testing                   |
| Docker           | Containerisation                    |
| GitHub Actions   | CI/CD                               |
| Google Cloud Run | Deployment                          |

*These technologies represent the planned implementation and may change during development.*

## 🗺️ Development Roadmap

- [ ] **Phase 1 — Synthetic Dataset**

  - Create sample IDs with clear, blurry, incomplete and expired fields.
  - Define fictional review guidelines.

- [ ] **Phase 2 — Document Analysis**

  - Implement image-quality checks using OpenCV.
  - Integrate Tesseract OCR.
  - Build field extraction and validation logic.
  - Add automated tests using Pytest.

- [ ] **Phase 3 — AI Agent**

  - Connect the analysis tools to a language model.
  - Implement guideline retrieval using ChromaDB.
  - Enable evidence-based tool selection.
  - Add human-review routing.

- [ ] **Phase 4 — Application**

  - Build a FastAPI backend.
  - Develop an interactive Streamlit interface.

- [ ] **Phase 5 — Deployment**

  - Containerise using Docker.
  - Set up GitHub Actions.
  - Deploy a demonstration on Google Cloud Run.

## 📊 Evaluation Strategy

The prototype will be evaluated against manually assigned outcomes on held-out synthetic examples.

Key evaluation metrics:

- **Field Extraction Accuracy:** How accurately can the system extract important document fields?
- **Guideline Citation Accuracy:** Does the agent retrieve and cite the correct guideline?
- **Recommendation Accuracy:** Does the suggested next step match the expected outcome?
- **Review Time:** Does the system reduce the time needed to understand a failed submission?
- **False Expiry Classification:** How often does the system incorrectly label an unreadable expiry date as expired?

## 🔐 Privacy, Scope & Limitations

VerificationPilot is an experimental prototype.

- Uses synthetic identity documents and fictional review guidelines only.
- Does not authenticate identity documents.
- Does not detect document fraud.
- Does not establish an individual's identity.
- Does not replace professional or human verification.
- Real identity documents and API keys must never be committed to the repository.

## 🎯 The Bigger Picture

The long-term vision is to make document submission and review less frustrating for both applicants and reviewers.

A useful verification system shouldn't just identify what went wrong. It should make the next step clear.

**Less confusion. More transparency. Better document submissions.**

---

*Built as an AI agent development project exploring computer vision, OCR, retrieval-augmented generation, tool orchestration and explainable AI.*
