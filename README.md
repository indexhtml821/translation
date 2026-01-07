# 🌐 Document Translator App

A Streamlit application that translates images and PDFs to different languages using OpenAI's GPT models.

## Features

- 📤 Upload images (PNG, JPG, JPEG) or PDF files
- 🔍 Extract text using GPT-4 Vision (OCR)
- 🌐 Translate to multiple languages
- 📄 Generate translated PDF output
- 💾 Download translated documents

## Prerequisites

### Windows
1. **Python 3.8 or higher** - [Download Python](https://www.python.org/downloads/)

2. **Poppler for PDF processing**:
   - Download Poppler for Windows from [here](https://github.com/oschwartz10612/poppler-windows/releases/)
   - Extract the zip file
   - Add the `bin` folder to your PATH:
     - Right-click "This PC" → Properties → Advanced system settings
     - Click "Environment Variables"
     - Under "System variables", find "Path" and click "Edit"
     - Click "New" and add the path to the Poppler `bin` folder (e.g., `C:\poppler\Library\bin`)
     - Click OK to save

3. **OpenAI API Key** - Get one from [OpenAI Platform](https://platform.openai.com/api-keys)

## Installation

1. **Clone or download this project**

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. **Run the Streamlit app**:
   ```bash
   streamlit run app.py
   ```

2. **Access the app** in your browser (usually opens automatically at `http://localhost:8501`)

3. **Configure the app**:
   - Enter your OpenAI API key in the sidebar
   - Select target language
   - Choose translation mode

4. **Upload and translate**:
   - Upload an image or PDF file
   - Click "Translate"
   - Download the translated PDF

## Supported Languages

- Spanish
- English
- French
- German
- Italian
- Portuguese
- Chinese
- Japanese
- Korean
- Arabic

## Translation Modes

- **Document Text**: Extracts and translates text from documents
- **Image OCR + Translation**: Uses GPT-4 Vision to read text from images and translate

## Troubleshooting

### "pdf2image" errors
- Make sure Poppler is installed and added to your PATH
- Restart your terminal/command prompt after adding Poppler to PATH

### API errors
- Verify your OpenAI API key is correct
- Check your OpenAI account has available credits
- Ensure you have access to GPT-4 models

### Memory issues with large PDFs
- Try processing fewer pages at a time
- Reduce image quality before upload
- Close other applications to free up memory

## Cost Considerations

This app uses OpenAI's API which incurs costs based on usage:
- GPT-4 Vision: ~$0.01-0.03 per image
- GPT-4: ~$0.03-0.06 per 1000 tokens

Monitor your usage at [OpenAI Usage Dashboard](https://platform.openai.com/usage)

## Notes

- The app requires an active internet connection
- Processing time depends on document size and complexity
- Large PDFs may take several minutes to process
- The app saves temporary files which are automatically cleaned up

## License

MIT License - Feel free to modify and use as needed

## Support

For issues or questions, please refer to:
- [Streamlit Documentation](https://docs.streamlit.io/)
- [OpenAI API Documentation](https://platform.openai.com/docs)
