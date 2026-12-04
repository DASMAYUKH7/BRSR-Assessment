import streamlit as st
import pandas as pd
import pdfplumber
import re
from io import BytesIO

# ----------------------------------
# PAGE CONFIGURATION
# ----------------------------------

st.set_page_config(
    page_title="BRSR ESG Data Extraction Tool",
    page_icon="🌱",
    layout="wide"
)

# ----------------------------------
# APPLICATION HEADER
# ----------------------------------

st.title("🌱 BRSR ESG Data Extraction Platform")

st.markdown("""
### Business Responsibility and Sustainability Reporting

Upload the BRSR Report of any Indian company
to extract ESG information across the nine
NGRBC principles.

**Features**
- PDF Data Extraction
- BRSR Section Identification
- ESG Indicator Identification
- NGRBC Principle Classification
- Downloadable CSV Reports
""")

st.divider()


# ----------------------------------
# ESG KEYWORD DICTIONARY
# ----------------------------------

ESG_KEYWORDS = {

    "Energy Consumption": [
        "total energy consumption",
        "renewable energy",
        "non-renewable energy",
        "energy intensity",
        "electricity consumption"
    ],

    "Greenhouse Gas Emissions": [
        "scope 1",
        "scope 2",
        "scope 3",
        "greenhouse gas",
        "ghg emissions",
        "carbon emissions",
        "emission intensity"
    ],

    "Water Management": [
        "water withdrawal",
        "water consumption",
        "water discharge",
        "water intensity",
        "water recycled",
        "water reused"
    ],

    "Waste Management": [
        "waste generated",
        "waste recycled",
        "waste disposed",
        "hazardous waste",
        "non-hazardous waste",
        "plastic waste",
        "e-waste"
    ],

    "Employee Information": [
        "total employees",
        "permanent employees",
        "other than permanent employees",
        "total workers",
        "female employees",
        "male employees",
        "differently abled employees"
    ],

    "Health and Safety": [
        "lost time injury",
        "lost time injury frequency rate",
        "fatalities",
        "recordable work-related injuries",
        "occupational health",
        "safety incidents"
    ],

    "Training and Development": [
        "training hours",
        "skill development",
        "employee training",
        "performance reviews",
        "career development"
    ],

    "Diversity and Inclusion": [
        "gender diversity",
        "women employees",
        "female representation",
        "differently abled",
        "diversity and inclusion"
    ],

    "Corporate Social Responsibility": [
        "csr expenditure",
        "csr activities",
        "corporate social responsibility",
        "community development",
        "social impact"
    ],

    "Governance": [
        "board of directors",
        "independent directors",
        "board composition",
        "ethics",
        "anti-corruption",
        "whistle blower",
        "conflict of interest"
    ],

    "Supply Chain ESG": [
        "value chain partners",
        "supplier assessment",
        "supplier sustainability",
        "supply chain",
        "vendor assessment"
    ],

    "Human Rights": [
        "human rights",
        "child labour",
        "forced labour",
        "minimum wages",
        "grievance mechanism"
    ],

    "Biodiversity": [
        "biodiversity",
        "ecosystem",
        "protected areas",
        "habitat conservation"
    ]
}


# ----------------------------------
# NGRBC PRINCIPLES
# ----------------------------------

NGRBC_PRINCIPLES = {

    "Principle 1":
    "Ethics, Transparency and Accountability",

    "Principle 2":
    "Sustainable and Safe Goods and Services",

    "Principle 3":
    "Employee Wellbeing",

    "Principle 4":
    "Stakeholder Engagement",

    "Principle 5":
    "Human Rights",

    "Principle 6":
    "Environment Protection",

    "Principle 7":
    "Responsible Policy Advocacy",

    "Principle 8":
    "Inclusive Growth",

    "Principle 9":
    "Consumer Value and Responsibility"
}


# ----------------------------------
# PDF EXTRACTION FUNCTION
# ----------------------------------

@st.cache_data(show_spinner=False)
def extract_pdf_data(pdf_bytes):

    extracted_pages = []
    extracted_tables = []

    with pdfplumber.open(BytesIO(pdf_bytes)) as pdf:

        total_pages = len(pdf.pages)

        for page_number, page in enumerate(pdf.pages, start=1):

            text = page.extract_text() or ""

            extracted_pages.append({
                "Page": page_number,
                "Text": text
            })

            try:
                tables = page.extract_tables()

                for table_number, table in enumerate(tables, start=1):

                    for row_number, row in enumerate(table, start=1):

                        extracted_tables.append({
                            "Page": page_number,
                            "Table": table_number,
                            "Row": row_number,
                            "Values": " | ".join(
                                str(cell).replace("\n", " ")
                                if cell is not None else ""
                                for cell in row
                            )
                        })

            except Exception:
                pass

    return extracted_pages, extracted_tables, total_pages


# ----------------------------------
# ESG INDICATOR EXTRACTION
# ----------------------------------

def extract_esg_indicators(pages):

    results = []

    for page in pages:

        page_number = page["Page"]
        text = page["Text"]

        lines = text.split("\n")

        for line_number, line in enumerate(lines):

            normalized_line = re.sub(
                r"\s+", " ", line.lower()
            ).strip()

            for category, keywords in ESG_KEYWORDS.items():

                matched_keywords = [
                    keyword
                    for keyword in keywords
                    if keyword in normalized_line
                ]

                if matched_keywords:

                    results.append({
                        "Page": page_number,
                        "Line": line_number + 1,
                        "ESG Category": category,
                        "Matched Keyword": ", ".join(
                            matched_keywords
                        ),
                        "Extracted Information": line.strip()
                    })

    return pd.DataFrame(results)


# ----------------------------------
# BRSR SECTION IDENTIFICATION
# ----------------------------------

def identify_brsr_sections(pages):

    section_patterns = {

        "Section A":
        r"section\s*a\s*[:\-–]?\s*general disclosures",

        "Section B":
        r"section\s*b\s*[:\-–]?\s*management and process disclosures",

        "Section C":
        r"section\s*c\s*[:\-–]?\s*principle wise performance disclosures"
    }

    results = []

    for page in pages:

        normalized_text = re.sub(
            r"\s+", " ", page["Text"].lower()
        )

        for section, pattern in section_patterns.items():

            if re.search(pattern, normalized_text):

                results.append({
                    "Section": section,
                    "Page": page["Page"]
                })

    return pd.DataFrame(results).drop_duplicates()


# ----------------------------------
# NGRBC PRINCIPLE EXTRACTION
# ----------------------------------

def extract_ngbrc_principles(pages):

    results = []

    pattern = (
        r"\b(?:principle|p)\s*[-:]?\s*([1-9])\b"
    )

    for page in pages:

        lines = page["Text"].split("\n")

        for line in lines:

            matches = re.findall(
                pattern,
                line,
                flags=re.IGNORECASE
            )

            for match in matches:

                principle = f"Principle {match}"

                results.append({
                    "Principle": principle,
                    "Description": NGRBC_PRINCIPLES.get(
                        principle, ""
                    ),
                    "Page": page["Page"],
                    "Extracted Information": line.strip()
                })

    return pd.DataFrame(results)


# ----------------------------------
# NUMERICAL VALUE IDENTIFICATION
# ----------------------------------

def extract_numerical_indicators(esg_df):

    if esg_df.empty:
        return pd.DataFrame()

    results = []

    number_pattern = (
        r"(?<![A-Za-z0-9])"
        r"[-+]?"
        r"(?:\d{1,3}(?:,\d{3})+|\d+)"
        r"(?:\.\d+)?"
        r"%?"
        r"(?![A-Za-z0-9])"
    )

    for _, row in esg_df.iterrows():

        text = row["Extracted Information"]

        numbers = re.findall(
            number_pattern,
            text
        )

        if numbers:

            results.append({
                "Page": row["Page"],
                "ESG Category": row["ESG Category"],
                "Indicator": row["Matched Keyword"],
                "Potential Numerical Values": ", ".join(numbers),
                "Source Text": text
            })

    return pd.DataFrame(results)


# ----------------------------------
# CSV DOWNLOAD FUNCTION
# ----------------------------------

def download_csv(df, filename, label):

    csv = df.to_csv(index=False).encode("utf-8-sig")

    st.download_button(
        label=label,
        data=csv,
        file_name=filename,
        mime="text/csv"
    )


# ----------------------------------
# PDF UPLOAD
# ----------------------------------

uploaded_file = st.file_uploader(
    "Upload Company BRSR Report",
    type=["pdf"]
)


# ----------------------------------
# MAIN APPLICATION
# ----------------------------------

if uploaded_file is not None:

    try:

        pdf_bytes = uploaded_file.getvalue()

        with st.spinner("Extracting BRSR information..."):

            pages, tables, total_pages = extract_pdf_data(
                pdf_bytes
            )

            esg_df = extract_esg_indicators(pages)

            sections_df = identify_brsr_sections(pages)

            principles_df = extract_ngbrc_principles(pages)

            numerical_df = extract_numerical_indicators(
                esg_df
            )

            tables_df = pd.DataFrame(tables)

        st.success("PDF processing completed successfully!")

        # ----------------------------------
        # DASHBOARD METRICS
        # ----------------------------------

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Total PDF Pages",
            total_pages
        )

        col2.metric(
            "ESG Matches",
            len(esg_df)
        )

        col3.metric(
            "Numerical Candidate Rows",
            len(numerical_df)
        )

        col4.metric(
            "Extracted Table Rows",
            len(tables_df)
        )

        st.divider()

        # ----------------------------------
        # DASHBOARD TABS
        # ----------------------------------

        tab1, tab2, tab3, tab4, tab5 = st.tabs([

            "ESG Dashboard",
            "BRSR Sections",
            "NGRBC Principles",
            "Numerical Data",
            "PDF Tables"

        ])

        # ----------------------------------
        # TAB 1: ESG DASHBOARD
        # ----------------------------------

        with tab1:

            st.subheader("ESG Indicator Dashboard")

            if not esg_df.empty:

                category_counts = (
                    esg_df["ESG Category"]
                    .value_counts()
                )

                st.bar_chart(category_counts)

                selected_category = st.selectbox(
                    "Select ESG Category",
                    ["All"] + list(
                        esg_df["ESG Category"].unique()
                    )
                )

                if selected_category == "All":
                    filtered_df = esg_df
                else:
                    filtered_df = esg_df[
                        esg_df["ESG Category"]
                        == selected_category
                    ]

                st.dataframe(
                    filtered_df,
                    use_container_width=True
                )

                download_csv(
                    filtered_df,
                    "BRSR_ESG_Data.csv",
                    "Download ESG Data"
                )

            else:

                st.warning(
                    "No matching ESG indicators found."
                )

        # ----------------------------------
        # TAB 2: BRSR SECTIONS
        # ----------------------------------

        with tab2:

            st.subheader("BRSR Section Identification")

            if not sections_df.empty:

                st.dataframe(
                    sections_df,
                    use_container_width=True
                )

                download_csv(
                    sections_df,
                    "BRSR_Sections.csv",
                    "Download BRSR Sections"
                )

            else:

                st.info(
                    "BRSR section headings not identified."
                )

        # ----------------------------------
        # TAB 3: NGRBC PRINCIPLES
        # ----------------------------------

        with tab3:

            st.subheader(
                "Nine NGRBC Principles"
            )

            principle_summary = pd.DataFrame([
                {
                    "Principle": key,
                    "Description": value
                }
                for key, value in NGRBC_PRINCIPLES.items()
            ])

            st.dataframe(
                principle_summary,
                use_container_width=True
            )

            st.subheader(
                "Principle References in Uploaded Report"
            )

            if not principles_df.empty:

                st.dataframe(
                    principles_df,
                    use_container_width=True
                )

                download_csv(
                    principles_df,
                    "BRSR_Principles.csv",
                    "Download Principle References"
                )

            else:

                st.info(
                    "No principle references identified."
                )

        # ----------------------------------
        # TAB 4: NUMERICAL DATA
        # ----------------------------------

        with tab4:

            st.subheader(
                "Potential Numerical ESG Indicators"
            )

            st.caption(
                "These are numerical candidates found on "
                "ESG-related lines, not validated BRSR values. "
                "They may include years, footnotes or other numbers."
            )

            if not numerical_df.empty:

                st.dataframe(
                    numerical_df,
                    use_container_width=True
                )

                download_csv(
                    numerical_df,
                    "BRSR_Numerical_Data.csv",
                    "Download Numerical Candidates"
                )

            else:

                st.info(
                    "No numerical candidates identified."
                )

        # ----------------------------------
        # TAB 5: EXTRACTED TABLES
        # ----------------------------------

        with tab5:

            st.subheader(
                "Extracted PDF Table Data"
            )

            if not tables_df.empty:

                st.dataframe(
                    tables_df,
                    use_container_width=True
                )

                download_csv(
                    tables_df,
                    "BRSR_Tables.csv",
                    "Download Extracted Tables"
                )

            else:

                st.info(
                    "No extractable tables identified."
                )

        # ----------------------------------
        # PDF TEXT PREVIEW
        # ----------------------------------

        st.divider()

        with st.expander("View Extracted PDF Text"):

            selected_page = st.selectbox(
                "Select Page",
                range(1, total_pages + 1)
            )

            st.text_area(
                "Extracted Text",
                pages[selected_page - 1]["Text"],
                height=400
            )

        # ----------------------------------
        # DATA QUALITY NOTICE
        # ----------------------------------

        pages_with_text = sum(
            bool(page["Text"].strip())
            for page in pages
        )

        if pages_with_text == 0:

            st.error(
                "No selectable text was extracted. "
                "The PDF may be scanned and require OCR."
            )

        elif pages_with_text < total_pages:

            st.warning(
                "Some PDF pages contain no extractable text. "
                "Their data may be missing from the results."
            )

    except Exception as e:

        st.error(
            f"Error processing PDF: {str(e)}"
        )

else:

    st.info(
        "Please upload a BRSR PDF report to begin extraction."
    )


# ----------------------------------
# FOOTER
# ----------------------------------

st.divider()

st.caption(
    "BRSR ESG Data Extraction Platform | "
    "Python + Streamlit | "
    "Extracted information requires validation"
)
