import streamlit as st
from PIL import Image
import numpy as np
import cv2
import io

from utils.classifier import classify_flower
from utils.edge_detection import detect_flower_edges
from utils.color_features import extract_color_features
from utils.garland_math import estimate_flower_count
from utils.pattern_generator import generate_pattern

# Try enhanced visualizer, fall back to simple if issues
try:
    from utils.garland_visualizer import draw_garland
except Exception as e:
    print(f"Using simplified visualizer: {e}")
    from utils.garland_visualizer_simple import draw_garland

from utils.pdf_export import export_garland_pdf
from utils.background_removal import remove_background


# ================= PAGE CONFIG =================
st.set_page_config(
    page_title="Bloom Braid Builder",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'About': "AI-Based System for Flower Recognition and Intelligent Garland Design"
    }
)

# ================= CUSTOM CSS =================
st.markdown("""
<style>
    /* Main container styling */
    .main {
        padding: 2rem;
    }
    
    /* Card-like containers */
    .stContainer {
        background: white;
        border-radius: 10px;
        padding: 1.5rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        margin-bottom: 1rem;
    }
    
    /* Success/Info boxes */
    .stSuccess, .stInfo, .stWarning, .stError {
        border-radius: 8px;
        padding: 1rem;
    }
    
    /* Metric cards */
    div[data-testid="metric-container"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 10px;
        padding: 1rem;
        color: white;
    }
    
    /* Headers */
    h1 {
        color: #667eea;
        font-weight: 700;
    }
    
    h2, h3 {
        color: #764ba2;
        font-weight: 600;
    }
    
    /* Buttons */
    .stButton > button {
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }
    
    /* File uploader */
    .uploadedFile {
        border-radius: 8px;
    }
    
    /* Radio buttons */
    .stRadio > div {
        background: #f8f9fa;
        border-radius: 8px;
        padding: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

# ================= SIDEBAR =================
with st.sidebar:
    st.image("https://raw.githubusercontent.com/twitter/twemoji/master/assets/72x72/1f338.png", width=80)
    st.title("🌸 Bloom Braid Builder")
    st.markdown("---")
    
    st.subheader("📖 How to Use")
    st.markdown("""
    1. **Upload** or **scan** a flower image
    2. View **AI analysis** results
    3. Customize **garland design**
    4. Preview **3D visualization**
    5. **Export** as PDF
    """)
    
    st.markdown("---")
    st.subheader("⚙️ Settings")
    
    # Advanced settings
    show_advanced = st.checkbox("Show Advanced Analysis", value=False)
    auto_enhance = st.checkbox("Auto-enhance Images", value=True)
    
    st.markdown("---")
    st.info("💡 **Tip**: Use top-view flower images for best results!")

# ================= MAIN CONTENT =================
col_header1, col_header2 = st.columns([3, 1])

with col_header1:
    st.title("🌸 Bloom Braid Builder – Flower Analyzer")
    st.markdown("**AI-powered garland design assistant**")

with col_header2:
    st.metric("Version", "2.0", "Enhanced")

st.markdown("---")

# ================= INPUT SECTION =================
st.header("📷 Step 1: Upload Flower Image")

col1, col2 = st.columns([2, 1])

with col1:
    input_mode = st.radio(
        "Choose input method:",
        ["📁 Upload Image", "📷 Scan using Camera"],
        horizontal=True
    )

with col2:
    if st.button("🔄 Reset All", type="secondary"):
        st.rerun()

pil_image = None
flower_cutout = None

# ================= CAMERA INPUT =================
if input_mode == "📷 Scan using Camera":
    camera_image = st.camera_input("Capture Flower")
    if camera_image is not None:
        try:
            pil_image = Image.open(camera_image).convert("RGB")
            st.success("✅ Image captured successfully!")
        except Exception as e:
            st.error(f"❌ Error loading camera image: {str(e)}")

# ================= UPLOAD INPUT =================
else:
    uploaded_file = st.file_uploader(
        "Upload flower image (JPG, PNG, JPEG)",
        type=["jpg", "png", "jpeg"],
        help="Upload a clear top-view image of the flower"
    )
    
    if uploaded_file is not None:
        try:
            pil_image = Image.open(uploaded_file).convert("RGB")
            
            # Progress indicator
            with st.spinner("🔄 Processing image..."):
                # Convert to RGBA for background removal
                pil_image_rgba = pil_image.convert("RGBA")
                flower_cutout = remove_background(pil_image_rgba)
            
            col_img1, col_img2 = st.columns(2)
            with col_img1:
                st.image(pil_image, caption="Original Image", use_container_width=True)
            with col_img2:
                st.image(flower_cutout, caption="✨ Background Removed", use_container_width=True)
                
        except Exception as e:
            st.error(f"❌ Error processing image: {str(e)}")
            pil_image = None
    else:
        st.info("📤 Please upload a flower image to begin analysis")

# ================= PROCESS IMAGE =================
if pil_image is not None:
    
    # Convert to OpenCV format
    image = np.array(pil_image)
    image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
    
    # Use cutout if available, otherwise use original
    display_image = flower_cutout if flower_cutout is not None else pil_image
    
    st.markdown("---")
    st.header("🔍 Step 2: AI Analysis Results")
    
    # Create tabs for better organization
    tab1, tab2, tab3, tab4 = st.tabs([
        "🌼 Classification", 
        "🎨 Color Analysis", 
        "📐 Shape Analysis",
        "🧩 Edge Detection"
    ])
    
    # ================= TAB 1: CLASSIFICATION =================
    with tab1:
        try:
            with st.spinner("🤖 Analyzing flower..."):
                flower, confidence = classify_flower(pil_image)
            
            col_class1, col_class2 = st.columns([2, 1])
            
            with col_class1:
                st.success(f"### Detected: **{flower}**")
                st.progress(confidence / 100)
                st.caption(f"Confidence: {confidence:.1f}%")
                
                # Confidence interpretation
                if confidence >= 90:
                    st.success("✅ High confidence detection")
                elif confidence >= 70:
                    st.warning("⚠️ Moderate confidence")
                else:
                    st.error("❌ Low confidence - results may vary")
            
            with col_class2:
                st.metric("Confidence Score", f"{confidence:.1f}%")
                
        except Exception as e:
            st.error(f"❌ Classification error: {str(e)}")
    
    # ================= TAB 2: COLOR ANALYSIS =================
    with tab2:
        try:
            color_features = extract_color_features(image)
            
            col_color1, col_color2 = st.columns([1, 2])
            
            with col_color1:
                # Create color swatch
                color_patch = np.zeros((150, 150, 3), dtype=np.uint8)
                color_patch[:] = color_features["rgb"][::-1]
                st.image(color_patch, caption="Dominant Color", use_container_width=True)
            
            with col_color2:
                st.subheader(f"🎨 {color_features['color_name']}")
                
                r, g, b = color_features['rgb']
                st.write(f"**RGB Values:** `({r}, {g}, {b})`")
                st.write(f"**Hex Code:** `#{r:02x}{g:02x}{b:02x}`".upper())
                
                # Color components
                col_r, col_g, col_b = st.columns(3)
                with col_r:
                    st.metric("Red", r)
                with col_g:
                    st.metric("Green", g)
                with col_b:
                    st.metric("Blue", b)
                    
        except Exception as e:
            st.error(f"❌ Color extraction error: {str(e)}")
    
    # ================= TAB 3: SHAPE ANALYSIS =================
    with tab3:
        try:
            edges, area, perimeter, circularity, contour = detect_flower_edges(image)
            
            col_shape1, col_shape2 = st.columns([1, 2])
            
            with col_shape1:
                # Display contour if available
                if contour is not None:
                    contour_img = image.copy()
                    cv2.drawContours(contour_img, [contour], -1, (0, 255, 0), 3)
                    contour_img = cv2.cvtColor(contour_img, cv2.COLOR_BGR2RGB)
                    st.image(contour_img, caption="Flower Contour", use_container_width=True)
            
            with col_shape2:
                st.subheader("📊 Shape Metrics")
                
                # Metrics in columns
                metric_col1, metric_col2, metric_col3 = st.columns(3)
                with metric_col1:
                    st.metric("Area", f"{int(area):,} px²")
                with metric_col2:
                    st.metric("Perimeter", f"{int(perimeter):,} px")
                with metric_col3:
                    st.metric("Circularity", f"{circularity:.2f}")
                
                # Circularity interpretation
                st.write("**Shape Quality:**")
                if circularity > 0.7:
                    st.success("🌟 Excellent - Perfect for garlands")
                elif circularity > 0.5:
                    st.success("✅ Good - Suitable for garlands")
                elif circularity > 0.4:
                    st.warning("⚠️ Fair - May need spacing adjustments")
                else:
                    st.error("❌ Poor - Not ideal for traditional garlands")
                    
        except Exception as e:
            st.error(f"❌ Shape analysis error: {str(e)}")
    
    # ================= TAB 4: EDGE DETECTION =================
    with tab4:
        try:
            if edges is not None:
                st.image(edges, caption="Edge Detection Result", use_container_width=True, clamp=True, channels="GRAY")
                
                if show_advanced:
                    st.subheader("🔬 Advanced Analysis")
                    st.write("**Edge Detection Algorithm:** Canny Edge Detection")
                    st.write("**Purpose:** Identifies flower boundaries for accurate measurements")
            else:
                st.warning("⚠️ Edge detection failed")
                
        except Exception as e:
            st.error(f"❌ Edge detection error: {str(e)}")
    
    # ================= GARLAND DESIGN SECTION =================
    st.markdown("---")
    st.header("🧶 Step 3: Design Your Garland")
    
    col_design1, col_design2 = st.columns([1, 1])
    
    with col_design1:
        st.subheader("📏 Dimensions")
        
        garland_length = st.slider(
            "Garland Length (cm)",
            min_value=10,
            max_value=500,
            value=100,
            step=5,
            help="Total length of the garland"
        )
        
        garland_width = st.selectbox(
            "Garland Width",
            ["Single Strand", "Double Strand", "Triple Strand"],
            help="Number of flower strands"
        )
        
        spacing = st.slider(
            "Flower Spacing (mm)",
            min_value=2,
            max_value=20,
            value=5,
            step=1,
            help="Distance between flowers"
        )
    
    with col_design2:
        st.subheader("🎨 Style")
        
        garland_shape = st.selectbox(
            "Garland Shape",
            [
                "U_SHAPE",
                "DEEP_U",
                "STRAIGHT",
                "OVAL",
                "VERTICAL",
                "HEART"
            ],
            help="Select the overall shape"
        )
        
        pattern_type = st.selectbox(
            "Garland Pattern",
            ["Single Color", "Alternating Colors", "Gradient", "Random"],
            help="Flower arrangement pattern"
        )
        
        # Color scheme for alternating patterns
        if pattern_type != "Single Color":
            st.color_picker("Secondary Color", "#FF69B4")
    
    # ================= FLOWER COUNT ESTIMATION =================
    try:
        flower_count = estimate_flower_count(
            area=area,
            circularity=circularity,
            garland_length_cm=garland_length,
            spacing_mm=spacing
        )
        
        st.markdown("---")
        st.subheader("📊 Garland Summary")
        
        sum_col1, sum_col2, sum_col3, sum_col4 = st.columns(4)
        
        with sum_col1:
            st.metric("Total Flowers", f"{flower_count}", help="Estimated number of flowers needed")
        
        with sum_col2:
            cost_per_flower = 5  # Example cost
            total_cost = flower_count * cost_per_flower
            st.metric("Est. Cost", f"₹{total_cost}", help=f"@ ₹{cost_per_flower}/flower")
        
        with sum_col3:
            time_per_flower = 0.5  # minutes
            total_time = int(flower_count * time_per_flower)
            st.metric("Est. Time", f"{total_time} min", help="Approximate assembly time")
        
        with sum_col4:
            st.metric("Length", f"{garland_length} cm", help="Total garland length")
        
    except Exception as e:
        st.error(f"❌ Calculation error: {str(e)}")
        flower_count = 50  # Default fallback
    
    # ================= PATTERN GENERATION =================
    try:
        flower_rgba = display_image.convert("RGBA") if display_image else pil_image.convert("RGBA")
        
        with st.spinner("🎨 Generating pattern..."):
            pattern = generate_pattern(
                flower_count,
                flower_rgba,
                pattern_type
            )
        
        if show_advanced:
            with st.expander("🔍 View Pattern Data"):
                st.json({
                    "total_flowers": len(pattern),
                    "pattern_type": pattern_type,
                    "sample": str(pattern[:5])
                })
        
    except Exception as e:
        st.error(f"❌ Pattern generation error: {str(e)}")
        pattern = []
    
    # ================= GARLAND VISUALIZATION =================
    st.markdown("---")
    st.header("👁️ Step 4: 3D Preview")
    
    try:
        with st.spinner("🎨 Rendering 3D garland preview..."):
            garland_img = draw_garland(
                pattern=pattern,
                flower_image=flower_rgba,
                width_type=garland_width,
                shape=garland_shape
            )
        
        st.image(garland_img, caption=f"Your {garland_shape} Garland Design", use_container_width=True)
        
        # Download garland image
        buf = io.BytesIO()
        garland_img.save(buf, format="PNG")
        st.download_button(
            label="💾 Download Garland Image",
            data=buf.getvalue(),
            file_name=f"garland_preview_{garland_shape}.png",
            mime="image/png"
        )
        
    except Exception as e:
        st.error(f"❌ Visualization error: {str(e)}")
    
    # ================= EXPORT PDF =================
    st.markdown("---")
    st.header("📄 Step 5: Export Design")
    
    col_export1, col_export2 = st.columns([2, 1])
    
    with col_export1:
        if st.button("📄 Generate PDF Report", type="primary", use_container_width=True):
            try:
                with st.spinner("📝 Creating PDF report..."):
                    data = {
                        "Flower": flower,
                        "Confidence": f"{confidence:.1f}%",
                        "Color": color_features["color_name"],
                        "RGB": str(color_features["rgb"]),
                        "Area": f"{int(area)} px²",
                        "Perimeter": f"{int(perimeter)} px",
                        "Circularity": round(circularity, 2),
                        "Garland Length (cm)": garland_length,
                        "Garland Width": garland_width,
                        "Garland Shape": garland_shape,
                        "Spacing (mm)": spacing,
                        "Estimated Flowers": flower_count,
                        "Pattern": pattern_type,
                        "Estimated Cost": f"₹{flower_count * 5}",
                        "Estimated Time": f"{int(flower_count * 0.5)} minutes"
                    }
                    
                    pdf_path = export_garland_pdf(data, garland_img)
                    
                    # Read PDF and create download button
                    with open(pdf_path, "rb") as pdf_file:
                        pdf_bytes = pdf_file.read()
                    
                    st.success("✅ PDF report generated successfully!")
                    
                    st.download_button(
                        label="📥 Download PDF Report",
                        data=pdf_bytes,
                        file_name="garland_design_report.pdf",
                        mime="application/pdf"
                    )
                    
            except Exception as e:
                st.error(f"❌ PDF export error: {str(e)}")
    
    with col_export2:
        st.info("💡 **The PDF includes:**\n- Flower analysis\n- Design specifications\n- Material requirements\n- Cost estimation")

# ================= FOOTER =================
st.markdown("---")
col_footer1, col_footer2, col_footer3 = st.columns(3)

with col_footer1:
    st.caption("🌸 Bloom Braid Builder v2.0")
with col_footer2:
    st.caption("💻 AI-Powered Garland Design")
with col_footer3:
    st.caption("🎨 Made with ❤️ using Streamlit")