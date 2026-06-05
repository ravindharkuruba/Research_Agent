import requests
from bs4 import BeautifulSoup
from tavily import TavilyClient
from openai import OpenAI
from fpdf import FPDF
from datetime import datetime

TAVILY_API_KEY = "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"
MODEL_NAME = "llama3.2:latest"

client = OpenAI(
    base_url="http://localhost:7139/ollama/v1",
    api_key="sk-084d44d420b4495884fb4d888d1e5acf"
)
MODEL_NAME = "llama3.2:latest"
tavily = TavilyClient(api_key=TAVILY_API_KEY)

# Test connection
def test_connection():
    print("🔌 Testing connection...")
    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": "Say hello"}],
            max_tokens=10
        )
        print("✅ Connected successfully!")
        return True
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return False

# Search web
def search_web(topic):
    print(f"\n🔍 Searching web for: {topic}")
    results = tavily.search(
        query=topic,
        search_depth="advanced",
        max_results=5
    )
    print(f"✅ Found {len(results['results'])} sources!")
    return results['results']

# Scrape website
def scrape_website(url):
    try:
        print(f"🌐 Scraping: {url}")
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.content, "html.parser")
        for tag in soup(["script", "style", "nav", "footer"]):
            tag.decompose()
        text = soup.get_text(separator="\n")
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        content = "\n".join(lines[:200])
        print(f"✅ Scraped {len(content)} characters!")
        return content
    except Exception as e:
        print(f"❌ Failed: {e}")
        return ""

# Summarize source
def summarize_source(content, topic):
    print(f"📝 Summarizing source...")
    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "system",
                    "content": "You are a research assistant. Summarize content focusing on the topic. Be concise and factual."
                },
                {
                    "role": "user",
                    "content": f"Topic: {topic}\n\nContent:\n{content[:2000]}\n\nSummarize:"
                }
            ]
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"❌ Summarize failed: {e}")
        return ""

# Synthesize all sources
def synthesize_research(summaries, topic):
    print(f"\n🧠 Synthesizing all sources...")
    combined = "\n\n".join([f"Source {i+1}:\n{s}" for i, s in enumerate(summaries)])
    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "system",
                    "content": """You are an expert research analyst.
                    Create a comprehensive report with:
                    1. Executive Summary
                    2. Key Findings
                    3. Detailed Analysis
                    4. Current Trends
                    5. Challenges
                    6. Future Outlook
                    7. Conclusion"""
                },
                {
                    "role": "user",
                    "content": f"Topic: {topic}\n\nSources:\n{combined}\n\nGenerate detailed report:"
                }
            ]
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"❌ Synthesis failed: {e}")
        return ""

# Generate PDF
def generate_pdf(topic, report, sources):
    print(f"\n📄 Generating PDF report...")
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 20)
    pdf.cell(0, 15, "RESEARCH REPORT", ln=True, align="C")
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, f"Topic: {topic}", ln=True, align="C")
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 8, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", ln=True, align="C")
    pdf.ln(10)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(5)
    pdf.set_font("Helvetica", "", 11)
    clean_report = report.encode('latin-1', 'replace').decode('latin-1')
    pdf.multi_cell(0, 7, clean_report)
    pdf.ln(10)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(5)
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 10, "Sources & References:", ln=True)
    pdf.set_font("Helvetica", "", 10)
    for i, source in enumerate(sources):
        url = source.get('url', 'N/A')
        title = source.get('title', 'N/A')
        clean_title = title.encode('latin-1', 'replace').decode('latin-1')
        pdf.multi_cell(0, 6, f"{i+1}. {clean_title}\n   {url}")
        pdf.ln(2)
    filename = f"report_{topic[:20].replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf"
    pdf.output(filename)
    print(f"✅ PDF saved as: {filename}")
    return filename

# Main agent
def run_agent(topic):
    print("\n" + "="*50)
    print("   AUTONOMOUS RESEARCH AGENT")
    print("="*50)
    print(f"📌 Topic: {topic}")

    if not test_connection():
        print("❌ Please make sure Open WebUI is running!")
        return

    sources = search_web(topic)
    summaries = []
    for source in sources:
        url = source.get('url', '')
        content = scrape_website(url)
        if content:
            summary = summarize_source(content, topic)
            if summary:
                summaries.append(summary)

    if not summaries:
        print("❌ No summaries generated!")
        return

    final_report = synthesize_research(summaries, topic)
    print("\n" + "="*50)
    print("FINAL REPORT:")
    print("="*50)
    print(final_report)
    pdf_file = generate_pdf(topic, final_report, sources)
    print("\n" + "="*50)
    print(f"✅ RESEARCH COMPLETE!")
    print(f"📄 PDF: {pdf_file}")
    print("="*50)

if __name__ == "__main__":
    print("\n🤖 AUTONOMOUS RESEARCH AGENT")
    print("--------------------------------")
    topic = input("Enter research topic: ")
    run_agent(topic)
