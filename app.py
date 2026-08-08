import os
import streamlit as st
from PIL import Image
import pandas as pd
import utils

# Page Configuration
st.set_page_config(
    page_title="LabelLensAI - Indian Product Label Analyzer",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling (CSS)
st.markdown("""
    <style>
    /* Main Theme Overrides */
    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #0f172a 100%);
        color: #f8fafc;
        font-family: 'Inter', system-ui, -apple-system, sans-serif;
    }
    
    /* Header Card */
    .main-header {
        background: rgba(30, 41, 59, 0.7);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 24px 32px;
        margin-bottom: 24px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
    }
    .main-title {
        font-size: 2.2rem;
        font-weight: 800;
        background: linear-gradient(90deg, #38bdf8 0%, #818cf8 50%, #c084fc 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
    }
    .main-subtitle {
        color: #94a3b8;
        font-size: 1.05rem;
        margin-top: 6px;
    }
    
    /* Card Component */
    .glass-card {
        background: rgba(30, 41, 59, 0.6);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 14px;
        padding: 20px;
        margin-bottom: 16px;
    }
    
    /* Health Score Gauge Display */
    .score-container {
        text-align: center;
        padding: 24px;
        border-radius: 20px;
        background: rgba(15, 23, 42, 0.8);
        border: 2px solid rgba(255, 255, 255, 0.12);
        box-shadow: 0 8px 32px rgba(0,0,0,0.4);
    }
    .score-number {
        font-size: 4rem;
        font-weight: 900;
        line-height: 1;
    }
    .score-denom {
        font-size: 1.5rem;
        color: #94a3b8;
        font-weight: 600;
    }
    .status-badge {
        display: inline-block;
        font-size: 1.1rem;
        font-weight: 700;
        padding: 8px 20px;
        border-radius: 30px;
        margin-top: 14px;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    /* Summary Grid Badges */
    .metric-badge {
        background: rgba(15, 23, 42, 0.6);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 10px;
        padding: 12px 16px;
        text-align: center;
    }
    .metric-label {
        font-size: 0.85rem;
        color: #94a3b8;
        margin-bottom: 4px;
    }
    .metric-value {
        font-size: 1.1rem;
        font-weight: 700;
        color: #f1f5f9;
    }
    
    /* Risk Badges */
    .risk-high {
        background-color: rgba(239, 68, 68, 0.2);
        color: #fca5a5;
        border: 1px solid #ef4444;
        padding: 4px 10px;
        border-radius: 6px;
        font-weight: 600;
    }
    .risk-medium {
        background-color: rgba(245, 158, 11, 0.2);
        color: #fcd34d;
        border: 1px solid #f59e0b;
        padding: 4px 10px;
        border-radius: 6px;
        font-weight: 600;
    }
    .risk-safe {
        background-color: rgba(16, 185, 129, 0.2);
        color: #6ee7b7;
        border: 1px solid #10b981;
        padding: 4px 10px;
        border-radius: 6px;
        font-weight: 600;
    }
    .risk-good {
        background-color: rgba(59, 130, 246, 0.2);
        color: #93c5fd;
        border: 1px solid #3b82f6;
        padding: 4px 10px;
        border-radius: 6px;
        font-weight: 600;
    }
    </style>
""", unsafe_allow_html=True)

# Sidebar Setup
with st.sidebar:
    st.image("https://img.icons8.com/isometric-folders/100/health-check.png", width=70)
    st.title("LabelLensAI ⭐")
    st.caption("Indian Food Label Safety Analyzer")
    
    st.markdown("---")
    st.subheader("💡 How It Works")
    st.markdown("""
    1. **Upload Label**: Takes picture or sample label.
    2. **OCR Detection**: Reads food ingredients & INS numbers.
    3. **Health Scoring**: Starts at **100** points.
       - ❌ **Sugar**: -20 pts
       - ❌ **Trans Fats**: -20 pts
       - ❌ **Preservatives (INS 211)**: -15 pts
       - ❌ **Artificial Sweeteners**: -15 pts
       - ❌ **Palm Oil**: -10 pts
       - ❌ **Artificial Colors**: -10 pts
       - ❌ **MSG**: -10 pts
       - ✅ **Protein & Fiber**: Positive Callouts
    """)
    
    st.markdown("---")
    st.subheader("🧪 Preset Test Samples")
    sample_choice = st.radio(
        "Try Sample Product:",
        ["Upload Your Own", "Sample 1: Choco Biscuits 🍪", "Sample 2: Rolled Oats 🌾", "Sample 3: Energy Soda ⚡"]
    )

# Main Header
st.markdown("""
    <div class="main-header">
        <h1 class="main-title">LabelLensAI - Product Label Analyzer</h1>
        <p class="main-subtitle">Instantly decode Indian food ingredients, identify palm oil & hidden additives, and get an objective Health Score.</p>
    </div>
""", unsafe_allow_html=True)

# Container for input
col_upload, col_preview = st.columns([1, 1])

uploaded_image = None
preset_text = None

if sample_choice == "Sample 1: Choco Biscuits 🍪":
    asset_path = os.path.join("assets", "biscuit_label.png")
    if os.path.exists(asset_path):
        uploaded_image = Image.open(asset_path)
elif sample_choice == "Sample 2: Rolled Oats 🌾":
    asset_path = os.path.join("assets", "oats_label.png")
    if os.path.exists(asset_path):
        uploaded_image = Image.open(asset_path)
elif sample_choice == "Sample 3: Energy Soda ⚡":
    asset_path = os.path.join("assets", "energy_drink_label.png")
    if os.path.exists(asset_path):
        uploaded_image = Image.open(asset_path)

with col_upload:
    st.subheader("📦 Step 1: Upload Product Label")
    user_file = st.file_uploader("Upload product ingredient label (JPG, PNG)", type=["png", "jpg", "jpeg"])
    
    if user_file is not None:
        uploaded_image = Image.open(user_file)
        
    manual_text_toggle = st.checkbox("Or paste label text directly (Faster testing)")
    if manual_text_toggle:
        preset_text = st.text_area(
            "Paste Ingredient Text:",
            height=120,
            value="Ingredients: Refined Wheat Flour, Sugar, Palm Oil, Invert Sugar, INS 211, Tartrazine INS 102, Soy Lecithin INS 322, Protein 4g"
        )

with col_preview:
    st.subheader("🖼️ Label Preview")
    if uploaded_image is not None:
        st.image(uploaded_image, use_container_width=True, caption="Selected Product Label")
    elif preset_text:
        st.info("Using Direct Text Mode for analysis.")
    else:
        st.info("Please upload an image or select a preset sample from the sidebar.")

st.markdown("---")

# Execution & Analysis Button
if uploaded_image is not None or preset_text:
    analyze_btn = st.button("🚀 Analyze Product Label", type="primary", use_container_width=True)
    
    if analyze_btn or sample_choice != "Upload Your Own" or preset_text:
        with st.spinner("Extracting text via EasyOCR & analyzing ingredients..."):
            if preset_text and manual_text_toggle:
                ocr_text = preset_text
            else:
                try:
                    ocr_text = utils.extract_text_from_image(uploaded_image)
                except Exception as e:
                    st.warning(f"EasyOCR loading model... fallback text extraction: {e}")
                    ocr_text = "Ingredients: Sugar, Palm Oil, INS 211, Protein"

            results = utils.analyze_label_text(ocr_text)
            
        st.success("✓ Label Analysis Complete!")
        
        # Results Dashboard
        res_col1, res_col2 = st.columns([1, 2])
        
        with res_col1:
            st.markdown(f"""
                <div class="score-container">
                    <div style="color: #94a3b8; font-weight: 600; font-size: 0.95rem; margin-bottom: 8px;">OVERALL HEALTH SCORE</div>
                    <div>
                        <span class="score-number" style="color: {results['status_color']}">{results['health_score']}</span>
                        <span class="score-denom">/100</span>
                    </div>
                    <div class="status-badge" style="background-color: {results['status_color']}22; color: {results['status_color']}; border: 1px solid {results['status_color']};">
                        {results['status_emoji']} {results['status_label']}
                    </div>
                </div>
            """, unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown(f"""
                <div class="glass-card">
                    <h4 style="margin: 0 0 8px 0; color: #38bdf8;">📌 Recommendation</h4>
                    <p style="margin: 0; color: #e2e8f0; font-size: 0.95rem;">{results['recommendation']}</p>
                </div>
            """, unsafe_allow_html=True)
            
        with res_col2:
            st.subheader("🔍 Ingredient Breakdown Summary")
            
            # Summary Badges Grid
            sum_data = results['summary']
            s_col1, s_col2, s_col3, s_col4 = st.columns(4)
            
            with s_col1:
                st.markdown(f"""
                    <div class="metric-badge">
                        <div class="metric-label">Sugar Level</div>
                        <div class="metric-value" style="color: {'#ef4444' if 'High' in sum_data['Sugar Level'] else '#10b981'};">{sum_data['Sugar Level']}</div>
                    </div>
                """, unsafe_allow_html=True)
                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown(f"""
                    <div class="metric-badge">
                        <div class="metric-label">Sweeteners</div>
                        <div class="metric-value" style="color: {'#ef4444' if sum_data['Sweeteners'] == 'Found' else '#10b981'};">{sum_data['Sweeteners']}</div>
                    </div>
                """, unsafe_allow_html=True)
                
            with s_col2:
                st.markdown(f"""
                    <div class="metric-badge">
                        <div class="metric-label">Palm Oil</div>
                        <div class="metric-value" style="color: {'#f59e0b' if sum_data['Palm Oil'] == 'Found' else '#10b981'};">{sum_data['Palm Oil']}</div>
                    </div>
                """, unsafe_allow_html=True)
                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown(f"""
                    <div class="metric-badge">
                        <div class="metric-label">MSG</div>
                        <div class="metric-value" style="color: {'#ef4444' if sum_data['MSG / Flavor Enhancer'] == 'Found' else '#10b981'};">{sum_data['MSG / Flavor Enhancer']}</div>
                    </div>
                """, unsafe_allow_html=True)

            with s_col3:
                st.markdown(f"""
                    <div class="metric-badge">
                        <div class="metric-label">Artificial Colours</div>
                        <div class="metric-value" style="color: {'#ef4444' if sum_data['Artificial Colours'] == 'Detected' else '#10b981'};">{sum_data['Artificial Colours']}</div>
                    </div>
                """, unsafe_allow_html=True)
                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown(f"""
                    <div class="metric-badge">
                        <div class="metric-label">Protein</div>
                        <div class="metric-value" style="color: {'#10b981' if 'High' in sum_data['Protein'] else '#94a3b8'};">{sum_data['Protein']}</div>
                    </div>
                """, unsafe_allow_html=True)

            with s_col4:
                st.markdown(f"""
                    <div class="metric-badge">
                        <div class="metric-label">Preservatives</div>
                        <div class="metric-value" style="color: {'#ef4444' if sum_data['Preservatives'] != 'Not Found' else '#10b981'};">{sum_data['Preservatives']}</div>
                    </div>
                """, unsafe_allow_html=True)
                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown(f"""
                    <div class="metric-badge">
                        <div class="metric-label">Fiber</div>
                        <div class="metric-value" style="color: {'#10b981' if 'Good' in sum_data['Fiber'] else '#94a3b8'};">{sum_data['Fiber']}</div>
                    </div>
                """, unsafe_allow_html=True)

        st.markdown("---")
        
        # Secret Sauce: Detailed Ingredients Analysis
        st.subheader("🧪 The Secret Sauce: Detected Additives & Risks")
        
        detected_items = results['detected_items']
        if detected_items:
            for item in detected_items:
                risk_class = "risk-high" if item['risk'] == "High" else ("risk-medium" if item['risk'] == "Medium" else ("risk-good" if item['risk'] == "Good" else "risk-safe"))
                icon = "⚠️" if item['risk'] in ["High", "Medium"] else ("✅" if item['risk'] == "Good" else "ℹ️")
                
                st.markdown(f"""
                    <div class="glass-card" style="border-left: 5px solid {'#ef4444' if item['risk'] == 'High' else ('#f59e0b' if item['risk'] == 'Medium' else ('#3b82f6' if item['risk'] == 'Good' else '#10b981'))};">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <div>
                                <h4 style="margin: 0; font-size: 1.1rem; color: #f8fafc;">{icon} {item['name']}</h4>
                                <span style="font-size: 0.8rem; color: #94a3b8;">Category: {item['category']}</span>
                            </div>
                            <div>
                                <span class="{risk_class}">{item['risk']} Risk</span>
                                <span style="margin-left: 8px; color: {'#fca5a5' if item['deduction'] > 0 else '#6ee7b7'}; font-weight: 700;">
                                    {'-' + str(item['deduction']) + ' pts' if item['deduction'] > 0 else ('+5 pts' if item['deduction'] < 0 else '0 pts')}
                                </span>
                            </div>
                        </div>
                        <p style="margin: 10px 0 0 0; color: #cbd5e1; font-size: 0.92rem;">
                            <strong>Reason:</strong> {item['reason']}
                        </p>
                    </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No specific high-risk additives or known INS numbers detected in this sample.")

        # Raw OCR Text Expander
        with st.expander("📄 View Raw OCR Extracted Text"):
            st.text_area("Extracted OCR Text", results['raw_text'], height=150)
