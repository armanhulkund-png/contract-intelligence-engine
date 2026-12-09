
import streamlit as st
import requests

st.set_page_config(
    page_title="Contract Intelligence Engine",
    page_icon="📄",
    layout="wide"
)

API_BASE_URL = "http://127.0.0.1:8000"
MAX_FILE_SIZE = 10 * 1024 * 1024


# ==========================================
# SESSION STATE
# ==========================================

DEFAULT_STATE = {
    "document_id": None,
    "document_name": None,
    "analysis_result": None,
    "qa_result": None,
    "indexed_document_id": None,
    "report_pdf": None,
    "report_filename": None,
    "contract_comparison_result": None,
    "obligation_result": None,
    "obligation_result_document_id": None,
}

for key, value in DEFAULT_STATE.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def get_error_message(response):
    try:
        return response.json().get("detail", response.text)
    except ValueError:
        return response.text


def reset_document_results():
    """Clear results when a new contract is uploaded."""

    st.session_state.analysis_result = None
    st.session_state.qa_result = None
    st.session_state.indexed_document_id = None
    st.session_state.report_pdf = None
    st.session_state.report_filename = None
    st.session_state.obligation_result = None
    st.session_state.obligation_result_document_id = None


# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("📄 Contract Intelligence")
st.sidebar.caption("Your AI Contract Assistant")
st.sidebar.divider()

page = st.sidebar.radio(
    "Choose a section",
    [
        "Home",
        "Contract Analysis",
        "Ask Questions",
        "Compare Contracts",
        "Obligations & Deadlines",
        "Reports"
    ]
)

st.sidebar.divider()

if st.session_state.document_id:

    st.sidebar.success(
        f"Loaded: {st.session_state.document_name}"
    )

else:

    st.sidebar.info("Upload a contract to begin.")


# ==========================================
# HOME PAGE
# ==========================================

if page == "Home":

    st.title("📄 Contract Intelligence Engine")
    st.subheader("Understand your contracts with AI.")

    st.write(
        "Analyze contracts, identify possible risks, "
        "compare agreements and track obligations."
    )

    st.divider()

    col1, col2 = st.columns(2)

    with col1:

        st.info(
            "📄 **Contract Analysis**\n\n"
            "Identify clauses and potential risks."
        )

        st.info(
            "💬 **Ask Questions**\n\n"
            "Ask questions about your contract."
        )

    with col2:

        st.info(
            "⚖️ **Compare Contracts**\n\n"
            "Find differences between agreements."
        )

        st.info(
            "📅 **Obligations & Deadlines**\n\n"
            "Identify responsibilities and deadlines."
        )

    st.info(
        "📑 **Reports**\n\n"
        "Generate downloadable PDF contract reports."
    )

    st.success("Your Contract Intelligence Engine is ready.")


# ==========================================
# CONTRACT ANALYSIS PAGE
# ==========================================

elif page == "Contract Analysis":

    st.title("📄 Contract Analysis")

    st.write(
        "Upload a contract and analyze it using AI."
    )

    uploaded_file = st.file_uploader(
        "Choose your contract",
        type=["pdf", "docx"],
        help="Maximum file size: 10 MB."
    )

    if uploaded_file is not None:

        st.success(
            f"Selected file: {uploaded_file.name}"
        )

        st.write(
            f"File size: {uploaded_file.size / 1024:.2f} KB"
        )

        if uploaded_file.size > MAX_FILE_SIZE:

            st.error(
                "File size exceeds the 10 MB limit."
            )

        elif st.button(
            "Upload Contract",
            type="primary"
        ):

            try:

                with st.spinner("Uploading contract..."):

                    response = requests.post(
                        f"{API_BASE_URL}/documents/upload",
                        files={
                            "file": (
                                uploaded_file.name,
                                uploaded_file.getvalue(),
                                uploaded_file.type
                                or "application/octet-stream"
                            )
                        },
                        timeout=120
                    )

                if response.status_code == 200:

                    result = response.json()

                    st.session_state.document_id = (
                        result["document_id"]
                    )

                    st.session_state.document_name = (
                        result["filename"]
                    )

                    reset_document_results()

                    st.success(
                        "Contract uploaded successfully!"
                    )

                    st.write(
                        "**Filename:**",
                        result["filename"]
                    )

                    st.write(
                        "**Document ID:**",
                        result["document_id"]
                    )

                    if "text_length" in result:

                        st.write(
                            "**Extracted text length:**",
                            result["text_length"],
                            "characters"
                        )

                    st.info(
                        "Your contract is stored in the backend."
                    )

                else:

                    st.error(
                        f"Upload failed: {get_error_message(response)}"
                    )

            except requests.exceptions.RequestException as exc:

                st.error(
                    f"Could not connect to backend: {exc}"
                )

    # --------------------------------------
    # CURRENT DOCUMENT
    # --------------------------------------

    if st.session_state.document_id:

        st.divider()

        st.subheader("Your Uploaded Contract")

        st.write(
            "**Filename:**",
            st.session_state.document_name
        )

        st.write(
            "**Document ID:**",
            st.session_state.document_id
        )

        st.divider()

        st.subheader("AI Contract Analysis")

        provider = st.selectbox(
            "Choose AI provider",
            ["groq", "gemini"],
            format_func=lambda value: value.capitalize(),
            key="analysis_provider"
        )

        if st.button(
            "Analyze Contract",
            type="primary"
        ):

            try:

                with st.spinner(
                    f"Analyzing with {provider.capitalize()}..."
                ):

                    response = requests.post(
                        f"{API_BASE_URL}/analysis/analyze",
                        json={
                            "document_id": (
                                st.session_state.document_id
                            ),
                            "provider": provider
                        },
                        timeout=240
                    )

                if response.status_code == 200:

                    st.session_state.analysis_result = (
                        response.json()
                    )

                    st.success(
                        "Contract analysis completed!"
                    )

                else:

                    st.error(
                        f"Analysis failed: {get_error_message(response)}"
                    )

            except requests.exceptions.RequestException as exc:

                st.error(
                    f"Backend connection error: {exc}"
                )

        # ----------------------------------
        # DISPLAY ANALYSIS
        # ----------------------------------

        result = st.session_state.analysis_result

        if result:

            analysis = result.get("analysis", {})

            st.divider()

            st.header("📊 Analysis Results")

            st.write(
                "**Provider:**",
                result.get("provider", "").capitalize()
            )

            st.subheader("👥 Contract Parties")

            parties = analysis.get("parties", [])

            if parties:

                for party in parties:
                    st.write(f"• {party}")

            else:

                st.info("No parties identified.")

            st.subheader("📄 Important Clauses")

            clauses = analysis.get("clauses", [])

            if clauses:

                for index, clause in enumerate(
                    clauses,
                    start=1
                ):

                    risk = clause.get(
                        "risk_level",
                        "unknown"
                    )

                    with st.expander(
                        f"{index}. "
                        f"{clause.get('clause_type', 'Clause')} "
                        f"— {risk.upper()}"
                    ):

                        st.write("**Clause text:**")

                        st.write(
                            clause.get("clause_text", "")
                        )

                        st.write("**Summary:**")

                        st.write(
                            clause.get("summary", "")
                        )

                        st.write(
                            "**Risk level:**",
                            risk.upper()
                        )

            else:

                st.info("No clauses identified.")

            st.subheader("⚠️ Potential Risks")

            risks = analysis.get(
                "potential_risks",
                []
            )

            if risks:

                for risk in risks:
                    st.warning(risk)

            else:

                st.success(
                    "No potential risks identified."
                )

            st.subheader("🔍 Missing Information")

            missing = analysis.get(
                "missing_information",
                []
            )

            if missing:

                for item in missing:
                    st.write(f"• {item}")

            else:

                st.success(
                    "No missing information identified."
                )

            st.caption(
                "AI-generated findings are not legal advice. "
                "Have important findings reviewed by a qualified professional."
            )


# ==========================================
# ASK QUESTIONS PAGE
# ==========================================

elif page == "Ask Questions":

    st.title("💬 Ask Questions About Your Contract")

    st.write(
        "Ask questions in ordinary language. "
        "The AI will search your uploaded contract "
        "for relevant information."
    )

    document_id = st.session_state.document_id

    if not document_id:

        st.warning(
            "Please upload a contract from the "
            "Contract Analysis page first."
        )

    else:

        st.success(
            f"Current contract: {st.session_state.document_name}"
        )

        provider = st.selectbox(
            "Choose AI provider",
            ["groq", "gemini"],
            format_func=lambda value: value.capitalize(),
            key="qa_provider"
        )

        question = st.text_area(
            "Enter your question",
            placeholder=(
                "Example: What are the payment terms?\n"
                "Who is responsible for delivering the project?\n"
                "What happens if the agreement is terminated?"
            ),
            height=120,
            key="contract_question"
        )

        if st.button(
            "Ask Question",
            type="primary"
        ):

            if not question.strip():

                st.warning(
                    "Please enter a question."
                )

            else:

                try:

                    # INDEX CONTRACT BEFORE FIRST QUESTION

                    if (
                        st.session_state.indexed_document_id
                        != document_id
                    ):

                        with st.spinner(
                            "Preparing your contract for question answering..."
                        ):

                            index_response = requests.post(
                                f"{API_BASE_URL}/analysis/index",
                                json={
                                    "document_id": document_id
                                },
                                timeout=300
                            )

                        if index_response.status_code != 200:

                            st.error(
                                "Could not prepare contract: "
                                f"{get_error_message(index_response)}"
                            )

                            st.stop()

                        st.session_state.indexed_document_id = (
                            document_id
                        )

                        st.success(
                            "Contract indexed successfully!"
                        )

                    # ASK QUESTION

                    with st.spinner(
                        f"Searching contract with {provider.capitalize()}..."
                    ):

                        response = requests.post(
                            f"{API_BASE_URL}/analysis/ask",
                            json={
                                "document_id": document_id,
                                "question": question.strip(),
                                "provider": provider,
                                "top_k": 3
                            },
                            timeout=240
                        )

                    if response.status_code == 200:

                        st.session_state.qa_result = (
                            response.json()
                        )

                        st.success(
                            "Answer generated successfully!"
                        )

                    else:

                        st.error(
                            f"Question failed: {get_error_message(response)}"
                        )

                except requests.exceptions.Timeout:

                    st.error(
                        "The request took too long. Please try again."
                    )

                except requests.exceptions.RequestException as exc:

                    st.error(
                        f"Could not connect to backend: {exc}"
                    )

        # ----------------------------------
        # DISPLAY ANSWER
        # ----------------------------------

        qa_result = st.session_state.qa_result

        if (
            qa_result
            and qa_result.get("document_id") == document_id
        ):

            st.divider()

            st.subheader("🤖 AI Answer")

            st.write(
                "**Question:**",
                qa_result.get("question", "")
            )

            st.write(
                qa_result.get("answer", "")
            )

            st.caption(
                "AI Provider: "
                f"{qa_result.get('provider', 'Unknown').capitalize()}"
            )

            st.divider()

            st.subheader("📚 Source Passages")

            sources = qa_result.get(
                "sources",
                []
            )

            if sources:

                for index, source in enumerate(
                    sources,
                    start=1
                ):

                    with st.expander(
                        f"Source {index}"
                    ):

                        st.write(
                            source.get("text", "")
                        )

                        st.caption(
                            "Chunk: "
                            f"{source.get('chunk_index', 'Unknown')} | "
                            "Similarity: "
                            f"{source.get('similarity_score', 0):.3f}"
                        )

            else:

                st.info(
                    "No source passages were returned."
                )

            st.caption(
                "AI-generated answers may be inaccurate. "
                "Verify important terms against the original contract."
            )


# ==========================================
# COMPARE CONTRACTS PAGE
# ==========================================

elif page == "Compare Contracts":

    st.title("⚖️ Compare Contracts")

    st.write(
        "Compare two uploaded contracts to identify "
        "differences, missing clauses and potential risks."
    )

    try:

        with st.spinner("Loading uploaded contracts..."):

            response = requests.get(
                f"{API_BASE_URL}/documents/",
                timeout=30
            )

        if response.status_code != 200:

            st.error(
                f"Could not load contracts: {get_error_message(response)}"
            )

        else:

            documents = response.json().get(
                "documents",
                []
            )

            if len(documents) < 2:

                st.warning(
                    "Upload at least two contracts before comparing them."
                )

            else:

                document_options = {
                    f"{doc['filename']} ({doc['document_id'][:8]})":
                    doc["document_id"]
                    for doc in documents
                }

                contract_names = list(
                    document_options.keys()
                )

                st.subheader("Select Contracts")

                contract_a_name = st.selectbox(
                    "First Contract",
                    contract_names,
                    key="compare_contract_a"
                )

                contract_b_options = [
                    name
                    for name in contract_names
                    if name != contract_a_name
                ]

                contract_b_name = st.selectbox(
                    "Second Contract",
                    contract_b_options,
                    key="compare_contract_b"
                )

                provider = st.selectbox(
                    "Choose AI provider",
                    ["groq", "gemini"],
                    format_func=lambda value: value.capitalize(),
                    key="compare_provider"
                )

                if st.button(
                    "Compare Contracts",
                    type="primary"
                ):

                    try:

                        with st.spinner(
                            f"Comparing contracts using {provider.capitalize()}..."
                        ):

                            comparison_response = requests.post(
                                f"{API_BASE_URL}/analysis/compare-contracts",
                                json={
                                    "contract_a_id": (
                                        document_options[contract_a_name]
                                    ),
                                    "contract_b_id": (
                                        document_options[contract_b_name]
                                    ),
                                    "provider": provider
                                },
                                timeout=300
                            )

                        if comparison_response.status_code == 200:

                            st.session_state.contract_comparison_result = (
                                comparison_response.json()
                            )

                            st.session_state[
                                "comparison_pair"
                            ] = (
                                document_options[contract_a_name],
                                document_options[contract_b_name]
                            )

                            st.session_state[
                                "comparison_provider_used"
                            ] = provider

                            st.success(
                                "Contract comparison completed!"
                            )

                        else:

                            st.error(
                                "Comparison failed: "
                                f"{get_error_message(comparison_response)}"
                            )

                    except requests.exceptions.RequestException as exc:

                        st.error(
                            f"Backend connection error: {exc}"
                        )

                # DISPLAY COMPARISON RESULTS

                result = st.session_state.contract_comparison_result

                selected_pair = (
                    document_options[contract_a_name],
                    document_options[contract_b_name]
                )

                if (
                    result
                    and st.session_state.get("comparison_pair")
                    == selected_pair
                ):

                    comparison = result.get(
                        "comparison",
                        result
                    )

                    st.divider()

                    st.header("📊 Comparison Results")

                    st.write(
                        "**Contract A:**",
                        contract_a_name
                    )

                    st.write(
                        "**Contract B:**",
                        contract_b_name
                    )

                    st.write(
                        "**Provider:**",
                        st.session_state.get(
                            "comparison_provider_used",
                            provider
                        ).capitalize()
                    )

                    st.subheader("📝 Overall Summary")

                    st.write(
                        comparison.get(
                            "overall_summary",
                            "No summary available."
                        )
                    )

                    st.subheader("🔍 Clause Differences")

                    differences = comparison.get(
                        "differences",
                        []
                    )

                    if differences:

                        for index, difference in enumerate(
                            differences,
                            start=1
                        ):

                            risk = difference.get(
                                "risk_level",
                                "unknown"
                            )

                            with st.expander(
                                f"{index}. "
                                f"{difference.get('category', 'Difference')} "
                                f"— {risk.upper()}"
                            ):

                                st.write("**Contract A clause:**")

                                st.write(
                                    difference.get(
                                        "contract_a_clause",
                                        ""
                                    )
                                )

                                st.write("**Contract B clause:**")

                                st.write(
                                    difference.get(
                                        "contract_b_clause",
                                        ""
                                    )
                                )

                                st.write("**Difference:**")

                                st.write(
                                    difference.get(
                                        "difference",
                                        ""
                                    )
                                )

                                st.write("**Risk impact:**")

                                st.write(
                                    difference.get(
                                        "risk_impact",
                                        ""
                                    )
                                )

                    else:

                        st.info(
                            "No clause differences were returned."
                        )

                    st.subheader(
                        "❌ Clauses Missing from Contract A"
                    )

                    missing_a = comparison.get(
                        "clauses_missing_from_a",
                        []
                    )

                    if missing_a:

                        for item in missing_a:
                            st.write(f"• {item}")

                    else:

                        st.info(
                            "No missing clauses reported."
                        )

                    st.subheader(
                        "❌ Clauses Missing from Contract B"
                    )

                    missing_b = comparison.get(
                        "clauses_missing_from_b",
                        []
                    )

                    if missing_b:

                        for item in missing_b:
                            st.write(f"• {item}")

                    else:

                        st.info(
                            "No missing clauses reported."
                        )

                    st.subheader("💡 Recommendations")

                    recommendations = comparison.get(
                        "recommendations",
                        []
                    )

                    if recommendations:

                        for item in recommendations:
                            st.info(item)

                    else:

                        st.info(
                            "No recommendations returned."
                        )

                    st.caption(
                        "AI-generated comparisons are not legal advice. "
                        "Review important differences with a qualified professional."
                    )

    except requests.exceptions.RequestException as exc:

        st.error(
            f"Could not connect to backend: {exc}"
        )


# ==========================================
# OBLIGATIONS AND DEADLINES PAGE
# ==========================================

elif page == "Obligations & Deadlines":

    st.title("📅 Obligations & Deadlines")

    st.write(
        "Identify contract responsibilities, payment duties, "
        "delivery commitments and deadlines."
    )

    document_id = st.session_state.document_id

    if not document_id:

        st.warning(
            "Please upload a contract from the Contract Analysis page first."
        )

    else:

        st.success(
            f"Selected contract: {st.session_state.document_name}"
        )

        provider = st.selectbox(
            "Choose AI provider",
            ["groq", "gemini", "compare"],
            format_func=lambda value: (
                "Compare Groq and Gemini"
                if value == "compare"
                else value.capitalize()
            ),
            key="obligation_provider"
        )

        if st.button(
            "Extract Obligations",
            type="primary"
        ):

            try:

                with st.spinner(
                    "Extracting obligations and deadlines..."
                ):

                    response = requests.post(
                        f"{API_BASE_URL}/analysis/obligations",
                        json={
                            "document_id": document_id,
                            "provider": provider
                        },
                        timeout=300
                    )

                if response.status_code == 200:

                    st.session_state.obligation_result = (
                        response.json()
                    )

                    st.session_state.obligation_result_document_id = (
                        document_id
                    )

                    st.success(
                        "Obligations extracted successfully!"
                    )

                else:

                    st.error(
                        f"Extraction failed: {get_error_message(response)}"
                    )

            except requests.exceptions.RequestException as exc:

                st.error(
                    f"Backend connection error: {exc}"
                )

        # DISPLAY RESULTS

        result = st.session_state.obligation_result

        if (
            result
            and st.session_state.obligation_result_document_id
            == document_id
        ):

            st.divider()

            st.header("📊 Obligation Results")

            if provider == "compare":

                st.subheader("🤖 Groq and Gemini Comparison")

                st.write(
                    "Backend comparison response:"
                )

                st.json(result)

                st.caption(
                    "Review the shared and provider-specific obligations "
                    "returned by the backend."
                )

            else:

                extraction = result.get(
                    "result",
                    result
                )

                st.write(
                    "**Contract:**",
                    extraction.get(
                        "contract_name",
                        st.session_state.document_name
                    )
                )

                obligations = extraction.get(
                    "obligations",
                    []
                )

                st.subheader(
                    f"📋 Identified Obligations ({len(obligations)})"
                )

                if obligations:

                    for index, obligation in enumerate(
                        obligations,
                        start=1
                    ):

                        risk = obligation.get(
                            "risk_level",
                            "unknown"
                        )

                        with st.expander(
                            f"{index}. "
                            f"{obligation.get('obligation_type', 'Obligation')} "
                            f"— {risk.upper()}"
                        ):

                            st.write("**Description:**")

                            st.write(
                                obligation.get(
                                    "description",
                                    ""
                                )
                            )

                            st.write("**Responsible Party:**")

                            st.write(
                                obligation.get(
                                    "responsible_party",
                                    ""
                                )
                            )

                            st.write("**Due Date:**")

                            st.write(
                                obligation.get("due_date")
                                or "No exact date specified"
                            )

                            st.write("**Timing:**")

                            st.write(
                                obligation.get(
                                    "timing_description",
                                    ""
                                )
                            )

                            st.write("**Source Clause:**")

                            st.write(
                                obligation.get(
                                    "source_clause",
                                    ""
                                )
                            )

                            st.write(
                                "**Risk Level:**",
                                risk.upper()
                            )

                else:

                    st.info(
                        "No obligations were identified."
                    )

            st.caption(
                "AI-extracted deadlines must be verified against "
                "the original contract. Relative time periods should "
                "not be treated as exact calendar dates unless supported "
                "by the contract."
            )


# ==========================================
# REPORT GENERATION PAGE
# ==========================================

elif page == "Reports":

    st.title("📑 Contract Reports")

    st.write(
        "Generate a downloadable PDF report containing "
        "contract analysis, risks and obligations."
    )

    if not st.session_state.document_id:

        st.warning(
            "Please upload a contract from the Contract Analysis page first."
        )

    else:

        st.success(
            f"Selected contract: {st.session_state.document_name}"
        )

        provider = st.selectbox(
            "Choose AI provider for report",
            ["groq", "gemini"],
            format_func=lambda value: value.capitalize(),
            key="report_provider"
        )

        if st.button(
            "Generate PDF Report",
            type="primary"
        ):

            try:

                with st.spinner(
                    "Analyzing contract and generating PDF report..."
                ):

                    response = requests.post(
                        f"{API_BASE_URL}/analysis/report",
                        json={
                            "document_id": (
                                st.session_state.document_id
                            ),
                            "provider": provider
                        },
                        timeout=300
                    )

                if response.status_code == 200:

                    st.session_state.report_pdf = (
                        response.content
                    )

                    st.session_state.report_filename = (
                        f"{st.session_state.document_name.rsplit('.', 1)[0]}_report.pdf"
                    )

                    st.success(
                        "PDF report generated successfully!"
                    )

                else:

                    st.error(
                        f"Report generation failed: {get_error_message(response)}"
                    )

            except requests.exceptions.RequestException as exc:

                st.error(
                    f"Backend connection error: {exc}"
                )

        if st.session_state.report_pdf:

            st.download_button(
                label="Download Contract Report PDF",
                data=st.session_state.report_pdf,
                file_name=st.session_state.report_filename,
                mime="application/pdf",
                type="primary"
            )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "AI-generated findings are not legal advice. "
    "Important findings should be reviewed by a qualified professional."
)
