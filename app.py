"""
CMS AI Resume Screening Pilot - Streamlit Web Dashboard
Interactive UI for uploading documents, running evaluations, and viewing ranked results
"""

import streamlit as st
import json
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import io
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from main import ResomeScreeningPilot
from config.settings import OUTPUT_DIR, DEMO_MODE
from document_processor import DocumentType
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page config
st.set_page_config(
    page_title="CMS AI Resume Screening Pilot",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    .stTabs [data-baseweb="tab-list"] button {
        font-size: 16px;
        padding: 10px 20px;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .qualified {
        background-color: #d4edda;
        color: #155724;
        padding: 0.5rem;
        border-radius: 0.3rem;
    }
    .not-qualified {
        background-color: #f8d7da;
        color: #721c24;
        padding: 0.5rem;
        border-radius: 0.3rem;
    }
    .conditional {
        background-color: #fff3cd;
        color: #856404;
        padding: 0.5rem;
        border-radius: 0.3rem;
    }
    </style>
    """, unsafe_allow_html=True)

# Initialize session state
if "pilot" not in st.session_state:
    st.session_state.pilot = ResomeScreeningPilot(demo_mode=DEMO_MODE)

if "results" not in st.session_state:
    st.session_state.results = None

if "position_data" not in st.session_state:
    st.session_state.position_data = None

if "applicants_data" not in st.session_state:
    st.session_state.applicants_data = []


def render_header():
    """Render page header"""
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.title("📋 CMS AI Resume Screening Pilot")
        st.markdown("""
        Automated candidate qualification assessment using AI extraction and rules-based scoring.
        """)
    
    with col2:
        st.info(f"**Mode**: {'Demo' if DEMO_MODE else 'Production'}\n**Status**: Ready")


def render_sidebar():
    """Render sidebar with instructions"""
    with st.sidebar:
        st.header("📚 How to Use")
        
        with st.expander("Step 1: Upload Position", expanded=True):
            st.markdown("""
            1. Upload a **Position Description** (TXT or PDF)
            2. AI will extract:
               - Required competencies
               - Keywords and skills
               - Minimum qualifications
            """)
        
        with st.expander("Step 2: Upload Resumes"):
            st.markdown("""
            1. Upload **resumes** for candidates
            2. AI will extract:
               - Work experience
               - Education
               - Skills and certifications
            """)
        
        with st.expander("Step 3: Upload Supporting Docs"):
            st.markdown("""
            For each candidate, optionally upload:
            - **SF-50** (Federal employment status)
            - **DD-214** (Military service record)
            """)
        
        with st.expander("Step 4: Run Evaluation"):
            st.markdown("""
            Click **Run Evaluation** to:
            1. Extract data from all documents
            2. Score candidates using CMS rules
            3. Apply CTAP/ICTAP/Veterans priority
            4. Rank and display results
            """)
        
        st.divider()
        
        with st.expander("ℹ️ About This Pilot"):
            st.markdown("""
            This pilot demonstrates:
            - **Automated extraction** of competencies and experience
            - **Rules-based scoring** using CMS hiring logic
            - **Transparent explanations** for each decision
            - **Priority handling** (CTAP, ICTAP, Veterans' Preference)
            - **CSV export** for further review
            
            **Status**: Non-integrated, low-risk demonstration
            """)


def render_upload_section():
    """Render file upload interface"""
    st.header("1️⃣ Upload Documents")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Position Description")
        pd_file = st.file_uploader(
            "Upload Position Description (TXT/PDF)",
            type=["txt", "pdf"],
            key="pd_upload"
        )
        
        if pd_file:
            st.success(f"✓ Loaded: {pd_file.name}")
            st.session_state.position_data = {
                "filename": pd_file.name,
                "content": pd_file.read().decode('utf-8', errors='ignore')
            }
    
    with col2:
        st.subheader("Candidate Resumes")
        resume_files = st.file_uploader(
            "Upload Resumes (TXT/PDF) - Multiple OK",
            type=["txt", "pdf"],
            accept_multiple_files=True,
            key="resume_upload"
        )
        
        if resume_files:
            st.success(f"✓ Loaded {len(resume_files)} resume(s)")
            st.session_state.applicants_data = []
            for idx, resume_file in enumerate(resume_files):
                applicant_id = f"APP-{idx+1:03d}"
                st.session_state.applicants_data.append({
                    "applicant_id": applicant_id,
                    "name": resume_file.name.replace(".txt", "").replace(".pdf", ""),
                    "resume_content": resume_file.read().decode('utf-8', errors='ignore'),
                    "resume_filename": resume_file.name
                })
    
    st.divider()
    
    # Optional: Supporting documents
    with st.expander("📄 Optional: Upload SF-50 and DD-214 for Each Candidate"):
        if st.session_state.applicants_data:
            for i, applicant in enumerate(st.session_state.applicants_data):
                st.subheader(f"Candidate {i+1}: {applicant['name']}")
                
                col_sf50, col_dd214 = st.columns(2)
                
                with col_sf50:
                    sf50_file = st.file_uploader(
                        f"SF-50 for {applicant['name']}",
                        type=["txt", "pdf"],
                        key=f"sf50_{i}"
                    )
                    if sf50_file:
                        applicant["sf50_content"] = sf50_file.read().decode('utf-8', errors='ignore')
                        st.caption(f"✓ {sf50_file.name}")
                
                with col_dd214:
                    dd214_file = st.file_uploader(
                        f"DD-214 for {applicant['name']}",
                        type=["txt", "pdf"],
                        key=f"dd214_{i}"
                    )
                    if dd214_file:
                        applicant["dd214_content"] = dd214_file.read().decode('utf-8', errors='ignore')
                        st.caption(f"✓ {dd214_file.name}")


def run_evaluation():
    """Run the screening evaluation"""
    if not st.session_state.position_data:
        st.error("❌ Please upload a Position Description first")
        return False
    
    if not st.session_state.applicants_data:
        st.error("❌ Please upload at least one resume")
        return False
    
    # Save files temporarily
    temp_dir = Path("/tmp/cms_screening")
    temp_dir.mkdir(exist_ok=True, parents=True)
    
    # Save position
    pd_path = temp_dir / "position.txt"
    pd_path.write_text(st.session_state.position_data["content"], encoding="utf-8")
    
    # Save resumes and supporting docs
    applicant_data = []
    for i, applicant in enumerate(st.session_state.applicants_data):
        resume_path = temp_dir / f"resume_{i}.txt"
        resume_path.write_text(applicant["resume_content"], encoding="utf-8")
        
        app_data = {
            "applicant_id": applicant["applicant_id"],
            "name": applicant["name"],
            "resume_path": str(resume_path)
        }
        
        if "sf50_content" in applicant:
            sf50_path = temp_dir / f"sf50_{i}.txt"
            sf50_path.write_text(applicant["sf50_content"], encoding="utf-8")
            app_data["sf50_path"] = str(sf50_path)
        
        if "dd214_content" in applicant:
            dd214_path = temp_dir / f"dd214_{i}.txt"
            dd214_path.write_text(applicant["dd214_content"], encoding="utf-8")
            app_data["dd214_path"] = str(dd214_path)
        
        applicant_data.append(app_data)
    
    # Run screening
    try:
        with st.spinner("🔄 Running AI evaluation..."):
            results = st.session_state.pilot.screen_position(
                position_id="POS-DEMO",
                position_joa_path=str(pd_path),
                applicant_data=applicant_data
            )
        
        st.session_state.results = results
        return True
    
    except Exception as e:
        st.error(f"❌ Error during evaluation: {str(e)}")
        logger.exception("Evaluation error")
        return False


def render_evaluation_button():
    """Render evaluation button"""
    st.divider()
    
    col1, col2, col3 = st.columns([1, 1, 2])
    
    with col1:
        if st.button("🚀 Run Evaluation", key="run_eval", use_container_width=True):
            success = run_evaluation()
            if success:
                st.success("✓ Evaluation complete!")
                st.rerun()
    
    with col2:
        if st.session_state.results:
            st.button("🔄 Clear Results", key="clear_results", use_container_width=True)
    
    with col3:
        if DEMO_MODE:
            st.info("💡 **Demo Mode**: Click 'Run Evaluation' to see sample results with mock data")


def render_results():
    """Render evaluation results"""
    if not st.session_state.results:
        st.info("👈 Upload documents and click 'Run Evaluation' to see results")
        return
    
    results = st.session_state.results
    
    # Extract summary
    summary = results.get("summary_report_path")
    
    st.header("2️⃣ Results & Rankings")
    
    # Metrics row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Applicants", len(results.get("assessments", [])))
    
    with col2:
        qualified = sum(1 for a in results.get("assessments", []) if a["status"] == "Qualified")
        st.metric("Qualified", qualified)
    
    with col3:
        avg_score = sum(a["overall_score"] for a in results.get("assessments", [])) / len(results.get("assessments", [])) if results.get("assessments") else 0
        st.metric("Avg Score", f"{avg_score:.1f}")
    
    with col4:
        high_risk = sum(1 for r in results.get("risks", []) if r["risk_level"] in ["high", "critical"])
        st.metric("Flagged (Risk)", high_risk)
    
    st.divider()
    
    # Ranked candidates table
    st.subheader("📊 Candidate Rankings")
    
    assessments = results.get("assessments", [])
    priorities = results.get("priorities", [])
    
    # Create mapping
    priority_map = {p["applicant_id"]: p for p in priorities}
    
    # Sort by score
    sorted_assessments = sorted(assessments, key=lambda x: x["overall_score"], reverse=True)
    
    # Build display table
    display_data = []
    for rank, assessment in enumerate(sorted_assessments, 1):
        app_id = assessment["applicant_id"]
        priority = priority_map.get(app_id, {})
        
        display_data.append({
            "Rank": rank,
            "Applicant ID": app_id,
            "Score": f"{assessment['overall_score']:.1f}",
            "Status": assessment["status"],
            "Priority Group": priority.get("priority_group", "GENERAL"),
            "Preference Points": priority.get("total_preference_points", 0),
            "Keyword Match": f"{assessment['keyword_match_percentage']:.0f}%"
        })
    
    df_results = pd.DataFrame(display_data)
    
    # Style status column if it exists
    if "Status" in df_results.columns:
        def style_status(val):
            if val == "Qualified":
                return 'background-color: #d4edda; color: #155724'
            elif val == "Not Qualified":
                return 'background-color: #f8d7da; color: #721c24'
            elif val == "Conditional":
                return 'background-color: #fff3cd; color: #856404'
            return ''
        
        styled_df = df_results.style.map(
            style_status,
            subset=["Status"]
        )
        st.dataframe(styled_df, use_container_width=True, hide_index=True)
    else:
        st.dataframe(df_results, use_container_width=True, hide_index=True)
    
    st.divider()
    
    # Individual candidate details
    st.subheader("📋 Candidate Details")
    
    selected_candidate = st.selectbox(
        "Select a candidate to view detailed assessment:",
        [f"{a['applicant_id']}" for a in sorted_assessments]
    )
    
    if selected_candidate:
        assessment = next((a for a in sorted_assessments if a["applicant_id"] == selected_candidate), None)
        priority = priority_map.get(selected_candidate, {})
        
        if assessment:
            # Create tabs for different views
            tab1, tab2, tab3, tab4 = st.tabs(
                ["Qualification", "Competencies", "Priority", "Falsification Risk"]
            )
            
            with tab1:
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    score_color = "green" if assessment["overall_score"] >= 70 else "red"
                    st.metric("Overall Score", f"{assessment['overall_score']:.1f}/100")
                    st.markdown(f"**Status**: {assessment['status']}")
                
                with col2:
                    st.metric("Confidence", f"{assessment['confidence_level']:.0%}")
                    st.metric("Keyword Match", f"{assessment['keyword_match_percentage']:.0f}%")
                
                with col3:
                    if assessment["strengths"]:
                        st.markdown("**Strengths:**")
                        for strength in assessment["strengths"][:3]:
                            st.caption(f"✓ {strength}")
                    
                    if assessment["gaps"]:
                        st.markdown("**Gaps:**")
                        for gap in assessment["gaps"][:3]:
                            st.caption(f"✗ {gap}")
                
                st.markdown("**Recommendation:**")
                st.info(assessment.get("recommendation", "No recommendation provided"))
            
            with tab2:
                if assessment["competency_ratings"]:
                    comp_data = []
                    for comp in assessment["competency_ratings"]:
                        comp_data.append({
                            "Competency": comp["competency"],
                            "Rating": comp["rating"],
                            "Evidence": comp["evidence"]
                        })
                    
                    df_comp = pd.DataFrame(comp_data)
                    st.dataframe(df_comp, use_container_width=True, hide_index=True)
                    
                    # Competency heatmap
                    fig, ax = plt.subplots(figsize=(10, 4))
                    
                    competencies = [c["competency"] for c in assessment["competency_ratings"]]
                    ratings = [c["rating"] for c in assessment["competency_ratings"]]
                    
                    colors = ['#d4edda' if r >= 3 else '#f8d7da' for r in ratings]
                    ax.barh(competencies, ratings, color=colors)
                    ax.set_xlim(0, 5)
                    ax.set_xlabel("Rating (1-5)")
                    ax.set_title(f"Competency Ratings - {selected_candidate}")
                    
                    st.pyplot(fig)
                else:
                    st.info("No competency ratings available")
            
            with tab3:
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("**Priority Group:**")
                    st.markdown(f"### {priority.get('priority_group', 'GENERAL')}")
                    
                    st.markdown("**Preference Points:**")
                    st.markdown(f"### {priority.get('total_preference_points', 0)}")
                
                with col2:
                    st.markdown("**Veterans' Preference:**")
                    vets_pref = priority.get("veterans_preference", {})
                    st.markdown(f"- **Type**: {vets_pref.get('preference_type', 'None')}")
                    st.markdown(f"- **Character of Service**: {vets_pref.get('character_of_service', 'N/A')}")
                    st.markdown(f"- **Disability Rating**: {vets_pref.get('disability_rating', '0')}%")
                    
                    st.markdown("**CTAP Eligibility:**")
                    st.markdown(f"- **Eligible**: {priority.get('ctap_eligible', False)}")
                    st.markdown(f"- **Well-Qualified**: {'Yes' if priority.get('ctap_well_qualified', False) else 'No'}")
                
                st.markdown("**Verification Notes:**")
                st.info(priority.get("notes", "No notes"))
            
            with tab4:
                risk_data = results.get("risks", [])
                risk = next((r for r in risk_data if r.get("applicant_id") == selected_candidate or len(risk_data) == 1), None)
                
                if risk:
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        risk_level = risk.get("risk_level", "unknown").upper()
                        risk_colors = {
                            "LOW": "🟢",
                            "MEDIUM": "🟡",
                            "HIGH": "🔴",
                            "CRITICAL": "🔴🔴"
                        }
                        
                        st.markdown(f"**Risk Level:** {risk_colors.get(risk_level, '❓')} {risk_level}")
                        st.metric("JOA Similarity", f"{risk.get('similarity_to_joa', 0):.0f}%")
                    
                    with col2:
                        st.markdown("**Red Flags:**")
                        if risk.get("red_flags"):
                            for flag in risk["red_flags"]:
                                st.warning(f"⚠️ {flag}")
                        else:
                            st.success("✓ No red flags detected")
                    
                    st.markdown("**Recommendation:**")
                    st.info(risk.get("recommendation", "Standard review recommended"))
    
    st.divider()
    
    # Export section
    st.subheader("📥 Export Results")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # CSV export
        csv_data = pd.DataFrame(display_data)
        csv_buffer = io.StringIO()
        csv_data.to_csv(csv_buffer, index=False)
        
        st.download_button(
            label="📊 Download Rankings (CSV)",
            data=csv_buffer.getvalue(),
            file_name="cms_screening_results.csv",
            mime="text/csv"
        )
    
    with col2:
        # JSON export
        json_buffer = json.dumps(results, indent=2, default=str)
        st.download_button(
            label="📄 Download Full Report (JSON)",
            data=json_buffer,
            file_name="cms_screening_full_report.json",
            mime="application/json"
        )


def render_demo_data():
    """Render demo data loading option"""
    st.divider()
    st.subheader("🎯 Quick Demo (Sample Data)")
    
    if st.button("Load Demo Data", use_container_width=True):
        from config.settings import DATA_DIR
        
        # Load sample data
        st.session_state.position_data = {
            "filename": "hr_specialist_joa.txt",
            "content": (DATA_DIR / "sample_positions" / "hr_specialist_joa.txt").read_text()
        }
        
        st.session_state.applicants_data = [
            {
                "applicant_id": "APP-001",
                "name": "John Smith",
                "resume_content": (DATA_DIR / "sample_applicants" / "john_smith_resume.txt").read_text(),
                "resume_filename": "john_smith_resume.txt",
                "sf50_content": (DATA_DIR / "sample_documents" / "john_smith_sf50.txt").read_text(),
                "dd214_content": (DATA_DIR / "sample_documents" / "john_smith_dd214.txt").read_text()
            }
        ]
        
        st.success("✓ Demo data loaded!")
        st.info("Click 'Run Evaluation' to see the pilot in action")
        st.rerun()


def main():
    """Main Streamlit app"""
    render_header()
    render_sidebar()
    
    # Main content
    tab1, tab2 = st.tabs(["📤 Upload & Evaluate", "📊 View Results"])
    
    with tab1:
        render_upload_section()
        render_evaluation_button()
        render_demo_data()
    
    with tab2:
        render_results()


if __name__ == "__main__":
    main()
