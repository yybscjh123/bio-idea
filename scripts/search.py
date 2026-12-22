#!/usr/bin/env python3
"""Public literature and GEO discovery. Python >=3.9, standard library only."""
import argparse
import concurrent.futures as cf
import csv
import datetime as dt
import html
import json
import os
from pathlib import Path
import re
import sys
import threading
import time
import urllib.error as err
import urllib.parse as url
import urllib.request as http
import xml.etree.ElementTree as ET

NCBI = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'
EPMC = 'https://www.ebi.ac.uk/europepmc/webservices/rest/'
OA = 'https://api.openalex.org/works'
SEM = 'https://api.semanticscholar.org/graph/v1/paper/search'
BIO = 'https://api.biorxiv.org/details/biorxiv/'
CR = 'https://api.crossref.org/works'
ARX = 'https://export.arxiv.org/api/query'
LOCK = threading.Lock()
NEXT = {}


def clean(value):
    return ' '.join(html.unescape(re.sub(r'</?[a-zA-Z][^>]*>', ' ', str(value or ''))).split())


def normdoi(value):
    return re.sub(r'^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)', '', clean(value).lower())


def text(node, path):
    item = node.find(path)
    return clean(''.join(item.itertext())) if item is not None else ''


def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding='utf8')


def pace(host):
    delay = {'eutils.ncbi.nlm.nih.gov': .4, 'export.arxiv.org': 3.2,
             'api.semanticscholar.org': 1.1, 'api.biorxiv.org': .35}.get(host, .15)
    with LOCK:
        start = max(time.monotonic(), NEXT.get(host, 0))
        NEXT[host] = start + delay
    time.sleep(max(0, start-time.monotonic()))


class Job:
    def __init__(self, name, args):
        self.name, self.args = name, args
        self.q, self.n = args.query, args.limit
        self.terms = [self.q]+args.and_term
        self.phrases = ['"'+t+'"' for t in self.terms]
        self.phrase = ' AND '.join(self.phrases)
        self.calls, self.rows, self.warnings = [], [], []
        self.total = None

    def get(self, base, params=None, xml=False, retry=1):
        host = url.urlsplit(base).hostname
        uri = base + ('?' + url.urlencode(params) if params else '')
        headers = {'User-Agent': 'bio-idea/1.1 (research metadata)'}
        s2_key = os.getenv('S2_API_KEY') or os.getenv('SEMANTIC_SCHOLAR_API_KEY')
        if host == 'api.semanticscholar.org' and s2_key:
            headers['x-api-key'] = s2_key
        if host == 'api.openalex.org' and os.getenv('OPENALEX_API_KEY'):
            headers['Authorization'] = 'Bearer ' + os.environ['OPENALEX_API_KEY']
        for attempt in range(retry+1):
            pace(host)
            log = {'url': uri, 'utc': dt.datetime.now(dt.timezone.utc).isoformat()}
            self.calls.append(log)
            try:
                with http.urlopen(http.Request(uri, headers=headers), timeout=self.args.timeout) as res:
                    log['http'] = res.status
                    raw = res.read()
                if self.args.raw and not (host == 'api.openalex.org' and os.getenv('OPENALEX_API_KEY')):
                    f = self.args.out/'raw'/('%s-%02d.%s' % (self.name, len(self.calls), 'xml' if xml else 'json'))
                    f.write_bytes(raw)
                    log['raw'] = str(f.relative_to(self.args.out))
                return ET.fromstring(raw) if xml else json.loads(raw)
            except err.HTTPError as exc:
                log['http'] = exc.code
                delay = exc.headers.get('Retry-After', '2')
                if exc.code not in (429, 500, 502, 503, 504) or not delay.isdigit() or int(delay)>10 or attempt == retry:
                    raise RuntimeError('HTTP %s from %s' % (exc.code, host)) from None
                time.sleep(max(8 if host == 'api.semanticscholar.org' else 2, int(delay)))
            except (err.URLError, TimeoutError, ConnectionError) as exc:
                log['failure'] = type(exc).__name__
                if attempt == retry:
                    raise RuntimeError(type(exc).__name__+' from '+host) from None
                time.sleep(1)

    def add(self, title, link, year='', doi='', abstract='', authors='', venue='',
            kind='publication', **fields):
        if not clean(title) or not link:
            self.warnings.append('Skipped incomplete record without title or URL')
            return
        self.rows.append(dict(source=self.name, rank=len(self.rows)+1, kind=kind,
                              title=clean(title), url=link, year=str(year or '')[:4],
                              doi=normdoi(doi), abstract=clean(abstract),
                              authors=clean(authors), venue=clean(venue), **fields))

    def ncbi(self, db, term):
        d = self.get(NCBI+'esearch.fcgi', dict(db=db, term=term, retmax=self.n,
                     retmode='json', **({'sort':'relevance'} if db=='pubmed' else {})))['esearchresult']
        if d.get('errorlist',{}).get('phrasesnotfound') and int(d['count'])>0:
            self.warnings.append('NCBI omitted a phrase. Verify query translation')
        if d.get('ERROR') or d.get('error'):
            raise ValueError('NCBI query error')
        self.total = int(d['count'])
        return ','.join(d['idlist'])

    def pubmed(self):
        ids = self.ncbi('pubmed', ' AND '.join(t+'[Title/Abstract]' for t in self.phrases))
        if not ids:
            return
        root = self.get(NCBI+'efetch.fcgi', dict(db='pubmed', id=ids, retmode='xml'), True)
        for rec in root.findall('PubmedArticle'):
            a = rec.find('MedlineCitation/Article')
            pmid = text(rec, 'MedlineCitation/PMID')
            types = [x.text for x in a.findall('PublicationTypeList/PublicationType')]
            self.add(text(a,'ArticleTitle'), 'https://pubmed.ncbi.nlm.nih.gov/'+pmid+'/',
                     text(a,'Journal/JournalIssue/PubDate/Year') or text(a,'ArticleDate/Year') or text(a,'Journal/JournalIssue/PubDate/MedlineDate'),
                     text(rec,'.//ArticleId[@IdType="doi"]'),
                     ' '.join(''.join(x.itertext()) for x in a.findall('Abstract/AbstractText')),
                     '; '.join(text(x,'CollectiveName') or (text(x,'ForeName')+' '+text(x,'LastName')) for x in a.findall('AuthorList/Author')),
                     text(a,'Journal/Title'), 'preprint' if 'Preprint' in types else 'publication',
                     pmid=pmid, pmcid=text(rec,'.//ArticleId[@IdType="pmc"]'), types=types)
        if len(self.rows)<len(ids.split(',')):
            self.warnings.append('Not all PubMed IDs returned article records')

    def geo(self):
        term = self.q.upper()+'[ACCN]' if re.fullmatch(r'GSE\d+',self.q,re.I) else self.phrase
        ids = self.ncbi('gds', term+' AND gse[ETYP]')
        if not ids:
            return
        d = self.get(NCBI+'esummary.fcgi',dict(db='gds',id=ids,retmode='json'))['result']
        for uid in d['uids']:
            r = d[uid]
            acc = r['accession']
            if not re.fullmatch('GSE[0-9]+',acc):
                self.warnings.append('Unexpected GDS type')
                continue
            self.add(r['title'],'https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc='+acc,
                     r.get('pdat'), abstract=r.get('summary'), kind='dataset', accession=acc,
                     organism=r.get('taxon'), sample_records=r.get('n_samples'),
                     platform=r.get('gpl'), files=r.get('suppfile'), pubmed_ids=r.get('pubmedids'),
                     bioproject=r.get('bioproject'), samples=r.get('samples',[]))

    def epmc_records(self, bio=False):
        q = ('SRC:PPR AND PUBLISHER:"bioRxiv" AND ' if bio else '')+' AND '.join('TITLE_ABS:'+t for t in self.phrases)
        d = self.get(EPMC+'search',dict(query=q,format='json',resultType='core',pageSize=self.n))
        self.total = int(d['hitCount'])
        return d['resultList']['result']

    def europepmc(self):
        for r in self.epmc_records():
            src = r['source']
            self.add(r['title'],'https://europepmc.org/article/'+src+'/'+r['id'],r.get('pubYear'),
                     r.get('doi'),r.get('abstractText'),r.get('authorString'),
                     (r.get('journalInfo') or {}).get('journal',{}).get('title'),
                     'preprint' if src=='PPR' else 'publication', pmid=r.get('pmid'),
                     pmcid=r.get('pmcid'), open_access=r.get('isOpenAccess'),epmc_source=src,
                     types=(r.get('pubTypeList') or {}).get('pubType',[]))

    def biorxiv(self):
        records = self.epmc_records(True)
        for rec in records:
            doi = normdoi(rec.get('doi'))
            if not re.fullmatch(r'10\.\d+/[a-z0-9._-]+',doi):
                self.warnings.append('No valid preprint DOI')
                continue
            try:
                versions = self.get(BIO+doi)['collection']
                r = max((v for v in versions if normdoi(v['doi'])==doi and
                         v.get('server','biorxiv').lower()=='biorxiv'),key=lambda x:int(x['version']))
                self.add(r['title'],'https://doi.org/'+doi,r['date'],doi,r.get('abstract'),
                         r.get('authors'),'bioRxiv','preprint',version=r['version'],date=r['date'],
                         published_doi=normdoi(r.get('published')) if str(r.get('published')).startswith('10.') else '',
                         verified_by='api.biorxiv.org')
            except (ValueError,RuntimeError,KeyError) as exc:
                self.warnings.append(doi+' unverified: '+str(exc))
                if '429' in str(exc) or 'Timeout' in str(exc) or len(self.warnings)>=3:
                    break

    def openalex(self):
        d = self.get(OA,{'search':self.phrase,'per_page':self.n})
        self.total = d['meta']['count']
        for r in d['results']:
            words = sorted((pos,w) for w,positions in (r.get('abstract_inverted_index') or {}).items() for pos in positions)
            loc = r.get('primary_location') or {}
            src = loc.get('source') or {}
            self.add(r.get('title'),r.get('doi') or r['id'],r.get('publication_year'),r.get('doi'),
                     ' '.join(w for _,w in words),
                     '; '.join(a['author'].get('display_name') or '' for a in r['authorships']),
                     src.get('display_name'), 'preprint' if r.get('type')=='preprint' else 'publication',
                     citations=r.get('cited_by_count'), work_id=r['id'],work_type=r.get('type'),
                     retracted=r.get('is_retracted'), oa_url=(r.get('open_access') or {}).get('oa_url'),
                     references=r.get('referenced_works',[]))

    def semanticscholar(self):
        fields = 'title,abstract,year,externalIds,url,authors,citationCount,openAccessPdf,publicationTypes,venue'
        # Bulk search uses its own query grammar and a fixed page of up to 1,000.
        try:
            d = self.get(SEM+'/bulk',dict(query=' + '.join(self.phrases),fields=fields,sort='citationCount:desc'))
        except RuntimeError as exc:
            self.warnings.append(str(exc)+'; switched to relevance search')
            time.sleep(4)
            d = self.get(SEM,dict(query=" ".join(self.terms),fields=fields,limit=self.n),retry=0)
        self.total = d['total']
        for r in (d.get('data') or [])[:self.n]:
            ids = r.get('externalIds') or {}
            self.add(r['title'],r.get('url') or 'https://www.semanticscholar.org/paper/'+r['paperId'],
                     r.get('year'),ids.get('DOI'),r.get('abstract'),
                     '; '.join(a['name'] for a in r.get('authors',[])),r.get('venue'),
                     'preprint' if ids.get('ArXiv') and not ids.get('DOI') else 'publication',
                     pmid=ids.get('PubMed'), arxiv_id=ids.get('ArXiv'), citations=r.get('citationCount'),
                     oa_url=(r.get('openAccessPdf') or {}).get('url'),types=r.get('publicationTypes'))

    def crossref(self):
        d = self.get(CR,{'query.bibliographic':' '.join(self.terms),'rows':self.n,'filter':'type:journal-article'})['message']
        self.total = d['total-results']
        for r in d['items']:
            when = (r.get('published') or r.get('issued') or {}).get('date-parts',[[None]])[0]
            self.add((r.get('title') or [''])[0],r.get('URL'),when[0] if when else '',r['DOI'],
                     r.get('abstract'),'; '.join(a.get('name') or (a.get('given','')+' '+a.get('family','')) for a in r.get('author',[])),
                     (r.get('container-title') or [''])[0],
                     'preprint' if r.get('subtype')=='preprint' else 'publication',
                     work_type=r.get('type'),citations=r.get('is-referenced-by-count'))

    def arxiv(self):
        d = self.get(ARX,dict(search_query=' AND '.join('all:'+t for t in self.phrases),start=0,max_results=self.n),True)
        for e in d.findall('{*}entry'):
            identifier = text(e,'{*}id')
            if '/api/errors' in identifier or text(e,'{*}title')=='Error':
                raise ValueError(text(e,'{*}summary'))
            self.add(text(e,'{*}title'),identifier.replace('http://','https://'),text(e,'{*}published'),
                     '',text(e,'{*}summary'),'; '.join(text(a,'{*}name') for a in e.findall('{*}author')),
                     'arXiv','preprint',arxiv_id=identifier.split('/abs/')[-1],
                     published_doi=normdoi(text(e,'{*}doi')),updated=text(e,'{*}updated'))
        self.total = int(text(d,'{*}totalResults'))

    def run(self):
        try:
            getattr(self,self.name)()
            if self.name=='geo' and re.fullmatch('GSE[0-9]+',self.q,re.I):
                if any(r['accession']!=self.q.upper() for r in self.rows):
                    self.rows = [r for r in self.rows if r['accession']==self.q.upper()]
                    self.warnings.append('Excluded records with different accessions')
            if self.total and not self.rows:
                raise ValueError('Matches reported but no usable records returned')
            state = 'partial' if self.warnings else ('ok' if self.rows else 'empty')
        except Exception as exc:
            state = 'partial' if self.rows else 'error'
            self.warnings.append(type(exc).__name__+': '+str(exc)[:200])
        return dict(status=state, hits=self.total, retrieved=len(self.rows),
                    warnings=self.warnings, requests=self.calls)


SOURCES = ('pubmed','europepmc','openalex','semanticscholar','crossref','biorxiv','arxiv','geo')


def merge(rows):
    # Exact identifiers only. Retain all source records; never sum citation counts.
    groups = []
    for r in rows:
        kind = r['kind']
        keys = {(kind,k,str(r[k]).lower()) for k in ('doi','pmid','pmcid','accession') if r.get(k)}
        if kind == 'preprint' and r.get('arxiv_id'):
            keys.add((kind,'arxiv',re.sub(r'v\d+$','',r['arxiv_id'])))
        if not keys:
            keys.add((kind,'url',r['url']))
        matches = [g for g in groups if keys & g[0]]
        if not matches:
            groups.append((keys,[r]))
            continue
        target = matches[0]
        target[0].update(keys)
        target[1].append(r)
        for other in matches[1:]:
            target[0].update(other[0])
            target[1].extend(other[1])
            groups.remove(other)
    result = []
    for keys, records in groups:
        out = dict(kind=records[0]['kind'],sources=list(dict.fromkeys(r['source'] for r in records)))
        for k in ('title','year','authors','venue','url','doi','pmid','pmcid','accession','sample_records','organism','published_doi','version','oa_url'):
            out[k] = next((r[k] for r in records if r.get(k)), '')
        best = max(records,key=lambda r:len(r['abstract']))
        out.update(abstract=best['abstract'],abstract_source=best['source'] if best['abstract'] else '',
                   citations={r['source']:r['citations'] for r in records if r.get('citations') is not None},
                   review_flags=[],records=records)
        for k in ('doi','pmid','pmcid'):
            if len({v for _,typ,v in keys if typ==k})>1:
                out['review_flags'].append('conflicting '+k)
        if out['year'].isdigit() and int(out['year'])>dt.date.today().year:
            out['review_flags'].append('future issue year')
        if any(r.get('retracted') or 'retracted publication' in str(r.get('types')).lower() for r in records):
            out['review_flags'].append('check retraction')
        result.append(out)
    by_title = {}
    for row in result:
        by_title.setdefault(re.sub(r'\W+','',row['title'].lower()),[]).append(row)
    for group in by_title.values():
        if len(group)>1:
            for row in group:
                row['review_flags'].append('same title; check versions')
    return result


def csv_value(v):
    if isinstance(v,list):
        v = ' | '.join(v)
    if isinstance(v,dict):
        v = json.dumps(v,ensure_ascii=False)
    return "'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('query',help='Public topic as a short English phrase or GEO GSE accession')
    cli.add_argument('--and-term',action='append',default=[],help='Additional phrase, repeatable')
    cli.add_argument('--sources',default='all',help='all or comma-separated names: '+','.join(SOURCES))
    cli.add_argument('--limit',type=int,default=5,help='Per source, 1 to 50')
    cli.add_argument('--timeout',type=int,default=24)
    cli.add_argument('--out',required=True,type=Path,help='Fresh results directory')
    cli.add_argument('--raw',action='store_true',help='Keep raw API responses for audit')
    a = cli.parse_args()
    a.query = a.query.strip()
    a.and_term = [t.strip() for t in a.and_term]
    if any(not t or len(t)>250 or any(c in t for c in '"\n\r') for t in [a.query]+a.and_term):
        cli.error('Use a plain phrase without double quotes, up to 250 characters')
    if not 1<=a.limit<=50 or not 1<=a.timeout<=120:
        cli.error('Expected limit 1..50 and timeout 1..120')
    if re.fullmatch('GSE[0-9]+',a.query,re.I) and a.and_term:
        cli.error('Look up GSE accessions separately')
    names = [x.strip().lower() for x in a.sources.split(',')]
    if names==['all']:
        names = ['geo'] if re.fullmatch('GSE[0-9]+',a.query,re.I) else list(SOURCES)
    if set(names)-set(SOURCES) or len(names)!=len(set(names)):
        cli.error('Unknown or duplicated source. Choose '+','.join(SOURCES))
    try:
        a.out.mkdir(parents=True,exist_ok=False)
    except FileExistsError:
        cli.error('Output exists. Choose a fresh directory')
    if a.raw:
        (a.out/'raw').mkdir()
    jobs = [Job(n,a) for n in names]
    log = dict(query=a.query,and_terms=a.and_term,limit_per_source=a.limit,utc=dt.datetime.now(dt.timezone.utc).isoformat(),
               sources={},scope='Bounded first pages, source-specific ranking. Counts are not additive.')
    with cf.ThreadPoolExecutor(max_workers=8) as pool:
        tasks = {pool.submit(j.run):j for j in jobs}
        for t in cf.as_completed(tasks):
            j = tasks[t]
            info = log['sources'][j.name] = t.result()
            print(j.name, info['status'],info['retrieved'],info['warnings'][:2],flush=True)
            save(a.out/'run.json',log)
    rows = [r for j in jobs for r in j.rows]
    combined = merge(rows)
    log.update(retrieved=len(rows),unique=len(combined),
               datasets=sum(x['kind']=='dataset' for x in combined),
               preprints=sum(x['kind']=='preprint' for x in combined))
    save(a.out/'results.json',combined)
    save(a.out/'run.json',log)
    cols = 'kind sources title year doi pmid pmcid accession url venue authors citations organism sample_records version published_doi oa_url review_flags abstract_source abstract'.split()
    with open(a.out/'results.csv','w',encoding='utf-8-sig',newline='') as f:
        writer = csv.writer(f)
        writer.writerow(cols)
        for row in combined:
            writer.writerow([csv_value(row[k]) for k in cols])
    print('Retrieved',len(rows),'unique',len(combined),'in',a.out)
    return 2 if any(s['status'] in ('error','partial') for s in log['sources'].values()) else 0


if __name__ == '__main__':
    sys.exit(main())
