"""Incremental assembly of immutable Pi uploads. One scanner owns the journals."""
import json
import os
from pathlib import Path
import re
import shutil
import threading
import time
from concurrent.futures import ThreadPoolExecutor

DEFAULTS = dict(early=True, idleMinutes=5, reconnect=True, liveFolder='', finalFolder='')


def write_json(path, value):
    tmp = path.with_suffix('.tmp')
    with tmp.open('w', encoding='utf8') as out:
        json.dump(value, out)
        out.flush()
        os.fsync(out.fileno())
    tmp.replace(path)


def folder(root, name):
    if not isinstance(name, str) or len(name) > 160:
        raise ValueError('Invalid subfolder')
    path = root
    for part in name.split('/') if name else []:
        if (not re.fullmatch(r'[\w-][\w .-]{0,62}', part) or part.endswith((' ', '.'))
                or re.fullmatch(r'(?i)(con|prn|aux|nul|com\d|lpt\d)(\..*)?', part)):
            raise ValueError('Use relative subfolders, e.g. Season 2026/Court 2')
        path = path / part
        if path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
            raise ValueError('Invalid output location')
    path.mkdir(parents=True, exist_ok=True)
    return path


class Settings:
    def __init__(self, library, live):
        self.library, self.live = library, live
        self.journals = library / '.receiver'
        self.journals.mkdir(parents=True, exist_ok=True)
        self.path = self.journals / 'settings.json'
        self.lock = threading.Lock()
        self.value = DEFAULTS.copy()
        if self.path.is_file():
            self.value.update(json.loads(self.path.read_bytes()))
        self.validate(self.value)

    def validate(self, value):
        if (not isinstance(value, dict) or value.keys() != DEFAULTS.keys()
                or type(value['early']) is not bool or type(value['reconnect']) is not bool
                or type(value['idleMinutes']) is not int or not 1 <= value['idleMinutes'] <= 1440):
            raise ValueError('Choose an idle timeout of 1–1440 whole minutes')
        for root, key in [(self.library, 'finalFolder'), (self.live, 'liveFolder')]:
            if not os.access(folder(root, value[key]), os.W_OK):
                raise ValueError('Output folder is not writable')

    def save(self, value):
        with self.lock:
            self.validate(value)
            write_json(self.path, value)
            self.value = value.copy()


class Rolling:
    def __init__(self, settings, inbox, inspect_one, stitch, clock=time.time):
        self.settings, self.inbox = settings, inbox
        self.inspect_one, self.stitch, self.clock = inspect_one, stitch, clock
        self.records, self.next, self.jobs, self.errors = {}, {}, {}, {}
        self.pool = ThreadPoolExecutor(max_workers=1)
        for path in sorted(settings.journals.glob('*-*.json')):
            record = json.loads(path.read_bytes())
            self.records[record['id']] = record
            for session, index, _ in record['parts']:
                self.next[session] = max(self.next.get(session, 0), index+1)

    def save(self, rec):
        write_json(self.settings.journals / (rec['id']+'.json'), rec)
        self.records[rec['id']] = rec

    def path(self, rec, live=False):
        root = self.settings.live if live else self.settings.library
        base = folder(root, rec['liveFolder' if live else 'finalFolder'])
        if not re.fullmatch(r'\d{8}T\d{6}Z-[a-f0-9]{32}(?:-\d{8})?', rec['id']):
            raise ValueError('Invalid recording name')
        path = base / (rec['id'] + ('.ts' if live else '.mp4'))
        if path.is_symlink():
            raise ValueError('Invalid output file')
        return path

    def source(self, session, index):
        name = f'{session}-{index:08d}'
        if getattr(self,'paired',None) and (self.paired/name).is_dir():
            return self.paired/name/'video.ts'
        return self.inbox/name/'video.ts'

    def import_existing(self, session):
        output = self.settings.library / (session+'.mp4')
        stamp = output.with_suffix('.json')
        if not output.exists():
            return
        if not stamp.is_file():
            raise ValueError('Existing MP4 has no input record')
        old = json.loads(stamp.read_bytes())
        if old['bytes'] != output.stat().st_size or not old['signature']:
            raise ValueError('Check existing MP4 and input record')
        parts = [[session, i, sig] for i, sig in enumerate(old['signature'])]
        rec = dict(id=session, parts=parts, closed=True, ready=True, early=False,
                   liveFolder='', finalFolder='', duration=old['duration'],
                   audioRepaired=old.get('audioRepaired', False), last=output.stat().st_mtime)
        self.save(rec)
        self.next[session] = len(parts)

    def restore(self, rec):
        # If interrupted between appending and committing the journal, discard
        # only the uncommitted tail. Rebuild a missing/short preview from originals.
        path = self.path(rec, True)
        expected = sum(p[2][0] for p in rec['parts'])
        size = path.stat().st_size if path.exists() else 0
        if size > expected:
            with path.open('r+b') as out:
                out.truncate(expected)
        if size < expected:
            tmp = path.with_suffix('.rebuild')
            with tmp.open('wb') as out:
                for part in rec['parts']:
                    self.copy_part(out, part)
            tmp.replace(path)

    def copy_part(self, out, part):
        session, index, signature = part
        path = self.source(session, index)
        if path.parent.is_symlink() or path.is_symlink():
            raise ValueError('Invalid source')
        with path.open('rb') as src:
            start = out.tell()
            shutil.copyfileobj(src, out, 1024*1024)
            if out.tell()-start != signature[0] or path.stat().st_mtime_ns != signature[1]:
                raise ValueError('Source changed during copy')
            out.flush()
            os.fsync(out.fileno())

    def append(self, session, index, signature, meta, now, options):
        contexts = meta.get('contexts') or [{}]
        if not isinstance(contexts, list) or not isinstance(contexts[0], dict):
            raise ValueError('Invalid recording context')
        context = contexts[0]
        court = meta.get('courtId')
        match = context.get('matchId') or context.get('localGameId')
        key = [court, match] if court and options['reconnect'] else [None, session]
        if meta.get('companionDevice'):
            key.append(meta['companionDevice'])
        rec = next((r for r in self.records.values() if not r['closed'] and
                    (r['parts'][-1][0] == session or
                     (index == 0 and r['key'] == key and r['parts'][-1][0][:16] <= session[:16]))), None)
        if rec is None:
            name = session if not index else f'{session}-{index:08d}'
            rec = dict(id=name, parts=[], key=key, closed=False, ready=False,
                       early=options['early'], liveFolder=options['liveFolder'],
                       finalFolder=options['finalFolder'])
            if self.path(rec).exists() or name in self.records:
                raise ValueError('Output already exists')
        part = [session, index, signature]
        if rec['early']:
            path = self.path(rec, True)
            if rec['parts']:
                self.restore(rec)
            elif path.exists():
                # Never truncate an unrelated file at a newly selected location.
                raise ValueError('Preview already exists without a journal')
            if shutil.disk_usage(path.parent).free < signature[0]+64*1024**2:
                raise ValueError('Insufficient preview disk space')
            if rec['parts']:
                with path.open('ab') as out:
                    self.copy_part(out, part)
            else:
                # Save the first journal before publishing the preview. If the
                # rename is interrupted, restore() recreates it from the inbox.
                temp = path.with_suffix('.first')
                with temp.open('wb') as out:
                    self.copy_part(out, part)
        self.save(dict(rec, parts=rec['parts']+[part], last=now))
        self.next[session] = index+1
        if rec['early'] and not rec['parts']:
            temp.replace(path)

    def finish(self, rec, status):
        files = []
        for session, index, signature in rec['parts']:
            path = self.source(session, index)
            if self.inspect_one(session, index, path.parent)[1] != signature:
                raise ValueError('Source changed before finalization')
            files.append(path)
        return self.stitch(files, self.path(rec), status)

    def scan(self, groups):
        now, options = self.clock(), self.settings.value
        timeout = options['idleMinutes']*60
        rows = {}
        waiting = {}
        latest = {}
        for name, rec in list(self.records.items()):
            if not rec['closed'] and now-rec['last'] >= timeout:
                self.save(dict(rec, closed=True))
        for session, parts in sorted(groups.items()):
            try:
                if session not in self.next:
                    self.import_existing(session)
                index = self.next.get(session, 0)
                # Keep the dashboard and existing recordings responsive during backlog imports.
                last_index = min(max(parts), index + 31)
                while index <= last_index:
                    if index not in parts:
                        raise ValueError(f'Waiting for segment {index}')
                    _, signature, meta = self.inspect_one(session, index, parts[index])
                    self.append(session, index, signature, meta, self.clock(), options)
                    index += 1
            except (ValueError, OSError, TypeError, KeyError, AttributeError) as exc:
                msg = 'Waiting for metadata' if isinstance(exc, json.JSONDecodeError) else str(exc)
                waiting[session] = msg
        for name, rec in list(self.records.items()):
            row = dict(session=name, count=len(rec['parts']), bytes=sum(p[2][0] for p in rec['parts']))
            rows[name] = row
            for session, index, _ in rec['parts']:
                if index + 1 == self.next.get(session):
                    latest[session] = row
            try:
                if rec.get('removed'):
                    row.update(state='Output deleted',count=0,bytes=0)
                    continue
                if name in self.jobs:
                    job, status = self.jobs[name]
                    if job.done():
                        del self.jobs[name]
                        duration, repaired = job.result()
                        rec = dict(rec, ready=True, duration=duration, audioRepaired=repaired,
                                   videoOnly=status.get('videoOnly', False))
                        self.save(rec)
                        if rec['early']:
                            self.path(rec, True).unlink(missing_ok=True)
                    else:
                        row.update(status)
                if rec['ready']:
                    if not self.path(rec).is_file():
                        raise ValueError('MP4 missing — check output folder')
                    row.update(state='Ready', duration=rec['duration'], audioRepaired=rec['audioRepaired'],
                               videoOnly=rec.get('videoOnly', False))
                elif not rec['closed']:
                    row.update(state='Growing' if rec['early'] else 'Waiting',
                               remaining=max(0, round(timeout-(self.clock()-rec['last']))))
                elif name not in self.jobs:
                    if self.errors.get(name, 0) > now:
                        row.update(state='Export failed — retry pending')
                    else:
                        status = dict(state='Stitching')
                        self.jobs[name] = (self.pool.submit(self.finish, rec, status), status)
                        row.update(status)
                live = not rec['ready'] and rec['early']
                if live or rec['ready']:
                    if live and not rec['closed']:
                        self.restore(rec)
                    path = self.path(rec, live)
                    if path.is_file():
                        row.update(file=path.name, location=str(path))
            except Exception as exc:
                print(name, exc, flush=True)
                self.errors[name] = now+60
                row.update(state='Check output or source — see logs')
        # Keep each downloadable output, attaching input progress to the last
        # output for that session. A reconnect can share one output.
        for session, parts in groups.items():
            row = latest.get(session)
            if row is None:
                row = rows.setdefault(session, dict(session=session, count=0,
                                      state=waiting.get(session, 'Waiting')))
            row.setdefault('inputs', []).append(dict(
                session=session, received=len(parts), assembled=self.next.get(session, 0),
                missing=max(parts)+1-len(parts), highest=max(parts),
                waiting=waiting.get(session)))
        return rows
