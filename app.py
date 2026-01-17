import streamlit as st
import time
import zipfile
from io import BytesIO

# --- 1. CONVERSION LOGIC (The Engine) ---
def convert_adv_to_stn(file_content, filename):
    """
    Real logic placeholder.
    Returns: (success_boolean, converted_data_or_error_message)
    """
    try:
        # DATA PROCESSING GOES HERE
        # Example: decoding bytes to string, replacing text, re-encoding
        text_data = file_content.decode('utf-8', errors='ignore') 
        
        # Mock transformation: Just changing header for demo
        converted_text = text_data.replace("ADV", "STN_CONVERTED")
        
        return True, converted_text.encode('utf-8')
    except Exception as e:
        return False, str(e)

# --- 2. PAGE SETUP ---
st.set_page_config(page_title="ADV > STN Converter", layout="wide")

st.markdown("""
<style>
    .stButton>button { width: 100%; border-radius: 5px; height: 3em; background-color: #FF4B4B; color: white; }
    .success-box { padding: 1rem; background-color: #D4EDDA; color: #155724; border-radius: 5px; text-align: center; }
</style>
""", unsafe_allow_html=True)

st.title("⚡ Batch File Converter (ADV to STN)")
st.markdown("Upload up to **5,000 files**. The system will process them and generate a **single ZIP file** for download.")
st.divider()

# --- 3. INPUT SECTION ---
col1, col2 = st.columns([2, 1])

with col1:
    uploaded_files = st.file_uploader(
        "Step 1: Upload Files", 
        type=["adv", "txt"], # Add other extensions if needed
        accept_multiple_files=True
    )

with col2:
    st.info("💡 **Tip:** For 5,000 files, the upload might take a moment depending on your internet speed.")
    output_name = st.text_input("Output Filename", "Batch_Converted_Files")

# --- 4. PROCESSING SECTION ---
if uploaded_files:
    # Summary of upload
    st.write(f"**Status:** {len(uploaded_files)} files ready for conversion.")
    
    if st.button("Step 2: Convert & Zip"):
        
        # UI Elements for progress
        progress_bar = st.progress(0)
        status_area = st.empty()
        
        # Memory buffer for the ZIP file
        zip_buffer = BytesIO()
        
        # Counters
        success_count = 0
        error_count = 0
        error_log = []

        start_time = time.time()

        # --- ZIP CREATION LOOP ---
        with zipfile.ZipFile(zip_buffer, "a", zipfile.ZIP_DEFLATED, False) as zip_file:
            
            total_files = len(uploaded_files)
            
            for i, file in enumerate(uploaded_files):
                # Update Progress Bar (only every 1% to save UI rendering time)
                if i % max(1, (total_files // 100)) == 0:
                    progress_bar.progress((i + 1) / total_files)
                    status_area.text(f"Processing file {i+1} of {total_files}...")

                # Process File
                content = file.read()
                success, result = convert_adv_to_stn(content, file.name)
                
                if success:
                    # Write converted file to ZIP
                    new_name = file.name.rsplit('.', 1)[0] + ".stn"
                    zip_file.writestr(new_name, result)
                    success_count += 1
                else:
                    # Log error
                    error_count += 1
                    error_log.append(f"{file.name}: {result}")

            # If there were errors, add a log file to the ZIP
            if error_log:
                log_content = "Conversion Errors:\n" + "\n".join(error_log)
                zip_file.writestr("conversion_errors_log.txt", log_content)

        # Final UI Updates
        progress_bar.progress(100)
        duration = round(time.time() - start_time, 2)
        status_area.empty()
        
        st.markdown(f"""
        <div class="success-box">
            <b>Process Complete in {duration}s!</b><br>
            ✅ Successful: {success_count} | ❌ Failed: {error_count}
        </div>
        """, unsafe_allow_html=True)

        # --- 5. DOWNLOAD SECTION ---
        st.divider()
        st.subheader("Step 3: Download")
        
        # Calculate file size in MB
        zip_size_mb = zip_buffer.getbuffer().nbytes / (1024 * 1024)
        
        st.download_button(
            label=f"⬇️ Download ZIP ({zip_size_mb:.2f} MB)",
            data=zip_buffer.getvalue(),
            file_name=f"{output_name}.zip",
            mime="application/zip",
            help="Click to save the converted batch to your computer."
        )