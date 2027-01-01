"""Post-mortem brain papers per disease: PubMed hits and a random sample to read.
    python3 -I brain_studies/fetch.py          writes hits.json and sample.json to cache/ (git-ignored)
"""
import json, os, random, re, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__)); CACHE = os.path.join(HERE, "cache"); KEY = os.environ.get("NCBI_API_KEY")
SEED, N, ALL_UP_TO = 249220, 30, 50
PM = '(postmortem[tiab] OR "post-mortem"[tiab] OR "post mortem"[tiab] OR autopsy[tiab] OR autopsies[tiab] OR autopsied[tiab] OR "brain bank"[tiab] OR neuropathological[tiab])'
BRAIN = ('(brain[tiab] OR brains[tiab] OR cortex[tiab] OR cortical[tiab] OR hippocampus[tiab] OR hippocampal[tiab] OR brainstem[tiab] OR hypothalamus[tiab] OR hypothalamic[tiab] OR "spinal cord"[tiab]'
         ' OR ganglia[tiab] OR "substantia nigra"[tiab] OR neuropathological[tiab] OR cerebellum[tiab] OR cerebellar[tiab])')
DISEASES = {
    "ME/CFS": '("chronic fatigue syndrome"[ti] OR "myalgic encephalomyelitis"[ti] OR "ME/CFS"[ti])',
    "Long COVID": '("long covid"[ti] OR "post-acute sequelae"[ti] OR "post-covid"[ti])',
    "Alzheimer's disease": "alzheimer*[ti]", "Parkinson's disease": "parkinson*[ti]", "Multiple sclerosis": '"multiple sclerosis"[ti]',
    "ALS": '("amyotrophic lateral sclerosis"[ti] OR "motor neuron disease"[ti])', "Huntington's disease": "huntington*[ti]",
    "Epilepsy": "epilep*[ti]", "Schizophrenia": "schizophreni*[ti]", "Bipolar disorder": "bipolar[ti]",
    "Depression": "(depression[ti] OR depressive[ti])", "Autism": "autis*[ti]", "Migraine": "migraine*[ti]", "Narcolepsy": "narcolep*[ti]",
    "Fibromyalgia": "fibromyalgia[ti]", "Multiple system atrophy": '"multiple system atrophy"[ti]', "Progressive supranuclear palsy": '"progressive supranuclear palsy"[ti]'}


def call(ep, **k):
    if KEY: k["api_key"] = KEY
    for i in range(6):
        try:
            r = urllib.request.urlopen(f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/{ep}.fcgi", urllib.parse.urlencode({"db": "pubmed", **k}).encode(), timeout=90).read()
            time.sleep(.12 if KEY else .36); return r
        except Exception as e: err = e; time.sleep(2 + 2 * i)
    raise err


def search(term, retmax=0, **k): return json.loads(call("esearch", term=term, retmax=retmax, retmode="json", **k))["esearchresult"]


def sentences(t):      # title + the sentences that hold the post-mortem words
    s = re.split(r"(?<=[.!?])\s+", t); rx = re.compile(r"post-? ?mortem|autops|brain bank|neuropathological|donor", re.I)
    return " … ".join(x for x in s if rx.search(x))


def main():
    os.makedirs(CACHE, exist_ok=True); rng = random.Random(SEED); hits, sample = {}, []
    for name, q in DISEASES.items():
        full = f"{q} AND {PM} AND {BRAIN}"; n = int(search(full)["count"]); pick = []
        for a in range(0, n, 9000) if n <= 9000 else []: pick += search(full, 9000, retstart=a, sort="pub_date")["idlist"]
        assert len(pick) == n, (name, n, len(pick))
        ids = pick if n <= ALL_UP_TO else rng.sample(sorted(pick), N)
        hits[name] = {"papers": int(search(q)["count"]), "hits": n, "read": len(ids)}; print(name, hits[name], flush=True)
        for art in ET.fromstring(call("efetch", id=",".join(ids), retmode="xml")):
            g = lambda p: " ".join("".join(x.itertext()) for x in art.iterfind(p))
            ab = g(".//Abstract/AbstractText")
            sample.append({"disease": name, "pmid": art.findtext(".//PMID"), "year": (g(".//JournalIssue/PubDate") or "")[:4], "title": g(".//ArticleTitle"), "types": [x.text for x in art.iterfind(".//PublicationType")], "abstract": ab, "snippet": sentences(ab)})
    json.dump(hits, open(os.path.join(CACHE, "hits.json"), "w"), indent=1); json.dump(sample, open(os.path.join(CACHE, "sample.json"), "w"), indent=1)


if __name__ == "__main__": main()
