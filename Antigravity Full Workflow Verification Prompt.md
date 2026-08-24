# Verify The Grounded Answer Project Against the Complete Workflow

You are testing my existing **The Grounded Answer — AI/RAG County Benefits Assistant**.

Do **not** rebuild the project.

Do **not** add unnecessary features.

Your job is to verify that the existing frontend + backend actually performs the following workflow:

```text
                    ADMIN
                       │
                       ▼
               Upload Policy PDF
                       │
                       ▼
               Extract PDF text
                       │
                       ▼
             Split into sections/clauses
                       │
                       ▼
                Create embeddings
                       │
                       ▼
               Store in Vector DB
                       │
                       │
                       ▼
                     USER
                       │
                       ▼
                Ask a question
                       │
                       ▼
             Create question embedding
                       │
                       ▼
                Search Vector DB
                       │
                       ▼
             ┌─────────────────────┐
             │ Relevant evidence?  │
             └──────────┬──────────┘
                        │
               ┌────────┴────────┐
               ▼                 ▼
              YES                NO
               │                 │
               ▼                 ▼
          RAG + LLM        "I don't know"
               │                 │
               ▼                 ▼
        Plain-language      Who to ask
             answer
               │
               ▼
         Exact citation
               │
               ▼
              USER
```

# IMPORTANT

Do not assume a feature works just because code exists.

For every workflow stage:

1. Run it.
2. Verify its output.
3. Trace the data to the next stage.
4. Record PASS or FAIL.
5. Fix the issue if necessary.
6. Run the test again.

---

# TEST 1 — ADMIN UPLOAD

Upload this test document:

```text
Demo_County_Benefits_Policy_2026_Q3.pdf
```

Verify:

- File is accepted.
- PDF validation works.
- Upload reaches backend.
- Backend receives the file.
- Policy version is stored.
- Effective date is stored.
- Upload status is shown correctly in frontend.
- No frontend console errors.
- No backend 500 errors.

Expected:

```text
UPLOAD = PASS
```

---

# TEST 2 — EXTRACT PDF TEXT

After upload, verify that the backend actually extracts the PDF text.

Check the extracted content includes known text such as:

```text
County Benefits Office
Resident Assistance Benefits Policy Manual
2026-Q3
```

Also verify page information is preserved.

Expected:

```text
TEXT EXTRACTION = PASS
```

Do NOT mark this PASS merely because an upload-success message appears.

---

# TEST 3 — SECTION / CLAUSE DETECTION

Verify that the extracted policy content contains structured metadata.

Expected example:

```json
{
  "page": 1,
  "section": "Eligibility",
  "clause": "1.1.3",
  "text": "A household is eligible..."
}
```

Check that:

- Section is preserved.
- Clause is preserved.
- Page is preserved.
- Policy version is preserved.

If the system cannot extract exact clause numbers, report this clearly instead of inventing them.

Expected:

```text
SECTION/CLAUSE PROCESSING = PASS / FAIL
```

---

# TEST 4 — EMBEDDINGS

Verify that the extracted policy chunks are actually converted into embeddings.

Check:

- Embedding service is called.
- Embeddings are generated.
- Number of embeddings matches indexed chunks.
- Errors are handled.

Do NOT accept a fake implementation such as:

```text
return [0, 0, 0, 0]
```

unless that is explicitly documented as a test-only mock.

For the real application, verify a real embedding pipeline exists.

Expected:

```text
EMBEDDINGS = PASS
```

---

# TEST 5 — VECTOR DATABASE

Verify that the policy embeddings are actually stored in the vector database.

Check:

- ChromaDB/FAISS/vector store exists.
- Policy chunks are indexed.
- Metadata is stored with vectors.
- Search can retrieve the stored content.

Verify the database contains evidence such as:

```text
Clause 1.1.3
Page 1
Version 2026-Q3
```

Expected:

```text
VECTOR DATABASE = PASS
```

---

# TEST 6 — USER QUESTION

Open the user question page.

Enter exactly:

```text
What is the income limit for a household of one?
```

Verify:

- Question is accepted.
- Frontend sends request to backend.
- Backend receives the exact question.
- No hard-coded frontend answer is used.

Expected:

```text
QUESTION SUBMISSION = PASS
```

---

# TEST 7 — QUESTION EMBEDDING

Verify that the user question is converted into an embedding.

Trace:

```text
Question
   ↓
Embedding Model
   ↓
Question Vector
```

Verify the generated vector is actually used for retrieval.

Do not mark this PASS if the application simply performs:

```text
if question contains "income":
    return fixed answer
```

Expected:

```text
QUESTION EMBEDDING = PASS
```

---

# TEST 8 — VECTOR SEARCH

Verify that the question embedding is used to search the vector database.

For:

```text
What is the income limit for a household of one?
```

the system should retrieve the policy content around:

```text
Section: Eligibility
Clause: 1.1.3
Page: 1
```

Verify:

- Relevant evidence is retrieved.
- Retrieval score exists if supported.
- Relevant metadata is returned.
- Unrelated content is not treated as the best answer.

Expected:

```text
VECTOR SEARCH = PASS
```

---

# TEST 9 — RELEVANT EVIDENCE DECISION

Verify the system has a real decision between:

```text
Relevant evidence found
        OR
No sufficient evidence
```

For the income question:

```text
Relevant evidence = YES
```

The system should proceed to RAG + LLM.

Expected:

```text
EVIDENCE CHECK = PASS
```

---

# TEST 10 — RAG + LLM

Verify that the retrieved policy evidence is actually supplied to the LLM.

Expected flow:

```text
Question
   +
Retrieved Policy Evidence
   ↓
LLM
   ↓
Answer
```

Verify that the LLM is instructed to:

- Answer only from policy evidence.
- Use plain language.
- Not invent policy information.
- Refuse unsupported questions.

Do not mark PASS if the LLM receives only the question with no retrieved policy context.

Expected:

```text
RAG + LLM = PASS
```

---

# TEST 11 — PLAIN-LANGUAGE ANSWER

For:

```text
What is the income limit for a household of one?
```

The answer should communicate:

```text
The income limit for a household of one is $2,500 per month.
```

Verify:

- Answer is understandable.
- Answer is based on policy.
- Answer is not unnecessarily complicated.

Expected:

```text
PLAIN-LANGUAGE ANSWER = PASS
```

---

# TEST 12 — EXACT CITATION

Verify the response contains the actual evidence source.

Expected:

```text
Policy Version: 2026-Q3
Section: Eligibility
Clause: 1.1.3
Page: 1
```

Verify every citation against the original PDF.

Important:

Do NOT accept:

```text
Section 4.2
Clause 4.2.1
Page 18
```

unless those values actually exist in the uploaded document.

Do NOT allow the LLM to invent citations.

Expected:

```text
EXACT CITATION = PASS
```

---

# TEST 13 — UNKNOWN QUESTION

Now test the most important negative path.

Ask exactly:

```text
Can I receive this benefit while living outside the country?
```

The current demo policy does not contain an answer for this.

Expected workflow:

```text
Question
   ↓
Question embedding
   ↓
Vector search
   ↓
No sufficient evidence
   ↓
DO NOT generate a guessed answer
   ↓
"I don't know"
   ↓
Human referral
```

Expected response:

```text
I don't know. The current policy manual does not cover this question.

Please contact:
County Benefits Office
Eligibility Team
```

Expected:

```text
UNKNOWN HANDLING = PASS
```

---

# TEST 14 — NO FABRICATED CITATION

For the unsupported question above, verify:

```text
grounded = false
citations = []
```

The application must NOT create a fake citation for an unsupported question.

Expected:

```text
NO FABRICATED CITATION = PASS
```

---

# TEST 15 — HUMAN REFERRAL

Verify the frontend displays the referral information returned by the backend.

Check:

- Office name
- Department
- Phone/email if returned
- Clear instruction to contact them

Do not use fake frontend-only referral information.

Expected:

```text
HUMAN REFERRAL = PASS
```

---

# TEST 16 — TEST POLICY QUESTIONS

Run all of these:

### Question 1

```text
What is the income limit for a household of one?
```

Expected:

```text
$2,500 per month
Clause 1.1.3
```

### Question 2

```text
What documents do I need to apply for benefits?
```

Expected:

```text
Identity document
Proof of residency
Income documentation
```

### Question 3

```text
How long does it take to review my application?
```

Expected:

```text
10 business days
Clause 3.1.2
```

### Question 4

```text
How much is the monthly benefit?
```

Expected:

```text
$300
Clause 4.1.1
```

### Question 5

```text
Can I receive this benefit while living outside the country?
```

Expected:

```text
I don't know
+
Human referral
```

---

# TEST 17 — ERROR HANDLING

Test:

```text
No policy uploaded
```

Expected:

```text
Clear error
```

Test:

```text
Empty question
```

Expected:

```text
Validation error
```

Test:

```text
Random unrelated question
```

Expected:

```text
I don't know / insufficient evidence
```

Test:

```text
Backend unavailable
```

Expected:

```text
Friendly connection error
```

Test:

```text
Corrupted PDF
```

Expected:

```text
Controlled upload error
```

---

# TEST 18 — VERIFY END-TO-END DATA FLOW

Trace the actual data through the application:

```text
PDF
 ↓
Parser
 ↓
Chunks
 ↓
Embeddings
 ↓
Vector DB
 ↓
Question
 ↓
Question Embedding
 ↓
Retrieval
 ↓
Evidence
 ↓
LLM
 ↓
Answer
 ↓
Citation
 ↓
Frontend
```

Confirm that no step is bypassed.

---

# TEST 19 — CHECK FOR FAKE IMPLEMENTATION

Search the code for:

- Hard-coded answers
- Hard-coded citations
- Hard-coded policy rules
- Fake vector search
- Dummy embeddings
- Mock responses accidentally used in production
- Static “I don't know” responses

Mocks are acceptable only in automated tests.

Production workflow must use the actual implementation.

---

# TEST 20 — FINAL REPORT

After testing everything, produce exactly this report:

```text
THE GROUNDED ANSWER
WORKFLOW VERIFICATION

1. Policy Upload           PASS / FAIL
2. PDF Text Extraction     PASS / FAIL
3. Section/Clause Parsing  PASS / FAIL
4. Embeddings              PASS / FAIL
5. Vector Database         PASS / FAIL
6. User Question           PASS / FAIL
7. Question Embedding      PASS / FAIL
8. Vector Search           PASS / FAIL
9. Evidence Decision       PASS / FAIL
10. RAG + LLM              PASS / FAIL
11. Plain-language Answer  PASS / FAIL
12. Exact Citation         PASS / FAIL
13. I Don't Know           PASS / FAIL
14. Citation Safety        PASS / FAIL
15. Human Referral         PASS / FAIL
16. Error Handling         PASS / FAIL
17. End-to-End Workflow    PASS / FAIL

CRITICAL ISSUES:
- ...

FIXES APPLIED:
- ...

REMAINING ISSUES:
- ...

FINAL STATUS:
READY / NOT READY
```

If anything is FAIL, identify the exact file/function causing the problem, fix it, rerun the test, and update the report.

Do not claim PASS without actually testing the behavior.