"""Summarize the ranking comparison from the saved claims at publication."""
import json
from pathlib import Path

page = Path("website/dist/index.html")
html = page.read_text()
claims = {row["id"]: row["text"] for row in json.loads(page.with_name("data.json").read_text())["claims"]}
assert all(value in claims["C1"] for value in ("27,000", "1.219", "0.645"))
start = html.index('          <h2 class="setting">What the paper showed')
end = html.index('\n        </div>', start)
opening = html[start:end]
action = '          <p><a class="action" href="#bench">Inspect a real user\'s ranks</a></p>'
assert opening.count(action) == 1
background = opening.replace(action, "").rstrip()
revised = '''          <p class="opening-result">On 27,000 Amazon Games users, SASRec’s relative NDCG@10 gain over popularity was larger when ranking every item.</p>
          <dl class="ranking-pair" aria-label="Relative gain over popularity">
            <div><dt>Full catalog</dt><dd>+122%</dd></div>
            <div><dt>100 sampled negatives</dt><dd>+65%</dd></div>
          </dl>
          <p>Even with the larger relative gain, SASRec put the test item in the top 10 for only 5.3% of users under full ranking.</p>
          <p><a class="action" href="#bench">Compare saved ranks</a></p>
          <details>
            <summary>Paper results, sampled rerun and uncertainty</summary>
''' + background + '''
          </details>'''
styles = '''<style>
.ranking-pair {display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0.75rem;margin:1rem 0}
.ranking-pair div {padding-block:0.45rem;border-block:1px solid currentColor}
.ranking-pair dt {font-size:0.875rem}
.ranking-pair dd {margin:0.15rem 0 0;font-size:1.25rem;font-weight:700}
</style>'''
assert html.count('</head>') == 1
page.write_text((html[:start] + revised + html[end:]).replace('</head>', styles + '\n</head>', 1))
