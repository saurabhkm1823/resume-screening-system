# Data Flow Diagram

```mermaid
flowchart LR
    U1([Recruiter uploads resumes]) --> P1[Resume Upload Endpoint]
    P1 --> P2[File Validation]
    P2 --> P3[Text Extraction<br/>PyMuPDF / python-docx]
    P3 -->|scanned page detected| P4[OCR Engine<br/>pytesseract / EasyOCR]
    P4 --> P5[Structured Field Extraction<br/>spaCy NER + Regex]
    P3 --> P5
    P5 --> D1[(Candidates Table)]
    P5 --> D2[(Resumes Table)]
    P5 --> P6[Embedding Generation]
    P6 --> D3[(FAISS Index)]

    U2([Recruiter creates Job Description]) --> P7[Job Endpoint]
    P7 --> D4[(Jobs Table)]

    U3([Recruiter requests rankings]) --> P8[Ranking Endpoint]
    D1 --> P8
    D4 --> P8
    P8 --> P9[Skill Comparison 40%]
    P8 --> P10[Semantic Similarity 30%]
    P8 --> P11[Experience Match 20%]
    P8 --> P12[Education Match 10%]
    P9 --> P13[Weighted Score Aggregation]
    P10 --> P13
    P11 --> P13
    P12 --> P13
    P13 --> D5[(Matches Table)]
    P13 --> P14[Ranked Candidate List]
    P14 --> U4([Recruiter views rankings])

    U5([Recruiter shortlists candidates]) --> P15[Shortlist Endpoint]
    D5 --> P15
    P15 --> P16[Email Notification Service]
    P16 --> U6([Candidate receives email])

    U7([Recruiter exports results]) --> P17[Export Endpoint]
    D5 --> P17
    P17 --> P18[CSV / Excel Generation]
    P18 --> U8([Downloaded file])
```
