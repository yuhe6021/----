import re
from pathlib import Path

ROOT = Path(r"c:\Users\yuhe6\Desktop\隐藏地块\亚太")
ORIGINAL_DIR = ROOT / '原版'
OUTPUT_ROOT = ROOT / '按列表分组简化'

LIST_FILES = {
    '亚太': ROOT / '亚太.txt',
    '南美': ROOT / '南美.txt',
    '总': ROOT / '总.txt',
}

PREFIX_RE = re.compile(r'^\s*(\d+)')
ID_RE = re.compile(r'\bid\s*=\s*(\d+)')
NAME_RE = re.compile(r'\bname\s*=\s*"([^"]+)"')
MANPOWER_RE = re.compile(r'\bmanpower\s*=\s*([\d.]+)')
CATEGORY_RE = re.compile(r'\bstate_category\s*=\s*"?([A-Za-z_]+)"?')
PROVINCES_RE = re.compile(r'\bprovinces\s*=\s*\{(.*?)\}', re.S)


def extract_numeric_prefix(path: Path):
    m = PREFIX_RE.search(path.stem)
    return m.group(1) if m else None


def extract_state_block(text: str):
    m = re.search(r'state\s*=\s*\{', text)
    if not m:
        return None
    open_pos = m.end() - 1
    depth = 0
    for i in range(open_pos, len(text)):
        ch = text[i]
        if ch == '{':
            depth += 1
        elif ch == '}':
            depth -= 1
            if depth == 0:
                return text[open_pos:i + 1]
    return None


def simplify_text(text: str) -> str:
    block = extract_state_block(text)
    if not block:
        return text

    id_match = ID_RE.search(block)
    name_match = NAME_RE.search(block)
    manpower_match = MANPOWER_RE.search(block)
    category_match = CATEGORY_RE.search(block)
    provinces_match = PROVINCES_RE.search(block)
    if not (id_match and name_match and manpower_match and category_match and provinces_match):
        return text

    provinces = [p.strip() for p in provinces_match.group(1).split() if p.strip().isdigit()]
    return (
        'state = {\n'
        f'\tid = {id_match.group(1)}\n'
        f'\tname = "{name_match.group(1)}"\n'
        f'\tmanpower = {manpower_match.group(1)}\n'
        f'\tstate_category = {category_match.group(1)}\n'
        '\tprovinces = {\n'
        f'\t\t{" ".join(provinces)}\n'
        '\t}\n'
        '}\n'
    )


if __name__ == '__main__':
    OUTPUT_ROOT.mkdir(exist_ok=True)

    for label, list_file in LIST_FILES.items():
        target_dir = OUTPUT_ROOT / label
        target_dir.mkdir(exist_ok=True)

        nums = {line.strip() for line in list_file.read_text(encoding='utf-8').splitlines() if line.strip().isdigit()}

        copied = 0
        for p in sorted(ORIGINAL_DIR.glob('*.txt')):
            prefix = extract_numeric_prefix(p)
            if prefix in nums:
                text = p.read_text(encoding='utf-8', errors='ignore')
                (target_dir / p.name).write_text(simplify_text(text), encoding='utf-8')
                copied += 1

        print(f'{label}: matched={copied}, output={target_dir}')
