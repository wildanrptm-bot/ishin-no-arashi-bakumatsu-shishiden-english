"""Check the Indonesian translation against the English it was made from.

The English is read from git (`--en-ref`, default: the last commit with the English text,
`dced384`). Every check runs on the Indonesian files in tl/ and compares them with the same
file at that commit, so a mistyped key, a lost ESC code or a label that grew too wide shows up.

    python3 tools/idcheck.py                 # everything, with a summary per file
    python3 idcheck.py --file tl/gfx/labels.txt
    python3 idcheck.py --progress            # only how much of each file is still English
    python3 idcheck.py --widths              # widest labels, widest growth over the English

Checks
  structure   the key columns (and their order) are the same as the English file's
  charset     ASCII + the macron vowels of the font (text.check); no ^ ~ | `
  escapes     the same {C7} {M0} {N1} {T104} {b} ... codes, in the same order
  format      the same printf conversions (%s %d %c ...), in the same order
  spacing     leading / trailing spaces kept (the lists pad with them)
  breaks      the same number of \\n (a dialogue line may drop one, but not silently)
  widths      pixel widths: the game draws our text with the VWF font (tools/vwf.py)
              gfx labels   94 px (the icon label is 96 x 24)
              face titles 115 px, one line (the debate card face)
              progstr     no hard limit here (the build checks the layout), so this only
                          reports how far a string grew over the English: a warning, since
                          the English was fitted to its box
"""
import argparse
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import text, vwf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EN_REF = 'dced384'                     # the commit that holds the English (see README)
TAB = {'progstr': 'progstr', 'gfx': 'gfx', 'stackstr': 'stackstr', 'face_titles': 'face_titles',
       'ev': 'ev', 'names': 'names'}
ESC = re.compile(r'\{(?:[CMNT][0-9]*|[A-Za-z]{1,3})\}')
FMT = re.compile(r'%[-+ #0-9.]*[hl]?[diouxXcsfeEgGp%]')
MACRONS = set(vwf.MACRONS)


def git_show(path, ref):
    try:
        out = subprocess.run(['git', 'show', '%s:%s' % (ref, path)], cwd=ROOT,
                             stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=True)
        return out.stdout.decode('utf-8')
    except subprocess.CalledProcessError:
        return None


def kind(path):
    """'progstr', 'gfx', 'ev', 'names', 'stackstr' or 'face_titles'."""
    rel = os.path.relpath(path, ROOT)
    parts = rel.split(os.sep)
    if len(parts) >= 2 and parts[0] == 'tl':
        if len(parts) == 2:                       # tl/stackstr.txt, tl/face_titles.txt
            return os.path.splitext(parts[1])[0]
        return parts[1]
    return ''


def pairs_of(path):
    """-> [(key or None, value)] and the comment lines, by file kind."""
    k = kind(path)
    rows = []
    for ln in open(path, encoding='utf-8'):
        ln = ln.rstrip('\n')
        if k == 'ev':
            m = re.match(r'@(\d+)$', ln)
            if m:
                rows.append((m.group(1), None))
                continue
            if rows and rows[-1][1] is None:
                rows[-1] = (rows[-1][0], ln)
            elif ln.strip() and not ln.startswith('#'):
                rows.append((None, ln))
            continue
        if not ln.strip() or ln.startswith('#'):
            continue
        if '\t' not in ln:
            rows.append((None, ln))
            continue
        key, val = ln.split('\t', 1)
        rows.append((key, val))
    return k, rows


def value_map(path):
    """-> [(key, value)] with the continuation lines of an event string joined (as tl.parse_tl)."""
    k, rows = pairs_of(path)
    if k != 'ev':
        return [(key, val) for key, val in rows if key is not None]
    out, cur = [], None
    for key, val in rows:
        if key is not None:
            cur = [key, []]
            out.append(cur)
        elif val is not None and cur is not None:
            cur[1].append(val.strip())
    return [(key, ' '.join(x for x in buf if x)) for key, buf in out]


def structured(path):
    """-> {key: value} for the files whose keys are columns (progstr, gfx, stackstr, face titles)."""
    return dict(value_map(path))


def tokens(s):
    return ESC.findall(s), FMT.findall(s)


def width_problems(path, key, en, idn):
    k = kind(path)
    if k == 'gfx':
        w = vwf.width(text.fold(idn))
        return ['%s: %d px (limit 94)' % (key, w)] if w > 94 else []
    if k == 'face_titles':
        w = vwf.width(text.fold(idn))
        return ['%s: %d px (limit 115, one line)' % (key, w)] if w > 115 else []
    return []


def check_file(path, ref=EN_REF, widths=False):
    """-> (errors, warnings, stats)"""
    en_text = git_show(os.path.relpath(path, ROOT), ref)
    if en_text is None:
        return ['%s: no English at %s' % (path, ref)], [], {}
    k = kind(path)
    en_rows = parse_text(en_text, k)
    id_rows = value_map(path)
    errs, warns = [], []

    if k in ('progstr', 'gfx', 'stackstr', 'face_titles'):
        ek = [x[0] for x in en_rows]
        ik = [x[0] for x in id_rows]
        if ek != ik:
            miss = [x for x in ek if x not in set(ik)]
            extra = [x for x in ik if x not in set(ek)]
            if miss:
                errs.append('%d key(s) missing, e.g. %s' % (len(miss), ', '.join(miss[:5])))
            if extra:
                errs.append('%d key(s) not in the English, e.g. %s' % (len(extra), ', '.join(extra[:5])))
            if not miss and not extra:
                errs.append('the keys are in a different order than the English file')
    e = dict(en_rows)
    same = 0
    grown = []
    for key, idn in id_rows:
        if key not in e:
            continue
        en = e[key]
        if idn == en:
            same += 1
        if idn == '-' or en == '-':
            continue
        for p in text.check(idn):
            errs.append('%s: %s' % (key, p))
        for bad in sorted(set(c for c in idn if c in '^~|`')):
            errs.append('%s: reserved character %r' % (key, bad))
        et, ef = tokens(en)
        it, if_ = tokens(idn)
        if et != it:
            errs.append('%s: escapes differ: English %s, Indonesian %s' % (key, ''.join(et) or '-', ''.join(it) or '-'))
        if ef != if_:
            errs.append('%s: format conversions differ: English %s, Indonesian %s' % (key, ''.join(ef) or '-', ''.join(if_) or '-'))
        if (en[:1].isspace() != idn[:1].isspace() or en[-1:].isspace() != idn[-1:].isspace()) \
                and not en.startswith("'"):        # "'s ..." fragments: Indonesian needs a space instead
            if ' ' in (en[:1] + en[-1:] + idn[:1] + idn[-1:]):
                errs.append('%s: leading / trailing space differs' % key)
        if path.endswith('29_padding.txt') and len(idn.encode()) > len(en.encode()):
            # these strings are written in place: no room to move them, the slot is the English's
            warns.append('%s: %d bytes, English %d (written in place)' % (key, len(idn.encode()), len(en.encode())))
        if en.count('\\n') != idn.count('\\n'):
            warns.append('%s: %d line breaks, English %d' % (key, idn.count('\\n'), en.count('\\n')))
        for p in width_problems(path, key, en, idn):
            errs.append(p)
        if k == 'progstr':
            we = vwf.width(text.fold(en)) if not ESC.search(en) else None
            wi = vwf.width(text.fold(idn)) if not ESC.search(idn) else None
            if we and wi and wi > we and wi - we >= 6:
                grown.append((wi - we, wi, key, idn, en))
    stats = {'keys': len(id_rows), 'still_english': same, 'grown': grown}
    return errs, warns, stats


def parse_text(t, k):
    """the same parse as pairs_of, from a string."""
    rows = []
    for ln in t.split('\n'):
        if k == 'ev':
            m = re.match(r'@(\d+)$', ln)
            if m:
                rows.append((m.group(1), None))
                continue
            if rows and rows[-1][1] is None:
                rows[-1] = (rows[-1][0], ln)
            elif ln.strip() and not ln.startswith('#'):
                rows.append((None, ln))
            continue
        if not ln.strip() or ln.startswith('#'):
            continue
        if '\t' not in ln:
            rows.append((None, ln))
            continue
        key, val = ln.split('\t', 1)
        rows.append((key, val))
    if k == 'ev':
        out, cur = [], None
        for key, val in rows:
            if key is not None:
                cur = [key, []]
                out.append(cur)
            elif val is not None and cur is not None:
                cur[1].append(val.strip())
        return [(key, ' '.join(x for x in buf if x)) for key, buf in out]
    return [(key, val) for key, val in rows if key is not None]


def tl_files():
    out = []
    for base, _, names in os.walk(os.path.join(ROOT, 'tl')):
        for n in sorted(names):
            if n.endswith('.txt'):
                out.append(os.path.join(base, n))
    return sorted(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--file', action='append', default=None, help='a file or directory in tl/')
    ap.add_argument('--en-ref', default=EN_REF, help='git revision with the English (default %s)' % EN_REF)
    ap.add_argument('--progress', action='store_true', help='only the translation progress per file')
    ap.add_argument('--widths', action='store_true', help='the widest labels and the largest growth')
    ap.add_argument('--quiet', action='store_true', help='no per-file line in the summary')
    a = ap.parse_args()
    files = []
    for f in a.file or ['tl']:
        p = f if os.path.isabs(f) else os.path.join(ROOT, f)
        if os.path.isdir(p):
            files += [q for q in tl_files() if q.startswith(p.rstrip(os.sep) + os.sep)]
        else:
            files.append(p)
    files = [f for f in files if os.path.exists(f)]
    nerr = nwarn = 0
    total = done = 0
    widest = []
    growth = []
    for path in files:
        errs, warns, st = check_file(path, a.en_ref, a.widths)
        nerr += len(errs)
        nwarn += len(warns)
        if st:
            total += st['keys']
            done += st['keys'] - st['still_english']
        rel = os.path.relpath(path, ROOT)
        if not a.quiet and not a.widths:
            if a.progress:
                print('%-34s %4d / %4d keys translated' % (rel, st.get('keys', 0) - st.get('still_english', 0), st.get('keys', 0)))
            else:
                flag = '' if not errs else '  %d error(s)' % len(errs)
                flag += '' if not warns else '  %d warning(s)' % len(warns)
                print('%-34s %4d keys, %4d still English%s' % (rel, st.get('keys', 0), st.get('still_english', 0), flag))
        for e in errs:
            print('  ERROR %s: %s' % (rel, e))
        for w in warns:
            print('  warn  %s: %s' % (rel, w))
        widest += [(vwf.width(text.fold(v)), k, v) for k, v in value_map(path) if '\t' not in v and ESC.sub('', v) == v]
        growth += [(d, k, v, e) for d, _, k, v, e in st.get('grown', [])]
    if a.widths:
        print('widest strings (pixel width):')
        for w, k, v in sorted(widest, reverse=True)[:25]:
            print('  %4d  %-12s %s' % (w, k, v))
        print('largest growth over the English:')
        for d, k, v, e in sorted(growth, reverse=True)[:25]:
            print('  +%3d  %-12s %-46r %r' % (d, k, v, e))
        return 0
    if not a.progress:
        print('\n%d error(s), %d warning(s); %d of %d keys translated (%d%%)'
              % (nerr, nwarn, done, total, 100 * done // total if total else 0))
    return 1 if nerr else 0


if __name__ == '__main__':
    sys.exit(main())
