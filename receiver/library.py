"""Local recording management. The scanner and dashboard share one lock."""
import hashlib
import json
import re
import threading
from pathlib import Path

from rolling import folder, write_json


def gaps(indices):
    previous = -1
    result = []
    for index in sorted(indices):
        if index > previous + 1:
            result.append(str(previous+1) if index == previous+2 else f'{previous+1}–{index-1}')
        previous = index
    return ', '.join(result)


class Library:
    def __init__(self, rolling, inventory):
        self.worker = rolling
        self.inventory = inventory
        self.lock = threading.Lock()
        self.path = rolling.settings.journals/'catalog.json'
        self.entries = json.loads(self.path.read_bytes()) if self.path.exists() else {}
        self.tasks = {}
        self.errors = {}
        self.rows = {}
        self.parts = {}

    def save(self, name, **values):
        data = {**self.entries, name: {**self.entries.get(name, {}), **values}}
        write_json(self.path, data)
        self.entries = data

    def recovered(self, name, location):
        base = folder(self.worker.settings.library, location)
        path = base/(name+'.recovered.mp4')
        if path.is_symlink():
            raise ValueError('Unsafe recovery path')
        return path

    def scan(self):
        with self.lock:
            self.refresh()

    def refresh(self):
        for name, (task, dest, count) in list(self.tasks.items()):
            if task.done():
                try:
                    duration, silent = task.result()
                    self.save(name, recovery=dict(folder=dest, count=count, duration=duration, videoOnly=silent))
                except Exception as exc:
                    print('Partial export failed', name, exc, flush=True)
                    self.errors[name] = 'Partial export failed. Check source files, storage and receiver logs.'
                del self.tasks[name]
        groups = self.inventory()
        w = self.worker
        rows = w.scan(groups)
        # A recovered output can outlive all source chunks.
        for name, entry in self.entries.items():
            if entry.get('recovery') and re.fullmatch(r'\d{8}T\d{6}Z-[a-f0-9]{32}(?:-\d{8})?', name):
                rows.setdefault(name, dict(session=name,count=0,state='No source chunks'))
        parts = {}
        for name, row in list(rows.items()):
            rec = w.records.get(name, {})
            entry = self.entries.get(name, {})
            recovery = entry.get('recovery')
            if recovery:
                path = self.recovered(name, recovery['folder'])
                if path.is_file():
                    row['recovery'] = dict(recovery, file=path.name, location=str(path))
            # Only include parts belonging to this file, plus pending parts
            # for the latest file of an input. Never touch earlier splits.
            ids = [(s,i) for s,i,_ in rec.get('parts',[]) if i in groups.get(s,{})]
            for item in row.get('inputs',[]):
                session = item['session']
                indices = groups[session]
                item['gaps'] = gaps(indices)
                ids.extend((session,i) for i in sorted(indices) if i >= w.next.get(session,0))
            parts[name] = ids
            if rec.get('removed') and not ids and not row.get('recovery'):
                del rows[name]
                continue
            busy = name in self.tasks or name in w.jobs or bool(rec and not rec['closed'])
            version = hashlib.sha256(json.dumps([ids,row.get('file'),row.get('recovery'),entry]).encode()).hexdigest()
            row.update(title=entry.get('title',''), collection=entry.get('collection',''),
                       dismissed=entry.get('dismissed',False), chunks=len(ids), busy=busy,
                       recovering=name in self.tasks, error=self.errors.get(name), version=version)
        self.rows, self.parts = rows, parts

    def export(self, ids, path):
        files = []
        for session,index in ids:
            src = self.worker.source(session,index)
            self.worker.inspect_one(session,index,src.parent)
            files.append(src)
        status = {}
        duration,_ = self.worker.stitch(files,path,status)
        return duration, status.get('videoOnly',False)

    def action(self, data, active):
        with self.lock:
            self.refresh()
            name, op = data.get('session'), data.get('action')
            if not isinstance(name,str) or name not in self.rows:
                raise ValueError('Recording no longer available')
            row = self.rows[name]
            if row['version'] != data.get('version'):
                raise ValueError('Recording changed. Reopen its controls and try again.')
            ids = self.parts[name]
            if op == 'edit':
                values = {}
                for key in ('title','collection'):
                    value = data.get(key,'')
                    if not isinstance(value,str) or not value.isprintable() or len(value)>100:
                        raise ValueError('Use up to 100 printable characters')
                    values[key] = value.strip()
                self.save(name, **values)
            elif op in ('dismiss','restore'):
                self.save(name, dismissed=op=='dismiss')
            elif op == 'recover':
                if not ids or name in self.tasks:
                    raise ValueError('No available chunks or export already running')
                dest = self.worker.settings.value['finalFolder']
                previous = self.entries.get(name,{}).get('recovery')
                if previous:
                    dest = previous['folder']
                path = self.recovered(name,dest)
                if path.exists() and not previous:
                    raise ValueError('Recovery filename already in use')
                self.errors.pop(name,None)
                self.tasks[name] = (self.worker.pool.submit(self.export,ids,path),dest,len(ids))
            elif op in ('output','chunks','all','partial'):
                if data.get('confirm') != 'DELETE':
                    raise ValueError('Type DELETE to confirm')
                sessions = {s for s,_ in ids} | {name[:49]}
                if row['busy'] or sessions.intersection(active()):
                    raise ValueError('Wait for transfers and assembly to finish before deleting.')
                self.delete(name,op,row,ids)
            else:
                raise ValueError('Unknown recording action')
            self.refresh()

    def delete(self,name,op,row,ids):
        w = self.worker
        rec = w.records.get(name)
        chunks = []
        if op=='chunks' and rec and not rec['ready'] and not rec.get('removed'):
            raise ValueError('The unfinished export still needs its chunks. Remove the output first or choose Delete everything.')
        if op in ('chunks','all'):
            for session,index in ids:
                video = w.source(session,index)
                base = video.parent
                if base.is_symlink() or base.parent not in (w.inbox,getattr(w,'paired',None)):
                    raise ValueError('Unsafe source folder')
                if {p.name for p in base.iterdir()} != {'video.ts','metadata.json'}:
                    raise ValueError('Unexpected files in a chunk folder. Check the inbox.')
                if any(p.is_symlink() or not p.is_file() for p in base.iterdir()):
                    raise ValueError('Unsafe chunk contents')
                chunks.append(base)
        if op in ('output','all') and rec and not rec.get('removed'):
            path = w.path(rec,live=not rec['ready']) if row.get('file') else None
            if path and str(path)!=row['location']:
                raise ValueError('Output changed')
            if path:
                path.unlink(missing_ok=True)
            w.save(dict(rec,removed=True,closed=True))
        if op in ('partial','all') and row.get('recovery'):
            self.recovered(name,row['recovery']['folder']).unlink(missing_ok=True)
            self.save(name,recovery=None)
        for base in chunks:
            (base/'video.ts').unlink()
            (base/'metadata.json').unlink()
            base.rmdir()
        self.errors.pop(name,None)
