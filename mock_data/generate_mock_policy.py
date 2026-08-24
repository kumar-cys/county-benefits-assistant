"""Generate a realistic mock county benefits policy PDF for testing.

Creates a ~20-page PDF with proper hierarchical section/clause numbering:
  Section 1, 1.1, 1.1.1 (clause level)

Covers: General Provisions, Eligibility, Income & Assets, Application Process,
        Documentation Requirements, Benefits Types, Appeals, Renewals,
        Privacy & Data, Contact Information.

Run: python -m mock_data.generate_mock_policy
"""

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    PageBreak,
    Table,
    TableStyle,
)
from reportlab.lib import colors
import os


def generate_mock_policy(output_path: str = None):
    """Generate the mock policy PDF."""
    if output_path is None:
        output_path = os.path.join(os.path.dirname(__file__), "county_benefits_policy.pdf")

    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        topMargin=1 * inch,
        bottomMargin=1 * inch,
        leftMargin=1 * inch,
        rightMargin=1 * inch,
    )

    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        "PolicyTitle",
        parent=styles["Title"],
        fontSize=22,
        spaceAfter=30,
        alignment=TA_CENTER,
    )
    section_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading1"],
        fontSize=16,
        spaceBefore=20,
        spaceAfter=12,
        textColor=colors.HexColor("#1a365d"),
    )
    subsection_style = ParagraphStyle(
        "SubsectionHeading",
        parent=styles["Heading2"],
        fontSize=13,
        spaceBefore=14,
        spaceAfter=8,
        textColor=colors.HexColor("#2d4a7a"),
    )
    clause_style = ParagraphStyle(
        "ClauseHeading",
        parent=styles["Heading3"],
        fontSize=11,
        spaceBefore=10,
        spaceAfter=6,
        textColor=colors.HexColor("#4a5568"),
    )
    body_style = ParagraphStyle(
        "PolicyBody",
        parent=styles["Normal"],
        fontSize=10,
        leading=14,
        spaceAfter=8,
        alignment=TA_JUSTIFY,
    )
    note_style = ParagraphStyle(
        "PolicyNote",
        parent=styles["Normal"],
        fontSize=9,
        leading=12,
        spaceAfter=6,
        leftIndent=20,
        textColor=colors.HexColor("#666666"),
        fontName="Helvetica-Oblique",
    )

    elements = []

    # ── Title Page ──────────────────────────────────────────────────
    elements.append(Spacer(1, 2 * inch))
    elements.append(Paragraph("RIVERSIDE COUNTY", title_style))
    elements.append(Paragraph("DEPARTMENT OF PUBLIC SOCIAL SERVICES", ParagraphStyle(
        "Subtitle", parent=styles["Heading2"], alignment=TA_CENTER, spaceAfter=20,
    )))
    elements.append(Paragraph("BENEFITS POLICY MANUAL", ParagraphStyle(
        "ManualTitle", parent=styles["Title"], fontSize=18, alignment=TA_CENTER, spaceAfter=30,
    )))
    elements.append(Paragraph("Effective Date: January 1, 2026", ParagraphStyle(
        "Effective", parent=styles["Normal"], alignment=TA_CENTER, fontSize=12, spaceAfter=10,
    )))
    elements.append(Paragraph("Version 2026-Q1", ParagraphStyle(
        "Version", parent=styles["Normal"], alignment=TA_CENTER, fontSize=11, spaceAfter=20,
    )))
    elements.append(Paragraph(
        "This manual contains the official policies and procedures governing the "
        "administration of public assistance benefits in Riverside County. All staff "
        "must adhere to these policies when processing applications, determining "
        "eligibility, and administering benefits.",
        ParagraphStyle("Intro", parent=body_style, alignment=TA_CENTER),
    ))
    elements.append(PageBreak())

    # ── Section 1: General Provisions ───────────────────────────────
    elements.append(Paragraph("Section 1: General Provisions", section_style))

    elements.append(Paragraph("1.1 Purpose and Scope", subsection_style))
    elements.append(Paragraph(
        "1.1.1 This policy manual establishes the rules, procedures, and guidelines "
        "for the administration of all public assistance programs operated by the "
        "Riverside County Department of Public Social Services (DPSS). These programs "
        "include General Relief (GR), CalFresh (SNAP), Medi-Cal, CalWORKs, and "
        "Housing Assistance.",
        body_style,
    ))
    elements.append(Paragraph(
        "1.1.2 All county employees, contractors, and agents involved in benefits "
        "administration shall comply with the provisions set forth in this manual. "
        "Failure to comply may result in disciplinary action as outlined in Section 9.",
        body_style,
    ))

    elements.append(Paragraph("1.2 Definitions", subsection_style))
    elements.append(Paragraph(
        "1.2.1 'Applicant' means any individual who has submitted a completed "
        "application for benefits, either in person, by mail, online, or through "
        "an authorized representative.",
        body_style,
    ))
    elements.append(Paragraph(
        "1.2.2 'Benefit Period' means the duration for which benefits are authorized, "
        "typically 12 months from the date of approval, unless otherwise specified "
        "by the specific program regulations.",
        body_style,
    ))
    elements.append(Paragraph(
        "1.2.3 'Household' means all individuals residing together who purchase "
        "and prepare food together. Spouses and children under 22 living with their "
        "parents are always considered part of the same household regardless of "
        "food purchase arrangements.",
        body_style,
    ))
    elements.append(Paragraph(
        "1.2.4 'Authorized Representative' means any individual designated by the "
        "applicant or recipient, in writing, to act on their behalf in matters "
        "related to the application for or receipt of benefits.",
        body_style,
    ))

    elements.append(Paragraph("1.3 Non-Discrimination Policy", subsection_style))
    elements.append(Paragraph(
        "1.3.1 The county shall not discriminate against any applicant or recipient "
        "on the basis of race, color, national origin, sex, age, disability, religion, "
        "sexual orientation, gender identity, marital status, or political affiliation "
        "in the administration of any benefits program.",
        body_style,
    ))

    elements.append(PageBreak())

    # ── Section 2: Eligibility Requirements ─────────────────────────
    elements.append(Paragraph("Section 2: Eligibility Requirements", section_style))

    elements.append(Paragraph("2.1 Residency Requirements", subsection_style))
    elements.append(Paragraph(
        "2.1.1 To be eligible for county benefits, an applicant must be a resident "
        "of Riverside County at the time of application and must intend to remain "
        "a resident. Temporary absences of up to 90 days do not affect residency "
        "status, provided the applicant maintains a permanent dwelling in the county.",
        body_style,
    ))
    elements.append(Paragraph(
        "2.1.2 Proof of residency may be established through any of the following: "
        "a current lease or mortgage statement, utility bills dated within the last "
        "60 days, a California driver's license or state ID with a Riverside County "
        "address, official mail received at a Riverside County address, or a signed "
        "statement from a landlord or shelter provider.",
        body_style,
    ))
    elements.append(Paragraph(
        "Note: Homeless individuals are exempt from the requirement to provide a "
        "fixed address. A statement of intent to reside in Riverside County is "
        "sufficient for homeless applicants.",
        note_style,
    ))

    elements.append(Paragraph("2.2 Age Requirements", subsection_style))
    elements.append(Paragraph(
        "2.2.1 General Relief is available to adults aged 18 and older who are not "
        "eligible for any other public assistance program. Individuals aged 60 and "
        "older may qualify for enhanced General Relief benefits at 115% of the "
        "standard grant amount.",
        body_style,
    ))
    elements.append(Paragraph(
        "2.2.2 CalWORKs is available to families with children under 18 years of age, "
        "or children aged 18 who are full-time students and expected to graduate "
        "before their 19th birthday.",
        body_style,
    ))

    elements.append(Paragraph("2.3 Citizenship and Immigration Status", subsection_style))
    elements.append(Paragraph(
        "2.3.1 U.S. citizens and qualified non-citizens are eligible for all benefits "
        "programs. Qualified non-citizens include lawful permanent residents (LPRs), "
        "refugees, asylees, individuals granted withholding of deportation, Cuban/Haitian "
        "entrants, and victims of trafficking.",
        body_style,
    ))
    elements.append(Paragraph(
        "2.3.2 LPRs must have maintained their status for at least 5 years (the "
        "'5-year bar') before becoming eligible for CalFresh and CalWORKs benefits. "
        "Exceptions apply to LPRs who are children under 18, individuals receiving "
        "disability benefits, or veterans and active-duty military personnel and their "
        "families.",
        body_style,
    ))

    elements.append(PageBreak())

    # ── Section 3: Income and Asset Limits ──────────────────────────
    elements.append(Paragraph("Section 3: Income and Asset Limits", section_style))

    elements.append(Paragraph("3.1 Gross Income Limits", subsection_style))
    elements.append(Paragraph(
        "3.1.1 The gross monthly income limit for CalFresh is set at 200% of the "
        "Federal Poverty Level (FPL). For a household of one, this is $2,430 per "
        "month. For a household of two, the limit is $3,288. For each additional "
        "household member, add $858.",
        body_style,
    ))
    elements.append(Paragraph(
        "3.1.2 Net monthly income, after allowable deductions, must not exceed 100% "
        "of the FPL. Allowable deductions include a standard deduction of $198 for "
        "households of 1-3 members ($228 for 4 members, $267 for 5, $306 for 6+), "
        "20% of earned income, dependent care costs up to $200/month per child under "
        "2 ($175 for others), court-ordered child support payments, and excess shelter "
        "costs exceeding 50% of the household's adjusted income.",
        body_style,
    ))

    elements.append(Paragraph("3.2 Asset Limits", subsection_style))
    elements.append(Paragraph(
        "3.2.1 For General Relief, countable assets must not exceed $3,000 for an "
        "individual. Countable assets include cash, checking and savings accounts, "
        "stocks, bonds, and real property other than the applicant's primary residence.",
        body_style,
    ))
    elements.append(Paragraph(
        "3.2.2 The following assets are excluded from the asset test: the applicant's "
        "primary residence and the lot on which it sits, one vehicle per household "
        "member (up to a fair market value of $15,000), personal property and household "
        "goods, life insurance policies with a combined face value under $1,500, "
        "burial plots and up to $1,500 in burial funds per household member, and "
        "tools and equipment required for employment.",
        body_style,
    ))
    elements.append(Paragraph(
        "Note: CalFresh has eliminated the asset test as of 2024. CalFresh eligibility "
        "is determined solely based on income.",
        note_style,
    ))

    elements.append(Paragraph("3.3 Income Verification", subsection_style))
    elements.append(Paragraph(
        "3.3.1 All income must be verified through documentary evidence. Acceptable "
        "forms of income verification include: pay stubs from the most recent 30-day "
        "period (minimum 2 consecutive stubs), employer verification letter on company "
        "letterhead, tax returns from the most recent filing year, Social Security "
        "benefit verification letters, bank statements showing regular deposits, or "
        "self-employment income records including profit-and-loss statements.",
        body_style,
    ))
    elements.append(Paragraph(
        "3.3.2 When an applicant is unable to provide income documentation, the "
        "caseworker shall use electronic verification systems (EV) including IEVS "
        "(Income and Eligibility Verification System) and The Work Number database. "
        "If electronic verification is also unavailable, the caseworker may accept a "
        "signed declaration of income under penalty of perjury.",
        body_style,
    ))

    elements.append(PageBreak())

    # ── Section 4: Application Process ──────────────────────────────
    elements.append(Paragraph("Section 4: Application Process", section_style))

    elements.append(Paragraph("4.1 Application Submission", subsection_style))
    elements.append(Paragraph(
        "4.1.1 Applications may be submitted through any of the following channels: "
        "in person at any DPSS office during business hours (Monday through Friday, "
        "8:00 AM to 5:00 PM), by mail to the DPSS Central Processing Unit, online "
        "through the county's BenefitsCal portal, by fax to (555) 100-2001, or "
        "through an authorized representative.",
        body_style,
    ))
    elements.append(Paragraph(
        "4.1.2 An application is considered filed on the date it is received by the "
        "county, regardless of whether it is complete. The filing date establishes "
        "the beginning of the benefits period for approved cases.",
        body_style,
    ))

    elements.append(Paragraph("4.2 Processing Timelines", subsection_style))
    elements.append(Paragraph(
        "4.2.1 CalFresh applications must be processed within 30 calendar days of the "
        "filing date. Expedited CalFresh service must be provided within 3 calendar "
        "days for households with gross monthly income below $150 and liquid assets "
        "below $100, or households whose combined monthly gross income and liquid "
        "assets are less than the household's monthly rent/mortgage plus utilities.",
        body_style,
    ))
    elements.append(Paragraph(
        "4.2.2 General Relief applications must be processed within 45 calendar days. "
        "Emergency General Relief (for applicants who are homeless or have less than "
        "$50 in available resources) must be processed within 3 business days.",
        body_style,
    ))
    elements.append(Paragraph(
        "4.2.3 Medi-Cal applications must be processed within 45 calendar days for "
        "non-disability cases and 90 calendar days for cases requiring a disability "
        "determination.",
        body_style,
    ))

    elements.append(Paragraph("4.3 Interview Requirements", subsection_style))
    elements.append(Paragraph(
        "4.3.1 An eligibility interview is required for all benefits programs. The "
        "interview may be conducted in person at a DPSS office, by telephone, or by "
        "video conference. The applicant must be offered a choice of interview method.",
        body_style,
    ))
    elements.append(Paragraph(
        "4.3.2 If an applicant fails to attend a scheduled interview, the county must "
        "send a Notice of Missed Interview (Form MI-100) within 2 business days. The "
        "applicant has 30 days from the original filing date to reschedule. If the "
        "applicant does not respond, the application shall be denied for failure to "
        "complete the application process.",
        body_style,
    ))

    elements.append(PageBreak())

    # ── Section 5: Documentation Requirements ───────────────────────
    elements.append(Paragraph("Section 5: Documentation Requirements", section_style))

    elements.append(Paragraph("5.1 Required Documents", subsection_style))
    elements.append(Paragraph(
        "5.1.1 All applicants must provide the following documentation: proof of "
        "identity (government-issued photo ID, birth certificate, passport, or school "
        "ID for minors), proof of residency (see Section 2.1.2), Social Security "
        "Number or proof of application for SSN, proof of income for all household "
        "members (see Section 3.3.1), and proof of citizenship or eligible immigration "
        "status.",
        body_style,
    ))
    elements.append(Paragraph(
        "5.1.2 Additional documents may be required depending on the program: "
        "CalWORKs applicants must provide proof of pregnancy (if applicable), school "
        "enrollment for children 6-18, and immunization records for children under 6. "
        "Housing Assistance applicants must provide current lease agreement and landlord "
        "contact information.",
        body_style,
    ))

    elements.append(Paragraph("5.2 Document Submission Deadlines", subsection_style))
    elements.append(Paragraph(
        "5.2.1 Applicants have 10 calendar days from the date of the eligibility "
        "interview to submit all required documentation. An extension of up to 30 "
        "additional days may be granted upon request if the applicant demonstrates "
        "good cause for the delay.",
        body_style,
    ))
    elements.append(Paragraph(
        "5.2.2 Good cause for delayed document submission includes: hospitalization "
        "or serious illness, natural disaster, death in the immediate family, "
        "inability to obtain records from third parties despite reasonable effort, or "
        "other circumstances beyond the applicant's control as determined by the "
        "caseworker supervisor.",
        body_style,
    ))

    elements.append(Paragraph("5.3 Document Retention", subsection_style))
    elements.append(Paragraph(
        "5.3.1 All documents submitted by applicants and recipients shall be retained "
        "in the case file for a minimum of 3 years after the case is closed. "
        "Electronic copies stored in the county's document management system satisfy "
        "this requirement. Original documents must be returned to the applicant upon "
        "request within 10 business days.",
        body_style,
    ))

    elements.append(PageBreak())

    # ── Section 6: Benefits Types and Amounts ───────────────────────
    elements.append(Paragraph("Section 6: Benefits Types and Amounts", section_style))

    elements.append(Paragraph("6.1 General Relief", subsection_style))
    elements.append(Paragraph(
        "6.1.1 The maximum monthly General Relief grant for an individual is $425. "
        "For applicants aged 60 and older or those with verified disabilities, the "
        "enhanced grant amount is $488.75 (115% of the standard grant). Benefits are "
        "issued on the 1st of each month via Electronic Benefit Transfer (EBT) card.",
        body_style,
    ))
    elements.append(Paragraph(
        "6.1.2 General Relief recipients who participate in the county's Workforce "
        "Development Program (WDP) are eligible for an additional $75 per month "
        "transportation supplement and up to $500 per year for work-related clothing "
        "and supplies.",
        body_style,
    ))

    elements.append(Paragraph("6.2 CalFresh (SNAP)", subsection_style))
    elements.append(Paragraph(
        "6.2.1 CalFresh benefit amounts are calculated using the Thrifty Food Plan "
        "formula. The maximum monthly allotment by household size is: 1 person — $292, "
        "2 persons — $535, 3 persons — $766, 4 persons — $973, 5 persons — $1,155, "
        "6 persons — $1,386, 7 persons — $1,532, 8 persons — $1,751. For each "
        "additional person, add $219.",
        body_style,
    ))
    elements.append(Paragraph(
        "6.2.2 The minimum CalFresh benefit is $23 per month for households of 1-2 "
        "persons. No household shall receive less than this amount if determined "
        "eligible.",
        body_style,
    ))

    elements.append(Paragraph("6.3 CalWORKs", subsection_style))
    elements.append(Paragraph(
        "6.3.1 CalWORKs cash aid is based on the Minimum Basic Standards of Adequate "
        "Care (MBSAC). The Maximum Aid Payment (MAP) for Region 1 (which includes "
        "Riverside County) is: 1 person — $589, 2 persons — $968, 3 persons — $1,199, "
        "4 persons — $1,422, 5 persons — $1,618. For each additional person, add $196.",
        body_style,
    ))
    elements.append(Paragraph(
        "6.3.2 CalWORKs recipients are subject to a 48-month time limit on cash "
        "assistance. Time limit exemptions may be granted for individuals who are "
        "disabled, over age 60, caring for a disabled family member, pregnant or "
        "caring for a child under 12 months, or victims of domestic violence with "
        "an active safety plan.",
        body_style,
    ))

    elements.append(Paragraph("6.4 Housing Assistance", subsection_style))
    elements.append(Paragraph(
        "6.4.1 The county's Housing Assistance Program provides rental subsidies to "
        "eligible low-income households. The subsidy covers the difference between "
        "30% of the household's adjusted monthly income and the Fair Market Rent "
        "(FMR) for the area, up to the maximum FMR: Studio — $1,250, 1-bedroom — "
        "$1,450, 2-bedroom — $1,825, 3-bedroom — $2,350, 4-bedroom — $2,600.",
        body_style,
    ))

    elements.append(PageBreak())

    # ── Section 7: Appeals Process ──────────────────────────────────
    elements.append(Paragraph("Section 7: Appeals Process", section_style))

    elements.append(Paragraph("7.1 Right to Appeal", subsection_style))
    elements.append(Paragraph(
        "7.1.1 Any applicant or recipient has the right to appeal any action taken by "
        "the county that affects their benefits, including denial, reduction, "
        "suspension, or termination of benefits. The appeal must be filed within 90 "
        "calendar days of the date on the Notice of Action.",
        body_style,
    ))

    elements.append(Paragraph("7.2 Appeal Procedures", subsection_style))
    elements.append(Paragraph(
        "7.2.1 Appeals may be filed in writing, in person, by telephone, or online. "
        "The county must provide a State Hearing request form (Form SHR-100) to any "
        "individual who expresses a desire to appeal. Appeals are processed through "
        "the California Department of Social Services State Hearings Division.",
        body_style,
    ))
    elements.append(Paragraph(
        "7.2.2 A State Hearing must be scheduled within 30 days of the appeal filing "
        "date. The claimant must receive at least 10 days' notice of the hearing date, "
        "time, and location. The claimant may represent themselves or designate an "
        "authorized representative, including legal counsel.",
        body_style,
    ))

    elements.append(Paragraph("7.3 Aid Pending Appeal", subsection_style))
    elements.append(Paragraph(
        "7.3.1 If the appeal is filed before the effective date of the adverse action "
        "(as stated on the Notice of Action), the recipient's benefits shall continue "
        "at the current level ('aid paid pending') until the hearing decision is "
        "rendered. The recipient must explicitly request aid paid pending at the time "
        "of filing the appeal.",
        body_style,
    ))
    elements.append(Paragraph(
        "7.3.2 If the hearing decision upholds the county's action, the recipient "
        "may be required to repay any benefits received as aid paid pending that "
        "exceed what they were entitled to receive. Repayment may be through "
        "voluntary agreement or involuntary recoupment from future benefits at a "
        "rate not exceeding 10% of the monthly grant.",
        body_style,
    ))

    elements.append(PageBreak())

    # ── Section 8: Renewals and Recertification ─────────────────────
    elements.append(Paragraph("Section 8: Renewals and Recertification", section_style))

    elements.append(Paragraph("8.1 Recertification Periods", subsection_style))
    elements.append(Paragraph(
        "8.1.1 CalFresh recertification is required every 12 months for most "
        "households. Households consisting entirely of elderly (60+) or disabled "
        "members with no earned income are eligible for 36-month certification periods.",
        body_style,
    ))
    elements.append(Paragraph(
        "8.1.2 General Relief recertification is required every 3 months. Recipients "
        "must complete a redetermination questionnaire (Form RD-200) and provide "
        "updated income documentation.",
        body_style,
    ))

    elements.append(Paragraph("8.2 Renewal Process", subsection_style))
    elements.append(Paragraph(
        "8.2.1 The county shall mail a recertification packet to the recipient at "
        "least 30 days before the end of the current benefit period. The packet "
        "includes the recertification form, a list of required documents, and a "
        "pre-scheduled interview date and time.",
        body_style,
    ))
    elements.append(Paragraph(
        "8.2.2 If a recipient does not return the recertification form by the end "
        "of the benefit period, benefits shall be discontinued on the last day of "
        "the benefit period. The recipient has 30 days after discontinuance to submit "
        "the form and request reinstatement without needing to file a new application. "
        "After 30 days, a new application is required.",
        body_style,
    ))

    elements.append(Paragraph("8.3 Mid-Period Changes", subsection_style))
    elements.append(Paragraph(
        "8.3.1 Recipients must report any changes in household composition, income, "
        "address, or other relevant circumstances within 10 calendar days of the "
        "change. Failure to report changes may result in an overpayment, which the "
        "recipient will be required to repay.",
        body_style,
    ))
    elements.append(Paragraph(
        "8.3.2 When a change is reported, the county shall determine whether the "
        "change affects eligibility or benefit amount and send a Notice of Action "
        "within 10 business days. Increases in benefits due to loss of income shall "
        "be effective immediately; decreases due to increased income shall be "
        "effective on the first of the month following the required 10-day notice.",
        body_style,
    ))

    elements.append(PageBreak())

    # ── Section 9: Privacy and Data Protection ──────────────────────
    elements.append(Paragraph("Section 9: Privacy and Data Protection", section_style))

    elements.append(Paragraph("9.1 Confidentiality", subsection_style))
    elements.append(Paragraph(
        "9.1.1 All information obtained from applicants and recipients during the "
        "benefits application and administration process is confidential and shall "
        "not be disclosed to any person or entity not directly involved in the "
        "administration of the benefits program, except as required by law.",
        body_style,
    ))
    elements.append(Paragraph(
        "9.1.2 Authorized disclosures include: sharing with other government agencies "
        "for the purpose of verifying eligibility (with applicant consent), responding "
        "to court orders and subpoenas, reporting suspected fraud to the District "
        "Attorney's office, and providing aggregate statistical data that does not "
        "identify individuals.",
        body_style,
    ))

    elements.append(Paragraph("9.2 Data Security", subsection_style))
    elements.append(Paragraph(
        "9.2.1 All electronic records containing personally identifiable information "
        "(PII) must be stored in encrypted systems that comply with NIST 800-53 "
        "security controls. Access to case records is limited to authorized staff "
        "on a need-to-know basis, logged through the county's access control system.",
        body_style,
    ))

    elements.append(PageBreak())

    # ── Section 10: Contact Information ─────────────────────────────
    elements.append(Paragraph("Section 10: Contact Information and Office Locations", section_style))

    elements.append(Paragraph("10.1 Main Office", subsection_style))
    elements.append(Paragraph(
        "10.1.1 The main DPSS office is located at 4060 County Center Drive, "
        "Riverside, CA 92503. Office hours are Monday through Friday, 8:00 AM to "
        "5:00 PM, excluding county-observed holidays. The main phone number is "
        "(555) 100-2000.",
        body_style,
    ))

    elements.append(Paragraph("10.2 Specialized Units", subsection_style))

    # Contact table
    contact_data = [
        ["Unit", "Extension", "Room", "Hours"],
        ["Eligibility Unit", "ext. 204", "Room 210", "8am–5pm Mon–Fri"],
        ["Financial Assessment", "ext. 301", "Room 215", "8am–5pm Mon–Fri"],
        ["Appeals Office", "ext. 450", "Room 305", "8am–4:30pm Mon–Fri"],
        ["Renewal Processing", "ext. 215", "Room 220", "8am–5pm Mon–Fri"],
        ["Document Intake", "ext. 120", "Room 105", "8am–4pm Mon–Fri"],
        ["Housing Assistance", "ext. 340", "Room 401", "8am–5pm Mon–Thu"],
        ["Health Benefits", "ext. 260", "Room 310", "8am–5pm Mon–Fri"],
        ["SNAP (CalFresh)", "ext. 180", "Room 112", "8am–5pm Mon–Fri"],
        ["Fraud Hotline", "ext. 999", "N/A", "24/7"],
    ]

    table = Table(contact_data, colWidths=[2 * inch, 1.2 * inch, 1.2 * inch, 1.6 * inch])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a365d")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cccccc")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f7fafc")]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    elements.append(table)

    elements.append(Spacer(1, 20))
    elements.append(Paragraph(
        "10.2.1 For questions not covered by this manual, or for assistance in "
        "languages other than English, please call the General Benefits Helpline "
        "at (555) 100-2000. Translation services are available in Spanish, Vietnamese, "
        "Mandarin, Korean, and Tagalog.",
        body_style,
    ))

    # Build the PDF
    doc.build(elements)
    return output_path


if __name__ == "__main__":
    path = generate_mock_policy()
    print(f"Generated mock policy PDF: {path}")
