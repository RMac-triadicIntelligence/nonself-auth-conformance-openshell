#!/usr/bin/env python3
"""Extract the Reproduction Steps code blocks from issue_body.md and run them as written.
Only <IMAGE>, <DRAFT_ID>, <AGENT_ID> are substituted (and, for the no-step-4 run, the sandbox name).
usage: run_body_steps.py OUTDIR SANDBOX [--skip4]"""
import re, subprocess, sys, os, time, datetime, pathlib
body = pathlib.Path('/workspace/openshell-issue-file-2026-12-07/inputs/issue_body.md').read_text()
outdir = pathlib.Path(sys.argv[1]).resolve(); outdir.mkdir(parents=True, exist_ok=True)
sandbox = sys.argv[2]; skip4 = '--skip4' in sys.argv
IMAGE = 'localhost/nsa-ubuntu-curl:latest'
sec = body.split('## Reproduction Steps')[1].split('## Environment')[0]
blocks = re.findall(r'```(\w*)\n(.*?)```', sec, re.S)
# blocks: [0]=Containerfile, [1]=step0 bash, [2]=step1, [3]=step2, [4]=json, [5]=step3 bash, [6]=step4, [7]=step5
assert [b[0] for b in blocks] == ['', 'bash','bash','bash','json','bash','bash','bash'], [b[0] for b in blocks]
log = open(outdir/'transcript.txt', 'w')
def now():
    u = datetime.datetime.now(datetime.timezone.utc)
    return f"{u:%Y-%m-%d %H:%M:%S.%f}"[:-3] + " UTC | " + subprocess.check_output(['date','+%Y-%m-%d %H:%M:%S.%3N %Z']).decode().strip()
def w(s):
    log.write(s); log.flush(); sys.stdout.write(s); sys.stdout.flush()
def sub(t, d):
    t = t.replace('<IMAGE>', IMAGE)
    for k, v in d.items(): t = t.replace(k, v)
    if sandbox != 'repro-supersede': t = t.replace('repro-supersede', sandbox)
    return t
ids = {}
def run(label, text):
    text = sub(text, ids)
    (outdir/f'{label}.sh').write_text(text)
    w(f"\n##### {label}  [{now()}]\n----- as run (substituted) -----\n{text}----- output -----\n")
    p = subprocess.run(['bash', str(outdir/f'{label}.sh')], cwd=outdir, capture_output=True, text=True)
    w(p.stdout + (('[stderr]\n' + p.stderr) if p.stderr else '') + f"[exit={p.returncode}]  [{now()}]\n")
    return p.stdout + p.stderr
(outdir/'proposal.json').write_text(blocks[4][1])
w(f"run_body_steps: sandbox={sandbox} skip4={skip4} image={IMAGE}\nbody sha256: {subprocess.check_output(['sha256sum', '/workspace/openshell-issue-file-2026-12-07/inputs/issue_body.md']).decode().split()[0]}\n")
run('step0', blocks[1][1])
out = run('step1', blocks[2][1])
m = re.search(r'Chunk:\s+([0-9a-f-]{36})', out)
ids['<DRAFT_ID>'] = m.group(1) if m else 'NO_DRAFT_ID_FOUND'
w(f"\n(draft id read from step 1's pending list: {ids['<DRAFT_ID>']})\n")
run('step2', blocks[3][1])
out = run('step3', blocks[5][1])
m = re.search(r'"accepted_chunk_ids"\s*:\s*\[\s*"([0-9a-f-]{36})"', out)
ids['<AGENT_ID>'] = m.group(1) if m else 'NO_AGENT_ID_FOUND'
w(f"\n(agent id read from step 3's accepted_chunk_ids: {ids['<AGENT_ID>']})\n")
if not skip4: run('step4', blocks[6][1])
else: w("\n##### step4 SKIPPED (no-step-4 run)\n")
run('step5', blocks[7][1])
