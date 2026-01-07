import streamlit as st
from PIL import Image
import io
import os
from pdf2image import convert_from_bytes
from openai import OpenAI
from reportlab.lib.pagesizes import letter
import requests
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
import base64
import tempfile

# Set page config
st.set_page_config(
    page_title="Document Translator",
    page_icon="🌐",
    layout="wide"
)

# Title and description
st.title("📄 Document Translator")
st.markdown("Upload an image or PDF and translate it to your desired language using AI")

# Sidebar for configuration
st.sidebar.header("⚙️ Configuration")

# API Key input
api_key = st.sidebar.text_input("OpenAI API Key", type="password", help="Enter your OpenAI API key")

# Target language selection
target_language = st.sidebar.selectbox(
    "Target Language",
    ["Spanish", "English", "French", "German", "Italian", "Portuguese", "Chinese", "Japanese", "Korean", "Arabic"]
)

# Image model selection
image_model = st.sidebar.selectbox(
    "Image Generation Model",
    ["gpt-image-1.5", "gpt-image-1", "gpt-image-1-mini"],
    help="gpt-image-1.5: Best quality for documents | gpt-image-1: Good quality | gpt-image-1-mini: Faster & cheaper"
)

st.sidebar.info("💡 The AI will generate a new image with translated text.")

def encode_image_to_base64(image):
    """Convert PIL Image to base64 string"""
    try:
        if image is None:
            st.error("❌ Image object is None in encode_image_to_base64")
            raise ValueError("Image is None")
        
        # Debug info
        st.write(f"🔍 Image mode: {image.mode}, Size: {image.size}")
        
        buffered = io.BytesIO()
        
        # Convert to RGB if necessary (handles RGBA, P, etc.)
        if image.mode not in ('RGB', 'L'):
            st.write(f"Converting image from {image.mode} to RGB")
            image = image.convert('RGB')
        
        image.save(buffered, format="PNG")
        encoded = base64.b64encode(buffered.getvalue()).decode()
        st.write(f"✅ Image encoded successfully ({len(encoded)} chars)")
        return encoded
    except AttributeError as e:
        st.error(f"❌ AttributeError: {str(e)} - Image object doesn't have expected attributes")
        st.write(f"Image type: {type(image)}")
        raise
    except Exception as e:
        st.error(f"❌ Error encoding image: {str(e)}")
        st.write(f"Image type: {type(image)}")
        raise


def generate_translated_image(image, target_lang, api_key, model="gpt-image-1.5"):
    """Generate a new image with translated text using image editing API"""
    try:
        client = OpenAI(api_key=api_key)
        
        st.info(f"🎨 Translating image with {model}...")
        
        # Convert image to PNG bytes for upload
        buffered = io.BytesIO()
        
        # Ensure RGB format
        if image.mode not in ('RGB', 'RGBA'):
            image = image.convert('RGB')
        
        image.save(buffered, format="PNG")
        buffered.seek(0)  # Reset buffer position
        
        # Create a file-like object with proper name for mimetype detection
        buffered.name = "image.png"
        
        # Create a prompt for editing
        edit_prompt = f"Translate all text in this image to {target_lang}. Keep everything else exactly the same: colors, layout, fonts, design, graphics."
        
        with st.expander("🔍 Edit Prompt"):
            st.write(edit_prompt)
        
        # Use image editing API (like ChatGPT Images feature)
        image_response = client.images.edit(
            model=model,
            image=buffered,
            prompt=edit_prompt,
            size="1024x1024",
            n=1
        )
        
        # Get result - check if it's URL or b64_json
        if hasattr(image_response.data[0], 'b64_json') and image_response.data[0].b64_json:
            b64 = image_response.data[0].b64_json
            result_bytes = base64.b64decode(b64)
        elif hasattr(image_response.data[0], 'url') and image_response.data[0].url:
            import requests
            result_bytes = requests.get(image_response.data[0].url).content
        else:
            st.error("No image data received from API")
            return None
        
        st.write(f"✅ Image edited successfully ({len(result_bytes)} bytes)")
        
        return {"image_bytes": result_bytes}
        
    except Exception as e:
        error_msg = str(e)
        if "content_policy_violation" in error_msg:
            st.error("⚠️ The image was rejected due to content policies.")
        else:
            st.error(f"Translation error: {error_msg}")
        return None

def create_pdf_from_text(text, output_path):
    """Create a PDF from translated text"""
    try:
        c = canvas.Canvas(output_path, pagesize=letter)
        width, height = letter
        
        # Set up text formatting
        c.setFont("Helvetica", 12)
        
        # Split text into lines and pages
        lines = text.split('\n')
        y_position = height - 50
        line_height = 15
        
        for line in lines:
            # Check if we need a new page
            if y_position < 50:
                c.showPage()
                c.setFont("Helvetica", 12)
                y_position = height - 50
            
            # Wrap long lines
            if len(line) > 80:
                words = line.split()
                current_line = ""
                for word in words:
                    if len(current_line + word) < 80:
                        current_line += word + " "
                    else:
                        c.drawString(50, y_position, current_line)
                        y_position -= line_height
                        current_line = word + " "
                        
                        if y_position < 50:
                            c.showPage()
                            c.setFont("Helvetica", 12)
                            y_position = height - 50
                
                if current_line:
                    c.drawString(50, y_position, current_line)
                    y_position -= line_height
            else:
                c.drawString(50, y_position, line)
                y_position -= line_height
        
        c.save()
        return True
    except Exception as e:
        st.error(f"PDF creation error: {str(e)}")
        return False

def process_uploaded_file(uploaded_file, target_lang, api_key, model="gpt-image-1.5"):
    """Process the uploaded file and return translated images/PDF"""
    
    if not api_key:
        st.error("⚠️ Please enter your OpenAI API key in the sidebar")
        return None
    
    with st.spinner("Processing your document..."):
        try:
            generated_images = []
            translated_text = ""
            
            # Handle PDF files
            if uploaded_file.type == "application/pdf":
                # Convert PDF to images
                pdf_bytes = uploaded_file.read()
                images = convert_from_bytes(pdf_bytes)
                
                if not images:
                    st.error("❌ Failed to convert PDF to images. The PDF might be empty or corrupted.")
                    return None
                
                st.info(f"📄 PDF converted to {len(images)} page(s)")
                
                # Process each page
                for i, image in enumerate(images):
                    if image is None:
                        st.warning(f"⚠️ Skipping page {i+1} (failed to convert)")
                        continue
                        
                    st.write(f"🎨 Generating translated page {i+1}/{len(images)} in {target_lang}...")
                    
                    result = generate_translated_image(image, target_lang, api_key, model)
                    if result and "image_bytes" in result and result["image_bytes"]:
                        generated_images.append(result["image_bytes"])
                        
                        # Show generated image
                        st.image(result["image_bytes"], caption=f"Translated Page {i+1}", use_column_width=True)
                    else:
                        st.error(f"Failed to translate page {i+1} (empty result)")
                        return None
            
            # Handle image files
            else:
                st.write("📂 Processing image file...")
                try:
                    image = Image.open(uploaded_file)
                    st.write(f"✅ Image opened: {type(image)}")
                except Exception as e:
                    st.error(f"❌ Failed to open image: {str(e)}")
                    return None
                
                if image is None:
                    st.error("❌ Image.open returned None")
                    return None
                
                col1, col2 = st.columns(2)
                with col1:
                    st.image(image, caption="Original Image", use_column_width=True)
                
                st.write(f"🎨 Generating translated image in {target_lang}...")
                result = generate_translated_image(image, target_lang, api_key, model)
                
                if result and "image_bytes" in result and result["image_bytes"]:
                    generated_images.append(result["image_bytes"])
                    
                    with col2:
                        st.image(result["image_bytes"], caption="Translated Image", use_column_width=True)
                else:
                    st.error("Translation failed (empty result)")
                    return None
            
            # Return the list of generated image URLs
            return generated_images
                
        except Exception as e:
            st.error(f"Error processing file: {str(e)}")
            return None

# Main app
st.markdown("---")

# File uploader
uploaded_file = st.file_uploader(
    "📤 Upload your document",
    type=['png', 'jpg', 'jpeg', 'pdf'],
    help="Upload an image (PNG, JPG, JPEG) or PDF file"
)

if uploaded_file is not None:
    st.success(f"✅ File uploaded: {uploaded_file.name}")
    
    col1, col2 = st.columns([1, 4])
    
    with col1:
        if st.button("🚀 Translate", type="primary", use_container_width=True):
            generated_images = process_uploaded_file(
                uploaded_file, 
                target_language, 
                api_key,
                image_model
            )
            
            if generated_images:
                st.success("✅ Translation completed!")
                
                # Download buttons for each image
                for i, img_bytes in enumerate(generated_images):
                    st.download_button(
                        label=f"📅 Download Image {i+1}" if len(generated_images) > 1 else "📅 Download Translated Image",
                        data=img_bytes,
                        file_name=f"translated_{i+1}.png" if len(generated_images) > 1 else "translated.png",
                        mime="image/png",
                        key=f"download_{i}"
                    )

# Footer
st.markdown("---")
st.markdown("""
    <div style='text-align: center'>
        <p>Made with ❤️ using Streamlit and OpenAI</p>
    </div>
""", unsafe_allow_html=True)
