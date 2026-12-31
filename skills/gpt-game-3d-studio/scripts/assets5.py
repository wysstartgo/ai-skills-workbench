"""Offline asset ledger. Only the host can submit or reconcile Tripo MCP calls."""
import argparse
import hashlib
import json
import sqlite3
import struct
import sys
import uuid
from pathlib import Path
from inspect_glb import inspect

ROLES = ('boat', 'fighter', 'opponent', 'mill')
DB = 'assets5.sqlite3'
ACTIVE = ('reserved', 'submitted')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def natural(n):
    require(type(n) is int and n >= 0, 'Expected nonnegative integer credits or counts')
    return n


def validate(root, item):
    role = item.get('role')
    require(role in ROLES, 'Unknown asset role')
    file = item.get('file')
    require(isinstance(file, str) and file, 'Missing asset file for '+role)
    path = (root/file).resolve()
    require(root in path.parents and path.is_file() and path.suffix.lower() == '.glb',
            'Expected an existing in-project GLB: '+file)
    data = path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    require(item.get('sha256', digest) == digest, 'Asset changed: '+file)
    try:
        # A GLB with JSON metadata but no embedded binary geometry is not ready.
        offset = 20 + struct.unpack_from('<I', data, 12)[0]
        size, kind = struct.unpack_from('<I4s', data, offset)
        require(kind == b'BIN\0' and size and size % 4 == 0 and offset+8+size <= len(data),
                'Missing or truncated BIN chunk')
        info = inspect(path)
    except (struct.error, IndexError, KeyError, TypeError, AttributeError, ValueError) as err:
        raise ValueError('Broken GLB '+file+': '+str(err)) from err
    faces = info['mesh_triangles_before_instancing']
    require(info['meshes'] and 0 < faces <= natural(item.get('faces', 300000)),
            f'{file}: {faces} faces outside budget')
    require(not info['external_resources'], file+': external resources must be embedded')
    if item.get('animated'):
        require(any(info['joints_per_skin']) and any(x['channels'] for x in info['clips']),
                file+': missing skeleton or embedded animation')
    return path, dict(file=path.relative_to(root).as_posix(), sha256=digest, triangles=faces,
                      extensions=info['required_extensions'], clips=[x['name'] for x in info['clips']])


def load(db):
    return {k: json.loads(v) for k,v in db.execute('SELECT id,data FROM tasks ORDER BY rowid')}


def collect(project: Path, brief: dict):
    """Return unique (role, absolute path) values, failing closed on stale evidence."""
    root = Path(project).resolve()
    entries = brief.get('assets', [])
    require(isinstance(entries, list), 'assets must be a list')
    require(all(isinstance(entry,dict) for entry in entries), 'Invalid asset entry')
    entries = entries.copy()
    if (root/DB).exists():
        db = sqlite3.connect((root/DB).as_uri()+'?mode=ro', uri=True)
        try:
            tasks = load(db)
        finally:
            db.close()
        for key,row in tasks.items():
            if row['state']=='accepted':
                entries.append(row)
            elif row.get('role') and not row['optional'] and row['state']!='failed':
                raise ValueError('Required asset not ready: '+key)
        for key,row in tasks.items():
            if row['state']=='failed' and row.get('role') and not row['optional']:
                require(any(e.get('role')==row['role'] for e in entries),
                        'Failed asset needs replacement: '+key)
    result = {}
    for entry in entries:
        path,meta = validate(root, entry)
        role = entry['role']
        require(role not in result, 'Duplicate asset role: '+role)
        result[role] = path
    return list(result.items())


def balance(tasks):
    return sum(t.get('charged',0) for t in tasks.values()), sum(t['cost'] for t in tasks.values()
                                                               if t['state'] in ACTIVE)


def transact(db, root, brief, args):
    budget = brief.get('budget',{})
    cap = natural(budget.get('credits',0))
    concurrency = natural(budget.get('assetConcurrency',1))
    db.execute('BEGIN IMMEDIATE')
    db.execute('CREATE TABLE IF NOT EXISTS tasks(id TEXT PRIMARY KEY, data TEXT NOT NULL)')
    tasks = load(db)
    cmd = args.cmd
    if cmd == 'status':
        spent, held = balance(tasks)
        return dict(tasks=tasks,cap=cap,concurrency=concurrency,spent=spent,reserved=held,
                    available=cap-spent-held)
    key = args.id
    row = tasks.get(key)
    if cmd == 'declare':
        spec = dict(role=args.role, tool=args.tool, intent=args.intent, cost=natural(args.cost),
                    dependencies=args.after, faces=natural(args.faces), animated=args.animated,
                    optional=args.optional)
        require(args.tool.startswith('tripo_') or args.tool=='local', 'Expected MCP tool name or local')
        if args.tool=='local':
            require(args.role and not args.cost, 'Local import needs a role and has zero cost')
        if row:
            require(all(row[k]==v for k,v in spec.items()), 'Task ID already bound to another intent')
            return row
        require(all(k in tasks for k in args.after), 'Declare prerequisites first')
        if args.role:
            require(not any(t.get('role')==args.role and t['state']!='failed' for t in tasks.values()),
                    'Declare a role only on its final output')
        row = dict(**spec, state='planned', idempotency_key='studio5-'+uuid.uuid4().hex)
    else:
        require(row, 'Unknown task')
        state = row['state']
        if cmd in ('reserve','accept'):
            require(all(tasks[k]['state'] in ('completed','accepted') for k in row['dependencies']),
                    'Prerequisite not complete')
        if cmd=='reserve':
            if state in ACTIVE or state in ('completed','accepted'):
                return dict(submit=False,task=row)
            require(state=='planned' and row['tool']!='local', 'Not an external planned task')
            require(args.approved.strip(), 'Record existing authorization before reserving')
            require(sum(t['state'] in ACTIVE for t in tasks.values()) < concurrency, 'Concurrency full')
            require(sum(balance(tasks))+row['cost'] <= cap, 'Insufficient approved credits')
            row.update(state='reserved',approval=args.approved)
        elif cmd=='record':
            require(state in ACTIVE and args.remote.strip(), 'Reserve before recording')
            require(row.get('task_id',args.remote)==args.remote, 'Task ID differs')
            require(not any(t.get('task_id')==args.remote and k!=key for k,t in tasks.items()),
                    'Remote task already recorded')
            row.update(state='submitted',task_id=args.remote)
        elif cmd in ('finish','fail'):
            require(state=='submitted' or (cmd=='fail' and state in ('planned','reserved')),
                    'No open task to reconcile')
            require(state!='planned' or args.charge==0, 'Unsubmitted tasks cannot be billed')
            row.update(state='completed' if cmd=='finish' else 'failed',
                       charged=natural(args.charge),result=args.result)
            if args.charge>row['cost']:
                row['warning']='Actual charge exceeds reservation. Review provider billing.'
        elif cmd=='retire':
            require(row['role'] and state in ('completed','accepted'), 'Only final outputs can retire')
            row.update(state='failed',retired=args.reason)
        elif cmd=='accept':
            require(row['role'] and (state in ('completed','accepted') or
                     (state=='planned' and row['tool']=='local')), 'Not ready for intake')
            _,meta = validate(root,dict(row,file=args.file))
            require(state!='accepted' or row['file']==meta['file'], 'Output already accepted')
            row.update(**meta,state='accepted')
    db.execute('INSERT OR REPLACE INTO tasks VALUES (?,?)',(key,json.dumps(row,ensure_ascii=False)))
    return dict(submit=True,task=row) if cmd=='reserve' else row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project',required=True,type=Path)
    sub = parser.add_subparsers(dest='cmd',required=True)
    sub.add_parser('status')
    def task(cmd):
        p=sub.add_parser(cmd)
        p.add_argument('id')
        return p
    p=task('declare')
    p.add_argument('--role',choices=ROLES)
    p.add_argument('--tool',default='local')
    p.add_argument('--intent',required=True)
    p.add_argument('--cost',type=int,required=True)
    p.add_argument('--after',action='append',default=[])
    p.add_argument('--faces',type=int,default=300000)
    p.add_argument('--animated',action='store_true')
    p.add_argument('--optional',action='store_true')
    task('reserve').add_argument('--approved',required=True)
    task('record').add_argument('remote')
    for cmd in ('finish','fail'):
        p=task(cmd)
        p.add_argument('--charge',type=int,required=True)
        p.add_argument('--result',required=True)
    task('accept').add_argument('file')
    task('retire').add_argument('--reason',required=True)
    args=parser.parse_args()
    root=args.project.resolve()
    brief=json.loads((root/'brief.json').read_text())
    db=sqlite3.connect(root/DB,timeout=10)
    try:
        with db:
            response=transact(db,root,brief,args)
        print(json.dumps(response,ensure_ascii=False,indent=2))
    finally:
        db.close()


if __name__=='__main__':
    try:
        main()
    except (ValueError,OSError,sqlite3.Error,KeyError,AttributeError,TypeError) as err:
        sys.exit(str(err))
