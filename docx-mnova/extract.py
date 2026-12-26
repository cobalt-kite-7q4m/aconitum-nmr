"""Extract native Mnova streams from trusted Word files."""
import argparse
from pathlib import Path
import re
import zipfile
import struct


class CFB:
    def __init__(self, data):
        self.data = data
        if data[:8] != bytes.fromhex('d0cf11e0a1b11ae1'):
            raise ValueError('Invalid compound file')
        self.ss = 1 << struct.unpack_from('<H', data, 30)[0]
        self.ms = 1 << struct.unpack_from('<H', data, 32)[0]
        self.cutoff = struct.unpack_from('<I', data, 56)[0]
        self.first_dir = struct.unpack_from('<I', data, 48)[0]
        difat = list(struct.unpack_from('<109I', data, 76))
        next_difat, n_difat = struct.unpack_from('<II', data, 68)
        if self.ss not in (512, 4096) or self.ms != 64 or n_difat > len(data) // self.ss:
            raise ValueError('Invalid sector layout')
        for _ in range(n_difat):
            sec = self.sector(next_difat)
            vals = struct.unpack('<' + 'I' * (self.ss // 4), sec)
            difat += vals[:-1]
            next_difat = vals[-1]
        self.fat = []
        for sid in difat:
            if sid < 0xfffffffa:
                self.fat += struct.unpack('<' + 'I' * (self.ss // 4), self.sector(sid))
        dirs = self.big(self.first_dir)
        self.entries = []
        for i in range(0, len(dirs), 128):
            e = dirs[i:i+128]
            if len(e)<128 or e[66] == 0:
                continue
            nl = struct.unpack_from('<H', e, 64)[0]
            name = e[:max(0,nl-2)].decode('utf-16le')
            start = struct.unpack_from('<I', e, 116)[0]
            size = struct.unpack_from('<Q', e, 120)[0]
            self.entries.append(dict(name=name, type=e[66], start=start, size=size))
        root = next(e for e in self.entries if e['type']==5)
        self.mini = self.big(root['start'])[:root['size']]
        mini_sid, n_mini = struct.unpack_from('<II', data, 60)
        raw_mf = self.big(mini_sid)[:n_mini*self.ss]
        self.mfat = struct.unpack('<' + 'I' * (len(raw_mf)//4), raw_mf) if raw_mf else []

    def sector(self, sid):
        off = (sid+1)*self.ss
        return self.data[off:off+self.ss]

    def chain(self, sid, fat):
        seen = set()
        while sid < 0xfffffffa:
            if sid in seen or sid >= len(fat):
                raise ValueError('Bad compound-file sector chain')
            seen.add(sid)
            yield sid
            sid = fat[sid]

    def big(self, sid):
        return b''.join(self.sector(s) for s in self.chain(sid, self.fat))

    def stream(self, e):
        if e['size'] >= self.cutoff:
            return self.big(e['start'])[:e['size']]
        return b''.join(self.mini[s*self.ms:(s+1)*self.ms] for s in self.chain(e['start'], self.mfat))[:e['size']]


def spectra(doc):
    with zipfile.ZipFile(doc) as archive:
        objects = []
        for item in archive.infolist():
            match = re.fullmatch(r"word/embeddings/oleObject(\d+)\.bin", item.filename, re.I)
            if match:
                objects.append((int(match[1]), item))
        for number, item in sorted(objects, key=lambda pair: pair[0]):
            reader = CFB(archive.read(item))
            for entry in reader.entries:
                if entry["type"] == 2 and entry["name"] == "MNOVA-CONTENTS":
                    data = reader.stream(entry)
                    if not data or len(data) != entry["size"]:
                        raise ValueError(f"Incomplete Mnova stream in object {number}")
                    yield number, data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("document", type=Path)
    parser.add_argument("output", type=Path, help="New output directory")
    args = parser.parse_args()
    count = 0
    for number, data in spectra(args.document):
        if count == 0:
            args.output.mkdir(parents=True, exist_ok=False)
        target = args.output / f"object-{number:03d}.mnova"
        with target.open("xb") as handle:
            handle.write(data)
        count += 1
        print(target.name, len(data))
    if not count:
        parser.error("No embedded MNOVA-CONTENTS streams found")


if __name__ == "__main__":
    main()
