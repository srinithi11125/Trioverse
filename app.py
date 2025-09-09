# app.py
import streamlit as st
import os
from text_extractor import TextExtractor
from granite_processor import GraniteProcessor

# Set up the Streamlit app
st.set_page_config(
    page_title="EchoVerse - AI Audiobook Creator",
    page_icon="🎙️",
    layout="wide"
)

# Initialize session state
if 'processed_text' not in st.session_state:
    st.session_state.processed_text = None
if 'chapters' not in st.session_state:
    st.session_state.chapters = None

def main():
    st.title("🎙️ EchoVerse - AI Audiobook Creator")
    st.markdown("Convert your books into audiobooks with AI-powered processing!")
    
    # Sidebar for navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox("Choose a step:", [
        "📁 Upload Book",
        "🤖 Process with AI", 
        "🎵 Generate Audio"
    ])
    
    if page == "📁 Upload Book":
        upload_page()
    elif page == "🤖 Process with AI":
        process_page()
    elif page == "🎵 Generate Audio":
        audio_page()

def upload_page():
    st.header("📁 Upload Your Book")
    
    # File uploader
    uploaded_file = st.file_uploader(
        "Choose a file", 
        type=['txt', 'pdf', 'docx'],
        help="Supported formats: TXT, PDF, DOCX"
    )
    
    if uploaded_file is not None:
        # Save uploaded file
        temp_path = os.path.join("temp", uploaded_file.name)
        os.makedirs("temp", exist_ok=True)
        
        with open(temp_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        st.success(f"✅ Uploaded: {uploaded_file.name}")
        
        # Extract text
        if st.button("📖 Extract Text"):
            with st.spinner("Extracting text from file..."):
                try:
                    extractor = TextExtractor()
                    text = extractor.extract_text(temp_path)
                    
                    st.session_state.extracted_text = text
                    st.session_state.file_name = uploaded_file.name
                    
                    st.success("✅ Text extracted successfully!")
                    
                    # Show preview
                    st.subheader("📄 Text Preview")
                    st.text_area("Extracted text (first 500 characters):", 
                               text[:500], height=200)
                    
                    st.info("👉 Go to 'Process with AI' to continue!")
                    
                except Exception as e:
                    st.error(f"❌ Error extracting text: {str(e)}")

def process_page():
    st.header("🤖 Process with AI")
    
    if 'extracted_text' not in st.session_state:
        st.warning("⚠️ Please upload and extract text first!")
        return
    
    text = st.session_state.extracted_text
    
    st.info(f"Processing text from: {st.session_state.file_name}")
    st.info(f"Text length: {len(text)} characters")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🔍 Detect Chapters"):
            with st.spinner("AI is detecting chapters..."):
                try:
                    processor = GraniteProcessor()
                    chapters = processor.detect_chapters(text)
                    
                    st.session_state.chapters = chapters
                    
                    st.success(f"✅ Found {len(chapters)} chapters!")
                    
                    # Display chapters
                    for i, chapter in enumerate(chapters):
                        st.write(f"**Chapter {i+1}:** {chapter['title']}")
                        
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
    
    with col2:
        if st.button("💬 Identify Dialogue"):
            with st.spinner("AI is identifying dialogue..."):
                try:
                    processor = GraniteProcessor()
                    dialogue_text = processor.identify_dialogue(text[:1000])  # Process first 1000 chars
                    
                    st.session_state.dialogue_text = dialogue_text
                    
                    st.success("✅ Dialogue identified!")
                    
                    # Show preview
                    st.text_area("Dialogue identification (preview):", 
                               dialogue_text[:500], height=150)
                        
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
    
    if st.button("✨ Enhance Text for Speech"):
        with st.spinner("Enhancing text for speech..."):
            try:
                processor = GraniteProcessor()
                enhanced_text = processor.enhance_for_speech(text)
                
                st.session_state.enhanced_text = enhanced_text
                
                st.success("✅ Text enhanced for speech!")
                
                st.info("👉 Go to 'Generate Audio' to create your audiobook!")
                    
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")

def audio_page():
    st.header("🎵 Generate Audio")
    
    if 'enhanced_text' not in st.session_state:
        st.warning("⚠️ Please process the text with AI first!")
        return
    
    st.info("🚧 Audio generation coming soon!")
    st.info("For now, you can see your processed text:")
    
    if st.checkbox("Show enhanced text"):
        st.text_area("Enhanced text:", 
                    st.session_state.enhanced_text[:1000], 
                    height=300)

if __name__ == "__main__":
    main()