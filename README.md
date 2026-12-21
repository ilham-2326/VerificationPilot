VerificationPilot
VerificationPilot is an AI assistant designed to explain why an ID image failed a quality check and what the applicant can do next.

Status — In development. The workflow below describes the planned prototype. All examples use synthetic documents and fictional review guidelines.
Example review
An applicant submits a photo of a sample ID. The name is legible, but the expiry date is blurred.
Check	Finding
Image quality	Blur detected around the expiry date
Text extraction	The date cannot be read reliably
Expiry status	Unknown
Guideline	Demo rule Q-02 requires a readable expiry date
Recommendation	Request a new photo
Message to the applicant
We couldn’t read the expiry date. Place the ID on a flat surface, tap the date on your screen to focus, and retake the photo with all four corners visible.

The distinction matters. An unreadable date gives the system no basis to say the ID has expired.
How the agent will work
1. Inspect the image. Use OpenCV to check for blur and poor lighting.
2. Read the document. Use Tesseract OCR to extract text and record confidence scores for key fields.
3. Validate the fields. Run Python checks for missing values and compare readable expiry dates with the review date.
4. Find the relevant rule. Retrieve the matching passage from a collection of fictional review guidelines using ChromaDB.
5. Explain the next step. Use a language model to summarize the evidence and cite the rule. Route conflicting evidence to a human reviewer.
The agent will choose which tools to call based on the evidence available. For example, if the date is unreadable, it should skip the expiry comparison and explain how to improve the image.
Development roadmap
- [ ] Build a synthetic test set with clear, blurry, incomplete and expired sample IDs.
- [ ] Implement image checks, OCR and field validation in Python with pytest coverage.
- [ ] Connect the tools to a language model and add guideline retrieval.
- [ ] Expose the review workflow through FastAPI and build a Streamlit demo.
- [ ] Package the app with Docker, run tests in GitHub Actions and deploy a demo to Google Cloud Run.
Evaluation
Compare each recommendation with a manually assigned outcome on held-out examples. Track field extraction accuracy, correct guideline citations, review time and how often the agent incorrectly labels an unreadable date as expired.
Scope and privacy
Use synthetic IDs only. Keep real identity documents and API keys out of the repository. The prototype focuses on image quality and submission guidance. It cannot authenticate documents, detect fraud or establish someone's identity.
