# AI Marketing Copywriter & Tone Transformer

A production-ready Generative AI SaaS application that automatically transforms raw product details and requirements into high-performing, platform-optimized copywriting campaigns. Powered by **NVIDIA NIM (Inference Microservices)**, **LangChain**, and **Streamlit**.

---

## 🌟 Features

- **Prompt Template Library**: Instant pre-filled campaign configurations for *SaaS*, *E-commerce*, *Mobile Apps*, *AI Software*, *EdTech*, *HealthTech*, and *Fitness Products*.
- **Multi-Output Generation Hub**: Generate a comprehensive suite of creative assets in a single click:
  - Primary Copy
  - Alternate Copy A (benefit-led)
  - Alternate Copy B (problem-solution/urgency-led)
  - Short/Mobile Version (SMS/Twitter/X)
  - 5 Actionable CTA Suggestions
  - 5 Optimized Social Hashtags
  - 5 Target SEO Keywords
- **Interactive Style Rewriter & Tone Transformer**: Paste any text and apply style adjustments like *Luxury*, *Professional*, *Friendly*, *Humanize*, *Persuasive*, *Shorten*, *Expand*, or *Improve Grammar*.
- **Asset Quality Analytics**: Advanced copywriting heuristics that evaluate and score copies (0-100) on *Readability*, *Engagement*, *Persuasiveness*, and *Brand Consistency*, offering actionable feedback.
- **Export Pipelines**: Export copy portfolios instantly to professional **PDF**, styled Word **DOCX**, or **TXT** files.
- **SQLite Campaign Archives**: Locally store, search, filter, download, or clear your history of copywriting generations.

---

## 🛠️ Technology Stack

- **Frontend Interface**: Streamlit (using modern programmatic `st.navigation` layouts)
- **AI Orchestration**: LangChain, LangChain OpenAI
- **Large Language Models**: NVIDIA NIM API (Llama 3.3 70B, Llama 3.1 405B, Mixtral 8x7B, Nemotron 70B)
- **Data Store**: SQLite
- **Exporter Pipelines**: ReportLab (PDF), python-docx (DOCX)
- **Visuals**: Plotly Express (Dashboard analytics)

---

## 📁 Project Structure

```
marketing_ai/
├── app.py                      # Application entrypoint & page routing
├── .env                        # Local environment credentials
├── requirements.txt            # Package dependencies
├── README.md                   # Setup and usage guidelines
│
├── pages/
│   ├── dashboard.py            # Usage statistics & campaign visualizations
│   ├── generator.py            # Primary Multi-Output Copy Generator
│   ├── rewriter.py             # Content style rewriter & tone transformer
│   ├── history.py              # Archive manager with downloads & deletion
│   ├── settings.py             # API connections & parameter configurations
│   └── about.py                # Tech stack overview & platform details
│
├── core/
│   ├── llm.py                  # LangChain ChatOpenAI NIM wrapper
│   ├── prompts.py              # Prompt library & default templates
│   ├── database.py             # SQLite helper and analytics queries
│   └── analyzer.py             # Heuristics copywriting scoring engine
│
├── exports/
│   ├── pdf_export.py           # ReportLab PDF generator
│   └── docx_export.py          # python-docx DOCX generator
│
└── assets/
    └── custom.css              # Glassmorphic dark styling
```

---

## 🚀 Installation & Local Run

### Prerequisites
- Python 3.11+
- An active NVIDIA Developer Account (obtainable for free at [build.nvidia.com](https://build.nvidia.com))

### 1. Clone & Set Up Directory
Navigate to the root project folder:
```bash
pip install -r requirements.txt
```

### 2. Configure Environment variables
Create or open the `.env` file at the root level and add your API key:
```env
NVIDIA_API_KEY=your_nvidia_api_key_here
```
*Note: If the `.env` key is empty, the application will prompt you to enter and verify it directly inside the Settings tab of the UI.*

### 3. Run the Application
Start the Streamlit development server:
```bash
streamlit run app.py
```

---

## ⚙️ NVIDIA NIM API Configurations

We use NVIDIA's OpenAI-compatible NIM endpoint to execute models. The wrapper is configured via:
```python
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(
    model="meta/llama-3.3-70b-instruct",
    openai_api_key=os.getenv("NVIDIA_API_KEY"),
    openai_api_base="https://integrate.api.nvidia.com/v1"
)
```

### Available Models:
1. **Llama-3.3 70B Instruct** (Default - Best balance of creativity & speed)
2. **Llama-3.1 405B Instruct** (High-quality corporate strategy)
3. **Mixtral 8x7B Instruct** (Fast social and ad campaigns)
4. **Llama-3.1 Nemotron 70B Instruct** (Advanced conversational tone)
