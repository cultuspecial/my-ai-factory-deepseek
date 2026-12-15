import json
import requests
import xml.etree.ElementTree as ET

def crawl_arxiv():
    print("🔍 [Crawler] 正在连接 arXiv API...")
    # 抓取 AI 领域最新 5 篇论文
    url = "https://export.arxiv.org/api/query?search_query=cat:cs.AI&max_results=5&sortBy=submittedDate&sortOrder=descending"
    
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        root = ET.fromstring(response.content)
        namespace = {"atom": "http://www.w3.org/2005/Atom"}
        papers = []
        for entry in root.findall("atom:entry", namespace):
            title = entry.findtext("atom:title", default="", namespaces=namespace)
            summary = entry.findtext("atom:summary", default="", namespaces=namespace)
            link = entry.findtext("atom:id", default="", namespaces=namespace)
            if title.strip() and summary.strip():
                papers.append({
                    "title": " ".join(title.split()),
                    "summary": " ".join(summary.split())[:800],
                    "link": link.strip() or "N/A",
                })

        print(f"✅ [Crawler] 成功抓取 {len(papers)} 篇论文")
        return papers

    except (requests.RequestException, ET.ParseError) as e:
        print(f"⚠️ [Crawler] 抓取失败: {type(e).__name__}: {e}")
        # 降级数据，保证 pipeline 不断
        return [{"title": "API Error Fallback", "summary": "Simulation data.", "link": "https://arxiv.org"}]

if __name__ == "__main__":
    data = crawl_arxiv()
    with open("raw_data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
