#!/usr/bin/env python3
import csv, json, re, time, argparse
from pathlib import Path
from urllib.request import Request, urlopen
from html import unescape

ROOT=Path(__file__).parent
DATA=ROOT/"data"

def fetch(url, timeout=15):
    try:
        req=Request(url, headers={"User-Agent":"Mozilla/5.0 AIProductOpsResearch/1.0"})
        raw=urlopen(req,timeout=timeout).read().decode("utf-8","ignore")
        text=re.sub(r"<script.*?</script>|<style.*?</style>"," ",raw,flags=re.I|re.S)
        text=re.sub(r"<[^>]+>"," ",text)
        return re.sub(r"\s+"," ",unescape(text)).lower()
    except Exception as e:
        return ""

def signals(text):
    return {
      "oauth": bool(re.search(r"oauth",text)),
      "token": bool(re.search(r"api token|access token|personal access token|bearer",text)),
      "api_key": bool(re.search(r"api key",text)),
      "rest": bool(re.search(r"rest api|restful api|api reference",text)),
      "graphql": "graphql" in text,
      "mcp": bool(re.search(r"\bmcp\b|model context protocol",text)),
      "gate": bool(re.search(r"contact sales|contact your account|admin approval|app review|developer token|enterprise",text))
    }

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--delay",type=float,default=.15)
    args=p.parse_args()
    rows=list(csv.DictReader((DATA/"apps_research.csv").open(encoding="utf-8")))
    results=[]; review=[]
    for row in rows:
        text=fetch(row["evidence_url"])
        s=signals(text) if text else {}
        conflicts=[]
        if not text: conflicts.append("Evidence URL could not be fetched.")
        if "OAuth" in row["auth"] and not s.get("oauth",False): conflicts.append("OAuth claim not visible on cited page.")
        if ("API key" in row["auth"] or "api key" in row["auth"].lower()) and not s.get("api_key",False): conflicts.append("API-key claim needs manual check.")
        if row["access"].startswith("Gated") and not s.get("gate",False): conflicts.append("Gated path needs manual credential-path check.")
        if "MCP" in row["mcp"] and not s.get("mcp",False): conflicts.append("MCP claim needs a dedicated MCP source.")
        result={**row,"signals":s,"conflicts":conflicts,"fetch_ok":bool(text)}
        results.append(result)
        if conflicts: review.append(result)
        time.sleep(args.delay)
    (DATA/"research_run.json").write_text(json.dumps(results,indent=2),encoding="utf-8")
    with (DATA/"review_queue.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f); w.writerow(["app","evidence_url","conflicts"])
        for r in review: w.writerow([r["app"],r["evidence_url"]," | ".join(r["conflicts"])])
    print(f"Checked {len(results)} apps; {len(review)} need human review.")

if __name__=="__main__": main()
