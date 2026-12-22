#!/usr/bin/env python3
"""Verify a DOI, follow its citations or retrieve open XML by PMCID."""
import argparse
import re
import sys
import urllib.parse as url
import xml.etree.ElementTree as ET
from pathlib import Path
from search import CR, OA, EPMC, Job, normdoi, save, text


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('identifier')
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--citing',type=int,default=0,help='Include up to 50 citing papers from OpenAlex')
    a = p.parse_args()
    a.query, a.timeout, a.limit, a.raw = a.identifier.strip(), 25, 1, False
    a.and_term = []
    pmc = re.fullmatch(r'PMC[0-9]+',a.query.upper())
    doi = normdoi(a.query)
    if not pmc and not re.fullmatch(r'10\.\d{4,9}/\S+',doi):
        p.error('Expected a DOI or PMCID')
    if not 0<=a.citing<=50 or (pmc and a.citing):
        p.error('Use --citing 1..50 with a DOI')
    a.out.mkdir(parents=True,exist_ok=False)
    j = Job('lookup',a)
    result = dict(identifier=a.query,requests=j.calls,errors=[])
    try:
        if pmc:
            root = j.get(EPMC+a.query.upper()+'/fullTextXML',xml=True)
            found = [n.text for n in root.findall('.//article-id') if n.get('pub-id-type') in ('pmc','pmcid')]
            if not any('PMC'+str(n).upper().removeprefix('PMC')==a.query.upper() for n in found):
                raise ValueError('Cannot verify XML PMCID')
            body = root.find('body')
            if body is None or not ''.join(body.itertext()).strip():
                raise ValueError('No article body in XML')
            result.update(title=text(root,'.//article-title'),body_chars=len(''.join(body.itertext())))
            ET.ElementTree(root).write(a.out/'article.xml',encoding='utf-8',xml_declaration=True)
            (a.out/'body.txt').write_text('\n\n'.join(''.join(n.itertext()) for n in body.iter() if n.tag in ('title','p')),encoding='utf-8')
        else:
            key = url.quote(doi,safe='/')
            try:
                rec = j.get(CR+'/'+key)['message']
                if normdoi(rec['DOI'])!=doi:
                    raise ValueError('Crossref DOI mismatch')
                result['crossref'] = rec
            except Exception as e:
                result['errors'].append('Crossref: '+str(e))
            rec = j.get(OA+'/https://doi.org/'+key)
            if normdoi(rec['doi'])!=doi:
                raise ValueError('OpenAlex DOI mismatch')
            result['openalex'] = {k:rec.get(k) for k in
                ('id','title','doi','publication_date','cited_by_count','referenced_works','is_retracted','open_access')}
            if a.citing:
                wid = rec['id'].split('/')[-1]
                result['citing'] = j.get(OA,dict(filter='cites:'+wid,per_page=a.citing,
                    select='id,title,doi,publication_year,is_retracted',sort='publication_date:desc'))['results']
    except Exception as e:
        result['errors'].append(str(e)[:200])
    save(a.out/'lookup.json',result)
    print(a.query,a.out,result['errors'] or 'ok')
    return 2 if result['errors'] else 0


if __name__ == '__main__':
    sys.exit(main())
