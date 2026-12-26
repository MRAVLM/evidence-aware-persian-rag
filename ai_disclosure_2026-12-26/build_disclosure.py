#!/usr/bin/env python3
"""Build the filled Corresponding Author's AI Use Disclosure and Undertaking Form.

Outputs (same folder as this script):
  - AMIRALI_MARJANI_AI_Use_Disclosure_Form_2026-12-26.docx
  - AMIRALI_MARJANI_AI_Use_Disclosure_Form_2026-12-26.pdf

Dependencies: python-docx, reportlab.
"""
from pathlib import Path

from PIL import Image as PILImage
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Pt, Cm

from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT, TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (Image as RLImage, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle, PageBreak)

OUT = Path(__file__).resolve().parent
BASE = "AMIRALI_MARJANI_AI_Use_Disclosure_Form_2026-12-26"
SIGNATURE_PNG = OUT / "signature.png"

TITLE = ("Transparent Retrieval Thresholds for Abstention in Local Persian RAG: "
         "A Controlled Replay-Based Evaluation")
AUTHOR = "Amirali Marjani"
EMAIL = "Amiralimarjany@gmail.com"
DATE = "26 December 2026"

SELECTED_OPTION = 4
OPTIONS = [
    "No AI tools were used in conducting the research or preparing the paper.",
    "AI tools were used, but only for purposes for which disclosure is recommended, "
    "not required, under these guidelines.",
    "AI tools were used only for purposes subject to mandatory disclosure. All such "
    "uses are reported in Section 1-3.",
    "AI tools were used both for purposes subject to mandatory disclosure and for "
    "purposes for which disclosure is recommended. All uses subject to mandatory "
    "disclosure are reported in Section 1-3.",
]

TABLE_HEADER = [
    "No.",
    "AI tool or model name; provider or developer (if available)",
    "Model version or date of use (if available)",
    "Research stage or section where used",
    "Description of use and how the output was reviewed by the authors",
]
TABLE_ROWS = [
    [
        "1",
        "Freebuff (Freebuff coding agent); provider/developer not recorded",
        "Version not recorded; used December 2026",
        "Code development, data processing, verification, and manuscript revision "
        "(Sections IV-VII)",
        "Generated, debugged, and revised analysis and verification code used to "
        "recompute the reported metrics and audit checks, and assisted with revising "
        "manuscript text. The author reviewed every output, re-ran the numeric, "
        "table, and unit-test checks against the archived raw data, and used only "
        "verified results.",
    ],
    [
        "2",
        "ChatGPT; OpenAI",
        "Version not recorded; used December 2026",
        "Code assistance, analysis checking, and manuscript writing/editing "
        "(Sections I-VI)",
        "Helped explain commands, draft and edit text, and check consistency of "
        "numbers and wording. The author reviewed every output, verified each "
        "number against the archived result files, and edited the text.",
    ],
    [
        "3",
        "Perplexity; Perplexity AI",
        "Version not recorded; used December 2026",
        "Literature search and reference checking (Section II and References)",
        "Assisted with literature search and checking of bibliographic metadata. "
        "The author verified each reference against its publisher or DOI record "
        "before citing it.",
    ],
    [
        "4",
        "Answerthis; AnswerThis",
        "Version not recorded; used December 2026",
        "Literature search (Section II)",
        "Assisted with finding relevant papers during the literature review. The "
        "author read the located sources and verified citation details.",
    ],
]

RECOMMENDED = (
    "Purely assistive uses, which did not change the paper's scientific content, "
    "methods, data, evidence, or results: ChatGPT (OpenAI) and Freebuff were used "
    "for language editing, grammar and readability checking, formatting of text and "
    "references, and basic explanations of commands or simple errors that did not "
    "affect results. Perplexity (Perplexity AI) and Answerthis (AnswerThis) were "
    "also used for initial literature discovery pointers; every located source was "
    "read and verified by the author before use."
)

DECLARATION_TEXT = (
    "In conducting the research and preparing this paper, I used Freebuff "
    "(Freebuff), ChatGPT (OpenAI), Perplexity (Perplexity AI), and Answerthis "
    "(AnswerThis) for code development, data analysis, verification, literature "
    "search, and manuscript preparation. Freebuff and ChatGPT assisted with "
    "generating, debugging, and revising the analysis and verification code used to "
    "recompute the reported metrics and audit checks, and with editing the "
    "manuscript text. Perplexity and Answerthis assisted with literature search and "
    "checking of reference metadata. Model versions and exact dates of use were not "
    "recorded. I evaluated and verified every output by re-running the numeric, "
    "table, and unit-test checks against the archived raw data, by checking each "
    "reference against its publisher or DOI record, and by reviewing all text and "
    "code myself; only verified outputs were used. Further details are provided in "
    "the signed corresponding author's Disclosure and Undertaking Form. I take full "
    "responsibility for the accuracy and validity of the final content of the paper."
)

DECLARATION_PAGE = "6"

CONFIRMATIONS = [
    "I have read in full and accept the guidelines set out in Part II of this document.",
    "I have obtained and reviewed information on the use of AI tools from all "
    "co-authors. Based on the information available to me and the review I have "
    "conducted, the information provided in this form is complete and accurate.",
    "I have clearly disclosed all uses subject to mandatory disclosure in the "
    "paper's \"Declaration of AI Use\" and have verified that the information in "
    "this form is consistent with that declaration.",
    "No use of AI in conducting the research or preparing the paper and its "
    "supplementary materials fell within the prohibitions set out in these "
    "guidelines.",
    "The authors bear ultimate responsibility for the accuracy, originality, and "
    "scientific validity of the paper's content, including content generated or "
    "revised with the assistance of AI tools.",
    "If any use of AI tools changes or additional uses arise at a later stage of "
    "preparing the paper, I will submit both revised documents through the "
    "submission system. If the system no longer allows updates, I will contact the "
    "conference secretariat for instructions.",
]

SIGNATURE_BLOCK = [
    ("Corresponding author's full name:", AUTHOR),
    ("Date:", DATE),
    ("Signature:", ""),
]

PART_II = [
    ("h1", "Part II. Guidelines on the Use of AI"),
    ("h2", "2-1. Scope, Definitions, and Authors' Responsibilities"),
    ("p", "These guidelines apply to the use of AI tools at all stages of conducting "
          "research and preparing a research paper. This includes generating ideas, "
          "reviewing the literature, designing research methods, collecting and "
          "processing data, analyzing and interpreting results, generating code, "
          "writing, translating, editing, and preparing the paper and its "
          "supplementary materials."),
    ("p", "In these guidelines, \u201cAI tools\u201d include large language models (LLMs); "
          "generative models for text, images, audio, and video; tools for generating "
          "and completing code; AI agent-based systems; and other AI-based systems "
          "that generate, process, or modify content related to the research or paper."),
    ("p", "AI tools do not qualify for authorship and cannot assume independent "
          "scientific responsibility. They must not be listed as authors or "
          "co-authors. All authors bear full responsibility for the paper's content, "
          "the accuracy of its claims, the originality of the research, the accuracy "
          "of references and citations, respect for intellectual property rights, the "
          "validity of data and results, and compliance with research ethics "
          "principles."),
    ("p", "Before submission, the corresponding author must collect and review "
          "information from all co-authors about their use of AI tools and ensure "
          "that the paper and its Declaration of AI Use comply with these guidelines."),
    ("h2", "2-2. Permitted Uses of AI"),
    ("p", "AI tools may be used with human oversight and review, subject to research "
          "ethics principles and the disclosure requirements in these guidelines."),
    ("p", "Examples of permitted uses include:"),
    ("li", "Brainstorming and helping identify research topics or directions;"),
    ("li", "Assisting in the design of a research method, algorithm, or experimental framework;"),
    ("li", "Assisting with searches, organization, and preliminary analysis of the scientific literature;"),
    ("li", "Programming, generating code, and debugging software;"),
    ("li", "Processing, analyzing, and interpreting data;"),
    ("li", "Generating synthetic data for research, provided the data are identified "
           "as synthetic and the authors clearly report how they were generated and used;"),
    ("li", "Generating or editing text, images, charts, or other research-related content;"),
    ("li", "Translating and editing the paper and improving its readability."),
    ("p", "Authors must independently evaluate and validate any AI tool output they use. "
          "This includes verifying information, checking the validity of sources and "
          "citations, checking calculations and code functionality, validating "
          "analyses, and ensuring that the results are consistent with the research "
          "evidence."),
    ("p", "Using AI output without human evaluation and approval does not lessen the "
          "authors' scientific responsibility. Disclosing the use of AI tools neither "
          "replaces compliance with research ethics principles nor makes a prohibited "
          "use permissible."),
    ("h2", "2-3. Prohibited Uses of AI"),
    ("p", "The following practices are prohibited when preparing and submitting a paper "
          "to the conference:"),
    ("li", "1. Presenting fabricated references, data, results, evidence, or findings as "
           "genuine, or manipulating or altering data, images, charts, or research "
           "results in a misleading way. This prohibition does not apply to synthetic "
           "data that are labeled as such and whose nature and generation process are "
           "transparently reported."),
    ("li", "2. Presenting others' scientific content, work, or ideas as one's own; "
           "concealing the origin of work; or using data, code, text, images, or other "
           "content in violation of intellectual property rights or applicable licenses."),
    ("li", "3. Submitting personal, confidential, sensitive, or restricted data, or "
           "other people's unpublished manuscripts, to external AI tools without the "
           "necessary authorization and safeguards appropriate to the nature of the "
           "information and applicable regulations."),
    ("li", "4. Including overt or hidden instructions in the paper, metadata, images, "
           "or attachments in order to improperly influence the review process, "
           "reviewers, or systems that support reviewing; or otherwise attempting to "
           "mislead reviewers about the origin of the content or research evidence."),
    ("li", "5. Using AI tools to generate, rewrite, or conceal plagiarized content, "
           "fabricate a scholarly contribution, or circumvent originality-checking systems."),
    ("li", "6. Using AI output as scientific evidence or results without the authors "
           "reviewing and validating it and accepting responsibility for its accuracy."),
    ("li", "7. Using AI in a way that compromises scientific accountability, the "
           "originality of the research contribution, or the ability to independently "
           "evaluate the paper's results."),
    ("h2", "2-4. Requirements for Disclosing AI Use"),
    ("p", "The use of AI tools in preparing a paper falls into two categories, "
          "depending on the nature and extent of its effect on the scientific content."),
    ("h3", "2-4-1. Uses Subject to Mandatory Disclosure"),
    ("p", "Disclosure is mandatory whenever an AI tool's output plays a role in "
          "generating, modifying, analyzing, or interpreting the paper's scientific "
          "content, evidence, data, methodology, or claims."),
    ("p", "Examples of uses subject to mandatory disclosure include:"),
    ("li", "1. Helping formulate the research question, hypothesis, or conceptual "
           "framework where the tool's output influenced the final research design."),
    ("li", "2. Designing, developing, or modifying a research method, algorithm, "
           "model, or experimental protocol."),
    ("li", "3. Generating, completing, labeling, cleaning, or modifying research data."),
    ("li", "4. Generating or modifying code used to run experiments, process data, "
           "conduct analyses, or produce results reported in the paper."),
    ("li", "5. Performing statistical, computational, or scientific analyses or "
           "contributing to the interpretation of results."),
    ("li", "6. Generating, modifying, or processing figures, charts, tables, images, "
           "or other scientific evidence presented in the paper."),
    ("li", "7. Generating or rewriting sections of the paper in a way that helps shape "
           "its claims, arguments, interpretations, or scientific content."),
    ("li", "8. Generating scientific or research content presented as part of the "
           "paper's evidence, findings, or results."),
    ("p", "Note 1. If an AI tool is itself the subject of the study or plays a central "
          "role in the proposed research method, the model specifications, how the "
          "tool was used, relevant settings, and the evaluation method must be "
          "reported in the methodology section or a technical appendix, in addition to "
          "being disclosed in the declaration."),
    ("p", "Note 2. The use of AI tools to generate or complete code must be disclosed "
          "if the resulting code was used to run experiments, process data, perform "
          "calculations, or produce results reported in the paper. Simple uses that do "
          "not affect the results, such as explaining general commands or fixing "
          "basic errors, fall into the recommended disclosure category."),
    ("h3", "2-4-2. Uses for Which Disclosure Is Recommended"),
    ("p", "Disclosure is recommended, but not required, if the use of AI was purely "
          "assistive and did not change the paper's scientific content, research "
          "methods, data, evidence, or results."),
    ("p", "Examples include:"),
    ("li", "Correcting spelling, grammar, and punctuation;"),
    ("li", "Improving the fluency, readability, or linguistic structure of the text;"),
    ("li", "Translating text faithfully without changing its scientific content;"),
    ("li", "Suggesting a title, keywords, or an initial outline;"),
    ("li", "Formatting text and references;"),
    ("li", "Transcribing research audio recordings without interpreting or changing "
           "their scientific content;"),
    ("li", "Providing basic explanations of programming commands or helping fix errors "
           "that do not affect the research results."),
    ("p", "Note. If a use that was initially intended to be purely assistive or "
          "editorial in fact changes the paper's scientific content, claims, "
          "arguments, evidence, or results, disclosure is mandatory."),
    ("h3", "2-4-3. Information Required for Disclosure"),
    ("p", "For each use subject to mandatory disclosure, report the following:"),
    ("li", "1. The name of the AI tool or model;"),
    ("li", "2. The name of the provider or developer, if available;"),
    ("li", "3. The model version or date of use, if available;"),
    ("li", "4. The stage of the research or the section of the paper in which the tool was used;"),
    ("li", "5. A brief, precise description of how it was used;"),
    ("li", "6. How the authors reviewed, validated, or verified the output."),
    ("p", "If an AI tool was used to generate data, run experiments, or analyze "
          "results, any additional information needed to evaluate and reproduce the "
          "research must be provided in the methodology section or a technical "
          "appendix, as appropriate to the use."),
    ("p", "Authors must not guess details that are unknown or unavailable, including "
          "model versions or technical specifications."),
    ("p", "Authors are not ordinarily required to provide all prompts and conversations "
          "with AI tools. The Scientific Committee may, however, request additional "
          "information where necessary for reproducibility or scientific assessment."),
    ("h2", "2-5. Requirement to Include a Declaration in the Paper"),
    ("p", "All papers submitted to the conference must include a section with the "
          "following title, whether or not AI tools were used: \u201cDeclaration of AI Use\u201d"),
    ("p", "In the submitted version of the paper, this section must appear before the "
          "References section."),
    ("p", "Authors must briefly describe all uses subject to mandatory disclosure. If "
          "further technical details are needed, they may refer readers to the "
          "methodology section or a technical appendix."),
    ("p", "If there were no uses subject to mandatory disclosure, authors must state "
          "this explicitly. Such a statement does not necessarily mean that no AI "
          "tools were used: it also applies when all uses fall within the recommended "
          "disclosure category."),
    ("p", "If AI tools were used only for purposes for which disclosure is recommended, "
          "reporting these uses in the declaration is optional. The conference "
          "nevertheless encourages transparency about them."),
    ("p", "The declaration in the paper must be consistent with the information in the "
          "corresponding author's signed form. If AI use changes or additional uses "
          "arise at a later stage of preparing the paper, both the declaration and the "
          "form must be updated."),
    ("h3", "2-5-1. Suggested Wording for the Declaration in the Paper"),
    ("p", "Scenario 1: Use subject to mandatory disclosure"),
    ("p", "In conducting the research and/or preparing this paper, we used [AI tool or "
          "model name and version, if available] for [description of use] during "
          "[research stage or section of the paper]. We evaluated and verified the "
          "resulting outputs by [brief description of the review and validation "
          "process]. Further details, where applicable, are provided in [section or "
          "appendix title]. We take full responsibility for the accuracy and validity "
          "of the final content of the paper."),
    ("p", "Scenario 2: Only uses for which disclosure is recommended"),
    ("p", "In preparing this paper, we used [AI tool name] solely for [e.g., language "
          "editing and improving readability]. This use did not change the paper's "
          "scientific content, research methods, data, or results. We take "
          "responsibility for the final content of the paper."),
    ("p", "Scenario 3: No use of AI tools"),
    ("p", "We declare that we used no AI tools in conducting the research or preparing this paper."),
    ("p", "Scenario 4: No use subject to mandatory disclosure, with details of any "
          "assistive uses omitted"),
    ("p", "We declare that, in conducting the research and preparing this paper, we did "
          "not use AI in any way that requires disclosure under the conference policy."),
    ("h3", "2-5-2. Uploading the Form"),
    ("p", "The disclosure and undertaking form in these guidelines must be uploaded to "
          "the paper submission system as a separate file from the main paper, along "
          "with any other required documents. The corresponding author must complete "
          "and sign the form. Uploading the signed form and providing the information "
          "on AI use are required to finalize the submission."),
    ("h2", "2-6. Review of Violations and Consequences of Noncompliance"),
    ("p", "If there is credible evidence of a failure to disclose uses subject to "
          "mandatory disclosure, the provision of inaccurate information, prohibited "
          "use of AI tools, or a breach of any other provision of these guidelines, "
          "the Scientific Committee may review the matter and take action appropriate "
          "to the nature and seriousness of the violation."),
    ("p", "Possible actions include requesting an explanation or correction, reviewing "
          "the matter under applicable research ethics principles, rejecting the "
          "paper, or reporting the matter to the appropriate authorities."),
]


def add_field(doc, label, value):
    p = doc.add_paragraph()
    r = p.add_run(label + " ")
    r.bold = True
    p.add_run(value)
    return p


def build_docx(path):
    doc = Document()
    sec = doc.sections[0]
    sec.left_margin = sec.right_margin = Cm(2.0)
    sec.top_margin = sec.bottom_margin = Cm(1.8)
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(10.5)
    style.paragraph_format.space_after = Pt(4)

    h = doc.add_heading("Part I. Corresponding Author's Disclosure and Undertaking Form", level=1)
    h.alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_heading("1-1. Paper and Corresponding Author Information", level=2)
    add_field(doc, "Paper title:", TITLE)
    add_field(doc, "Corresponding author's full name:", AUTHOR)
    add_field(doc, "Email address:", EMAIL)

    doc.add_heading("1-2. Use of AI Tools", level=2)
    doc.add_paragraph(
        "Based on information obtained from all co-authors, the corresponding author "
        "must select exactly one of the following options:")
    for i, opt in enumerate(OPTIONS, 1):
        mark = "[X]" if i == SELECTED_OPTION else "[ ]"
        p = doc.add_paragraph(f"{mark}  {opt}")
        p.paragraph_format.left_indent = Cm(0.5)

    doc.add_heading("1-3. Details of Uses Subject to Mandatory Disclosure", level=2)
    doc.add_paragraph("Provide the following information for each use:")
    table = doc.add_table(rows=1, cols=5)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    widths = [Cm(0.8), Cm(3.2), Cm(2.3), Cm(3.2), Cm(6.5)]
    for c, text in enumerate(TABLE_HEADER):
        cell = table.rows[0].cells[c]
        cell.text = ""
        run = cell.paragraphs[0].add_run(text)
        run.bold = True
        run.font.size = Pt(8.5)
    for row in TABLE_ROWS:
        cells = table.add_row().cells
        for c, text in enumerate(row):
            cells[c].text = ""
            run = cells[c].paragraphs[0].add_run(text)
            run.font.size = Pt(8.5)
    for row in table.rows:
        for c, w in enumerate(widths):
            row.cells[c].width = w
    note = doc.add_paragraph(
        "If there were no uses subject to mandatory disclosure, enter \u201cNone.\u201d")
    note.runs[0].italic = True
    note.runs[0].font.size = Pt(9)

    doc.add_heading("1-4. Details of Uses for Which Disclosure Is Recommended (Optional)", level=2)
    doc.add_paragraph("Tool name and type of use:")
    doc.add_paragraph(RECOMMENDED)

    doc.add_heading("1-5. Declaration Included in the Main Paper", level=2)
    doc.add_paragraph(
        "The corresponding author confirms that the submitted version of the paper "
        "includes a section titled \u201cDeclaration of AI Use.\u201d")
    add_field(doc, "Page number:", DECLARATION_PAGE)
    doc.add_paragraph("Exact text of the declaration as it appears in the paper:")
    p = doc.add_paragraph(DECLARATION_TEXT)
    p.paragraph_format.left_indent = Cm(0.5)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    doc.add_heading("1-6. Corresponding Author's Confirmation and Undertaking", level=2)
    doc.add_paragraph("As the corresponding author of this paper, I confirm that:")
    for i, text in enumerate(CONFIRMATIONS, 1):
        p = doc.add_paragraph(f"{i}.  {text}")
        p.paragraph_format.left_indent = Cm(0.5)
    doc.add_paragraph(
        "By signing this document, I confirm the accuracy of the information provided "
        "and accept responsibility for complying with these guidelines.")
    for label, value in SIGNATURE_BLOCK:
        p = doc.add_paragraph()
        r = p.add_run(label + (" " if value else ""))
        r.bold = True
        if label == "Signature:":
            p.add_run().add_picture(str(SIGNATURE_PNG), height=Cm(3.6))
        else:
            p.add_run(value)
    p = doc.add_paragraph()
    r = p.add_run(f"{AUTHOR} (signed electronically, {DATE})")
    r.italic = True

    doc.add_page_break()
    for kind, text in PART_II:
        if kind == "h1":
            h = doc.add_heading(text, level=1)
        elif kind == "h2":
            doc.add_heading(text, level=2)
        elif kind == "h3":
            doc.add_heading(text, level=3)
        elif kind == "li":
            p = doc.add_paragraph(text, style="List Bullet")
            p.paragraph_format.space_after = Pt(2)
        else:
            p = doc.add_paragraph(text)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            if text.startswith(("Note", "Scenario")):
                p.runs[0].bold = True
    doc.save(path)


def build_pdf(path):
    styles = getSampleStyleSheet()
    h1 = ParagraphStyle("h1x", parent=styles["Heading1"], fontSize=13.5,
                        leading=17, spaceBefore=10, spaceAfter=6,
                        textColor=colors.HexColor("#1a1a1a"))
    h2 = ParagraphStyle("h2x", parent=styles["Heading2"], fontSize=11.5,
                        leading=15, spaceBefore=9, spaceAfter=4)
    h3 = ParagraphStyle("h3x", parent=styles["Heading3"], fontSize=10.5,
                        leading=14, spaceBefore=7, spaceAfter=3)
    body = ParagraphStyle("bodyx", parent=styles["BodyText"], fontSize=9.6,
                          leading=12.8, alignment=TA_JUSTIFY, spaceAfter=4)
    small = ParagraphStyle("smallx", parent=body, fontSize=8.2, leading=10.4)
    cell = ParagraphStyle("cellx", parent=body, fontSize=7.4, leading=9.2,
                          alignment=TA_LEFT, spaceAfter=0)
    cellb = ParagraphStyle("cellbx", parent=cell, fontName="Helvetica-Bold")
    center = ParagraphStyle("centerx", parent=body, alignment=TA_CENTER)

    story = []
    story.append(Paragraph("Part I. Corresponding Author's Disclosure and Undertaking Form", h1))
    story.append(Paragraph("1-1. Paper and Corresponding Author Information", h2))
    story.append(Paragraph(f"<b>Paper title:</b> {TITLE}", body))
    story.append(Paragraph(f"<b>Corresponding author's full name:</b> {AUTHOR}", body))
    story.append(Paragraph(f"<b>Email address:</b> {EMAIL}", body))

    story.append(Paragraph("1-2. Use of AI Tools", h2))
    story.append(Paragraph(
        "Based on information obtained from all co-authors, the corresponding author "
        "must select exactly one of the following options:", body))
    for i, opt in enumerate(OPTIONS, 1):
        mark = "[X]" if i == SELECTED_OPTION else "[ ]"
        story.append(Paragraph(f"{mark}  {opt}", ParagraphStyle(
            "opt", parent=body, leftIndent=14, spaceAfter=2)))

    story.append(Paragraph("1-3. Details of Uses Subject to Mandatory Disclosure", h2))
    story.append(Paragraph("Provide the following information for each use:", body))
    data = [[Paragraph(t, cellb) for t in TABLE_HEADER]]
    for row in TABLE_ROWS:
        data.append([Paragraph(t, cell) for t in row])
    tbl = Table(data, colWidths=[8*mm, 31*mm, 24*mm, 35*mm, 72*mm], repeatRows=1)
    tbl.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#666666")),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8e8e8")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    story.append(tbl)
    story.append(Spacer(1, 3))
    story.append(Paragraph(
        "<i>If there were no uses subject to mandatory disclosure, enter \u201cNone.\u201d</i>", small))

    story.append(Paragraph(
        "1-4. Details of Uses for Which Disclosure Is Recommended (Optional)", h2))
    story.append(Paragraph("Tool name and type of use:", body))
    story.append(Paragraph(RECOMMENDED, body))

    story.append(Paragraph("1-5. Declaration Included in the Main Paper", h2))
    story.append(Paragraph(
        "The corresponding author confirms that the submitted version of the paper "
        "includes a section titled \u201cDeclaration of AI Use.\u201d", body))
    story.append(Paragraph(f"<b>Page number:</b> {DECLARATION_PAGE}", body))
    story.append(Paragraph("Exact text of the declaration as it appears in the paper:", body))
    story.append(Paragraph(
        '<font color="#444444">' + DECLARATION_TEXT + "</font>",
        ParagraphStyle("quotex", parent=body, leftIndent=14, rightIndent=10,
                       backColor=colors.HexColor("#f3f3f3"), borderPadding=5)))

    story.append(Paragraph("1-6. Corresponding Author's Confirmation and Undertaking", h2))
    story.append(Paragraph("As the corresponding author of this paper, I confirm that:", body))
    for i, text in enumerate(CONFIRMATIONS, 1):
        story.append(Paragraph(f"{i}.  {text}", ParagraphStyle(
            "num", parent=body, leftIndent=14, spaceAfter=2)))
    story.append(Spacer(1, 3))
    story.append(Paragraph(
        "By signing this document, I confirm the accuracy of the information provided "
        "and accept responsibility for complying with these guidelines.", body))
    story.append(Spacer(1, 6))
    for label, value in SIGNATURE_BLOCK:
        if label == "Signature:":
            story.append(Paragraph(f"<b>{label}</b>", body))
            with PILImage.open(SIGNATURE_PNG) as im:
                iw, ih = im.size
            sh = 38 * mm
            story.append(RLImage(str(SIGNATURE_PNG), width=sh * iw / ih, height=sh))
            story.append(Paragraph(
                f"<i>{AUTHOR} (signed electronically, {DATE})</i>", body))
        else:
            story.append(Paragraph(f"<b>{label}</b> {value}", body))

    story.append(PageBreak())
    for kind, text in PART_II:
        t = (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))
        t = t.replace("\u201c", "“").replace("\u201d", "”")
        if kind == "h1":
            story.append(Paragraph(t, h1))
        elif kind == "h2":
            story.append(Paragraph(t, h2))
        elif kind == "h3":
            story.append(Paragraph(t, h3))
        elif kind == "li":
            story.append(Paragraph("•  " + t, ParagraphStyle(
                "bul", parent=body, leftIndent=14, spaceAfter=2)))
        else:
            if t.startswith("Scenario"):
                story.append(Paragraph("<b>" + t + "</b>", body))
            elif t.startswith("Note"):
                story.append(Paragraph("<b>" + t[:t.find(".") + 1] + "</b>" + t[t.find(".") + 1:], body))
            else:
                story.append(Paragraph(t, body))

    doc = SimpleDocTemplate(str(path), pagesize=A4,
                            leftMargin=18*mm, rightMargin=18*mm,
                            topMargin=16*mm, bottomMargin=16*mm,
                            title="Corresponding Author's Disclosure and Undertaking Form - Amirali Marjani",
                            author=AUTHOR)

    def footer(canv, d):
        canv.setFont("Helvetica", 7.5)
        canv.setFillColor(colors.HexColor("#555555"))
        canv.drawString(18*mm, 9*mm, "AI Use Disclosure and Undertaking Form - Amirali Marjani - " + DATE)
        canv.drawRightString(A4[0] - 18*mm, 9*mm, "Page %d" % d.page)

    doc.build(story, onFirstPage=footer, onLaterPages=footer)


if __name__ == "__main__":
    build_docx(OUT / (BASE + ".docx"))
    build_pdf(OUT / (BASE + ".pdf"))
    print("wrote:", OUT / (BASE + ".docx"))
    print("wrote:", OUT / (BASE + ".pdf"))
