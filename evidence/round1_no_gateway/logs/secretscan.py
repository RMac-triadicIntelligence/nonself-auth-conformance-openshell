#!/usr/bin/env python3
"""Secret scanner: walks files, nested zips, .gz, tar. Prints only path, rule, line, sha256 of match. Never the secret."""
import sys, os, re, zipfile, gzip, tarfile, io, hashlib, json
RULES = {
 'private_key': re.compile(rb'-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP |ENCRYPTED )?PRIVATE KEY'),
 'aws_akid': re.compile(rb'\b(?:AKIA|ASIA)[0-9A-Z]{16}\b'),
 'github_token': re.compile(rb'\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})'),
 'openai_key': re.compile(rb'\bsk-(?:proj-|ant-)?[A-Za-z0-9_\-]{20,}'),
 'nvidia_key': re.compile(rb'\bnvapi-[A-Za-z0-9_\-]{20,}'),
 'google_key': re.compile(rb'\bAIza[0-9A-Za-z_\-]{35}'),
 'slack_token': re.compile(rb'\bxox[abprs]-[A-Za-z0-9\-]{10,}'),
 'jwt': re.compile(rb'\beyJ[A-Za-z0-9_\-]{10,}\.eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}'),
 'url_creds': re.compile(rb'[a-z][a-z0-9+.\-]*://[^\s:/@"\']+:[^\s/@"\']{3,}@'),
 'assign_secret': re.compile(rb'(?i)\b(password|passwd|pwd|secret|api[_-]?key|access[_-]?token|auth[_-]?token|salt|private[_-]?key|client[_-]?secret)\b\s*[:=]\s*["\']([^"\'\s]{6,})["\']'),
 'username_assign': re.compile(rb'(?i)\b(username|user_name|login)\b\s*[:=]\s*["\']([^"\'\s]{3,})["\']'),
 'hex_seed_64': re.compile(rb'(?i)\b(seed|sk|secret|priv\w*)\b\W{1,6}[0-9a-f]{64}\b'),
}
hits=[]
def scan_bytes(name, data):
    if data[:2]==b'PK':
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                for i in z.infolist():
                    if not i.is_dir(): scan_bytes(name+'!'+i.filename, z.read(i))
            return
        except Exception: pass
    if data[:2]==b'\x1f\x8b':
        try:
            d=gzip.decompress(data)
            try:
                with tarfile.open(fileobj=io.BytesIO(d)) as t:
                    for m in t.getmembers():
                        if m.isfile(): scan_bytes(name+'!'+m.name, t.extractfile(m).read())
                return
            except Exception: scan_bytes(name+'!gunzip', d); return
        except Exception: pass
    for ln, line in enumerate(data.split(b'\n'),1):
        for r,rx in RULES.items():
            for m in rx.finditer(line):
                val = m.group(m.lastindex) if m.lastindex and m.lastindex>=2 else m.group(0)
                hits.append({'file':name,'line':ln,'rule':r,'sha256':hashlib.sha256(val).hexdigest(),'len':len(val)})
roots=sys.argv[1:]; excl={'secretscan.py','SECRETSCAN.json','SECRETSCAN.log'}
nfiles=0
for root in roots:
    if os.path.isfile(root):
        nfiles+=1; scan_bytes(root, open(root,'rb').read()); continue
    for dp,dn,fn in os.walk(root):
        if '.git' in dn: dn.remove('.git')
        for f in fn:
            if f in excl: continue
            p=os.path.join(dp,f); nfiles+=1; scan_bytes(p, open(p,'rb').read())
print(json.dumps({'files_scanned':nfiles,'hits':hits},indent=1))
