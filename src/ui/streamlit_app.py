"""
Ad Creative Generator - Streamlit Web UI

A user-friendly web interface for generating AI-powered ad creatives
for e-commerce products.
"""

import streamlit as st
import requests
import json
import pandas as pd
import time
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go

# Page configuration
st.set_page_config(
    page_title="Ad Creative Generator",
    page_icon="🎨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .creative-box {
        background-color: #f0f2f6;
        padding: 2rem;
        border-radius: 10px;
        border-left: 5px solid #1f77b4;
        margin: 1rem 0;
    }
    .metric-card {
        background-color: #ffffff;
        padding: 1.5rem;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .quality-excellent { color: #28a745; font-weight: bold; }
    .quality-good { color: #17a2b8; font-weight: bold; }
    .quality-fair { color: #ffc107; font-weight: bold; }
    .quality-poor { color: #dc3545; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# API configuration
API_URL = st.secrets.get("API_URL", "http://localhost:8080")

# Initialize session state
if 'history' not in st.session_state:
    st.session_state.history = []
if 'total_generated' not in st.session_state:
    st.session_state.total_generated = 0


def call_api(endpoint, method="GET", data=None):
    """Make API request with error handling"""
    try:
        url = f"{API_URL}{endpoint}"
        if method == "GET":
            response = requests.get(url, timeout=10)
        else:
            response = requests.post(url, json=data, timeout=30)
        
        response.raise_for_status()
        return response.json(), None
    except requests.exceptions.ConnectionError:
        return None, "❌ Cannot connect to API. Is the service running?"
    except requests.exceptions.Timeout:
        return None, "⏱️ Request timed out. Please try again."
    except requests.exceptions.HTTPError as e:
        return None, f"❌ API error: {e.response.status_code}"
    except Exception as e:
        return None, f"❌ Error: {str(e)}"


def get_quality_class(quality):
    """Get CSS class based on quality score"""
    if quality >= 0.9:
        return "quality-excellent"
    elif quality >= 0.8:
        return "quality-good"
    elif quality >= 0.7:
        return "quality-fair"
    else:
        return "quality-poor"


def get_quality_label(quality):
    """Get quality label"""
    if quality >= 0.9:
        return "Excellent ⭐⭐⭐"
    elif quality >= 0.8:
        return "Good ⭐⭐"
    elif quality >= 0.7:
        return "Fair ⭐"
    else:
        return "Needs Improvement"


# Header
st.markdown('<div class="main-header">🎨 Ad Creative Generator</div>', unsafe_allow_html=True)
st.markdown("Generate AI-powered ad creatives for your e-commerce products")

# Sidebar
with st.sidebar:
    st.header("⚙️ Settings")
    
    # API health check
    with st.spinner("Checking API status..."):
        health_data, error = call_api("/health")
        if error:
            st.error(error)
            st.stop()
        else:
            st.success("✅ API Connected")
    
    st.divider()
    
    # Model settings
    st.subheader("Model Configuration")
    use_ml_model = st.checkbox(
        "Use ML Model (GPT-2)", 
        value=False,
        help="Enable to use GPT-2 model instead of templates"
    )
    
    st.divider()
    
    # Statistics
    st.subheader("📊 Session Stats")
    st.metric("Creatives Generated", st.session_state.total_generated)
    
    if st.session_state.history:
        avg_quality = sum(h['quality'] for h in st.session_state.history) / len(st.session_state.history)
        st.metric("Average Quality", f"{avg_quality:.2f}")
    
    st.divider()
    
    # Quick actions
    st.subheader("🔗 Quick Links")
    st.markdown(f"[📊 Prometheus]({API_URL.replace('8080', '9090')})")
    st.markdown(f"[📈 Grafana]({API_URL.replace('8080', '3000')})")
    st.markdown(f"[🔬 MLflow]({API_URL.replace('8080', '5000')})")

# Main content
tabs = st.tabs(["🎯 Generate", "📝 Sample Products", "📊 Analytics", "📜 History"])

# Tab 1: Generate Creative
with tabs[0]:
    st.header("Generate Ad Creative")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Product Information")
        
        # Input method selection
        input_method = st.radio(
            "Input Method",
            ["Manual Entry", "Random Sample"],
            horizontal=True
        )
        
        if input_method == "Random Sample":
            if st.button("🎲 Load Random Product", type="primary"):
                with st.spinner("Fetching random product..."):
                    sample_data, error = call_api("/products/sample")
                    if error:
                        st.error(error)
                    else:
                        st.session_state.sample_product = sample_data
        
        # Input fields
        if input_method == "Manual Entry":
            product_title = st.text_input(
                "Product Title",
                placeholder="e.g., Wireless Bluetooth Headphones",
                help="Enter the product title"
            )
            product_description = st.text_area(
                "Product Description",
                placeholder="e.g., Premium noise-cancelling headphones with 30-hour battery life",
                height=100,
                help="Detailed product description"
            )
            product_brand = st.text_input(
                "Brand (Optional)",
                placeholder="e.g., TechAudio"
            )
        else:
            sample = st.session_state.get('sample_product', {})
            product_title = st.text_input("Product Title", value=sample.get('title', ''))
            product_description = st.text_area("Product Description", value=sample.get('description', ''), height=100)
            product_brand = st.text_input("Brand", value=sample.get('brand', ''))
        
        product_category = st.selectbox(
            "Category",
            ["Electronics", "Clothing & Accessories", "Household", "Books"],
            help="Select product category"
        )
        
        # Generate button
        col_btn1, col_btn2, col_btn3 = st.columns([1, 1, 2])
        with col_btn1:
            generate_btn = st.button("✨ Generate Creative", type="primary", use_container_width=True)
        with col_btn2:
            clear_btn = st.button("🔄 Clear", use_container_width=True)
        
        if clear_btn:
            st.rerun()
        
        if generate_btn:
            if not product_title or not product_description:
                st.error("⚠️ Please provide both title and description")
            else:
                with st.spinner("🎨 Generating creative..."):
                    start_time = time.time()
                    
                    payload = {
                        "title": product_title,
                        "description": product_description,
                        "brand": product_brand or None,
                        "category": product_category,
                        "use_ml_model": use_ml_model
                    }
                    
                    result, error = call_api("/predict", method="POST", data=payload)
                    
                    if error:
                        st.error(error)
                    else:
                        elapsed_time = time.time() - start_time
                        
                        # Store in history
                        history_entry = {
                            'timestamp': datetime.now().isoformat(),
                            'title': product_title,
                            'creative': result['creative'],
                            'quality': result['quality'],
                            'model_type': result['model_type'],
                            'category': product_category,
                            'elapsed_time': elapsed_time
                        }
                        st.session_state.history.insert(0, history_entry)
                        st.session_state.total_generated += 1
                        
                        # Display result
                        st.success("✅ Creative generated successfully!")
                        
                        quality = result['quality']
                        quality_class = get_quality_class(quality)
                        quality_label = get_quality_label(quality)
                        
                        st.markdown(f"""
                        <div class="creative-box">
                            <h3>📢 Generated Ad Creative</h3>
                            <p style="font-size: 1.2rem; line-height: 1.6;">{result['creative']}</p>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Metrics
                        metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
                        with metric_col1:
                            st.metric("Quality Score", f"{quality:.2f}")
                        with metric_col2:
                            st.metric("Quality Rating", quality_label)
                        with metric_col3:
                            st.metric("Model Type", result['model_type'].title())
                        with metric_col4:
                            st.metric("Generation Time", f"{elapsed_time:.2f}s")
                        
                        # Actions
                        action_col1, action_col2, action_col3 = st.columns(3)
                        with action_col1:
                            st.download_button(
                                "📥 Download",
                                data=result['creative'],
                                file_name=f"ad_creative_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                                mime="text/plain"
                            )
                        with action_col2:
                            if st.button("📋 Copy to Clipboard"):
                                st.info("💡 Use browser's copy function")
                        with action_col3:
                            if st.button("🔄 Generate Another"):
                                st.rerun()
    
    with col2:
        st.subheader("💡 Tips for Better Creatives")
        st.info("""
        **Product Title**
        - Be specific and descriptive
        - Include key features
        
        **Description**
        - Highlight unique selling points
        - Mention benefits, not just features
        - Keep it concise but informative
        
        **Quality Scores**
        - 0.9+ : Excellent
        - 0.8-0.9 : Good
        - 0.7-0.8 : Fair
        - <0.7 : Needs improvement
        """)
        
        st.divider()
        
        st.subheader("📌 Examples")
        with st.expander("Electronics"):
            st.code("""
Title: Wireless Bluetooth Earbuds
Description: Premium sound quality with 
active noise cancellation and 24-hour 
battery life. Perfect for work and gym.
            """)
        
        with st.expander("Clothing"):
            st.code("""
Title: Cotton Summer Dress
Description: Lightweight, breathable fabric 
with floral print. Perfect for casual 
outings and beach vacations.
            """)

# Tab 2: Sample Products
with tabs[1]:
    st.header("📝 Sample Products from Dataset")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        # Get categories
        categories_data, error = call_api("/products/categories")
        if error:
            st.error(error)
        else:
            selected_category = st.selectbox(
                "Filter by Category",
                ["All"] + categories_data.get('categories', [])
            )
    
    with col2:
        refresh_samples = st.button("🔄 Refresh", use_container_width=True)
    
    # Display sample products
    num_samples = st.slider("Number of samples", 1, 10, 5)
    
    with st.spinner("Loading samples..."):
        samples = []
        for _ in range(num_samples):
            sample_data, error = call_api("/products/sample")
            if sample_data:
                samples.append(sample_data)
    
    if samples:
        for idx, sample in enumerate(samples):
            if selected_category != "All" and sample.get('category') != selected_category:
                continue
            
            with st.expander(f"🛍️ {sample.get('title', 'Unknown Product')}", expanded=(idx == 0)):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.write(f"**Description:** {sample.get('description', 'N/A')}")
                    st.write(f"**Brand:** {sample.get('brand', 'N/A')}")
                    st.write(f"**Category:** {sample.get('category', 'N/A')}")
                
                with col2:
                    if st.button(f"Generate Creative", key=f"gen_{idx}"):
                        st.session_state.sample_product = sample
                        st.switch_page("Generate")

# Tab 3: Analytics
with tabs[2]:
    st.header("📊 Analytics Dashboard")
    
    if not st.session_state.history:
        st.info("📭 No data yet. Generate some creatives to see analytics!")
    else:
        df = pd.DataFrame(st.session_state.history)
        
        # Metrics row
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Generated", len(df))
        with col2:
            st.metric("Avg Quality", f"{df['quality'].mean():.3f}")
        with col3:
            st.metric("Avg Time", f"{df['elapsed_time'].mean():.2f}s")
        with col4:
            excellent_count = len(df[df['quality'] >= 0.9])
            st.metric("Excellent Creatives", excellent_count)
        
        st.divider()
        
        # Charts
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Quality Distribution")
            fig = px.histogram(
                df, 
                x='quality', 
                nbins=20,
                title="Quality Score Distribution",
                color_discrete_sequence=['#1f77b4']
            )
            fig.update_layout(showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("Category Breakdown")
            category_counts = df['category'].value_counts()
            fig = px.pie(
                values=category_counts.values,
                names=category_counts.index,
                title="Creatives by Category"
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Quality over time
        st.subheader("Quality Trend")
        df['index'] = range(len(df), 0, -1)
        fig = px.line(
            df, 
            x='index', 
            y='quality',
            title="Quality Score Over Time",
            markers=True
        )
        fig.update_xaxes(title="Generation Number (oldest to newest)")
        fig.update_yaxes(title="Quality Score")
        st.plotly_chart(fig, use_container_width=True)

# Tab 4: History
with tabs[3]:
    st.header("📜 Generation History")
    
    if not st.session_state.history:
        st.info("📭 No history yet. Generate your first creative!")
    else:
        # Filters
        col1, col2, col3 = st.columns([2, 2, 1])
        with col1:
            min_quality = st.slider("Min Quality", 0.0, 1.0, 0.0)
        with col2:
            filter_category = st.multiselect(
                "Categories",
                options=list(set(h['category'] for h in st.session_state.history)),
                default=list(set(h['category'] for h in st.session_state.history))
            )
        with col3:
            if st.button("🗑️ Clear History"):
                st.session_state.history = []
                st.session_state.total_generated = 0
                st.rerun()
        
        # Display history
        filtered_history = [
            h for h in st.session_state.history 
            if h['quality'] >= min_quality and h['category'] in filter_category
        ]
        
        st.write(f"Showing {len(filtered_history)} of {len(st.session_state.history)} items")
        
        for idx, entry in enumerate(filtered_history):
            with st.expander(
                f"🎨 {entry['title']} - Quality: {entry['quality']:.2f} - {entry['timestamp'][:19]}",
                expanded=(idx == 0)
            ):
                st.markdown(f"""
                <div class="creative-box">
                    <p>{entry['creative']}</p>
                </div>
                """, unsafe_allow_html=True)
                
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.write(f"**Quality:** {entry['quality']:.3f}")
                with col2:
                    st.write(f"**Model:** {entry['model_type']}")
                with col3:
                    st.write(f"**Category:** {entry['category']}")
                with col4:
                    st.write(f"**Time:** {entry['elapsed_time']:.2f}s")
                
                st.download_button(
                    "📥 Download",
                    data=entry['creative'],
                    file_name=f"creative_{idx}.txt",
                    key=f"download_{idx}"
                )

# Footer
st.divider()
st.markdown("""
<div style="text-align: center; color: #666; padding: 2rem;">
    <p>Ad Creative Generator v1.0 | Powered by MLOps Pipeline</p>
    <p>Made with ❤️ using Streamlit</p>
</div>
""", unsafe_allow_html=True)
