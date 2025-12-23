from pathlib import Path
import shutil
import sys
from typing import List

def read_valid_line(valid_fn) -> str:
    while True:
        line = sys.stdin.readline()
        if not line:
            sys.exit(0)
        line = line.strip()
        if line == '':
            print('ERROR', flush=True)
            continue
        if valid_fn(line):
            return line
        else:
            print('ERROR', flush=True)



def parse_dir_line(line: str) -> tuple:
    """
    Parse the initial directory selection line.
    Returns ('D' or 'R', Path(dir)) if valid, else None.
    """
    if line.startswith('D '):
        p = Path(line[2:].strip())
        if p.is_dir():
            return ('D', p)
    elif line.startswith('R '):
        p = Path(line[2:].strip())
        if p.is_dir():
            return ('R', p)
    return None

def get_files_in_dir(dir_path: Path) -> List[Path]:
    # Returns all files (no subdirs), sorted lexicographically by FULL PATH.
    files = [f for f in dir_path.iterdir() if f.is_file()]
    return sorted(files, key=lambda x: str(x))

def get_files_in_dir_recursive(dir_path: Path) -> List[Path]:
    files = [p for p in dir_path.rglob('*') if p.is_file()]
    # sort by number of parts (depth), then by string path
    return sorted(files, key=lambda x: (len(x.relative_to(dir_path).parts), str(x)))


def is_valid_search_line(line: str) -> bool:
    """Check if the line matches a valid search format."""
    line = line.strip()
    # Accept plain 'N', 'E', etc. as invalid, so you can print ERROR
    return (
        line == 'A' or
        line.startswith('N ') or
        line.startswith('E ') or
        line.startswith('T ') or
        line.startswith('< ') or
        line.startswith('> ')
    )


def filter_interesting(files: List[Path], search_line: str, dir_path: Path) -> List[Path]:
    """
    Returns a filtered, sorted list of interesting files according to the search_line.
    Preserves lexicographical order.
    """
    search_line = search_line.strip()
    if search_line == 'A':
        return sorted(files, key=str)
    elif search_line.startswith('N '):
        name = search_line[2:]
        return sorted(
            [f for f in files if f.name == name],
            key=lambda x: (len(x.relative_to(dir_path).parts), str(x))
        )
    elif search_line.startswith('E '):
        ext = search_line[2:].strip()
        if ext.startswith('.'):
            ext = ext[1:]
        return sorted([f for f in files if f.suffix[1:] == ext], key=str)
    elif search_line.startswith('T '):
        text = search_line[2:]
        def contains_text(file: Path) -> bool:
            try:
                with file.open('rt', encoding='utf-8') as fp:
                    return text in fp.read()
            except Exception:
                return False
        return sorted([f for f in files if contains_text(f)], key=str)
    elif search_line.startswith('< '):
        try:
            threshold = int(search_line[2:].strip())
            return sorted([f for f in files if f.stat().st_size < threshold], key=str)
        except Exception:
            return []
    elif search_line.startswith('> '):
        try:
            threshold = int(search_line[2:].strip())
            return sorted([f for f in files if f.stat().st_size > threshold], key=str)
        except Exception:
            return []
    return []

def is_valid_action_line(line: str) -> bool:
    """Returns True if the line is a valid action command."""
    return line.strip() in ['F', 'D', 'T']

def print_first_line(file: Path):
    """Print the first line of text in a file or 'NOT TEXT' if not readable as text."""
    try:
        with file.open('rt', encoding='utf-8') as fp:
            first = fp.readline()
            print(first.rstrip('\n'), flush=True)
    except Exception:
        print('NOT TEXT', flush=True)

def duplicate_file(file: Path):
    """Make a duplicate copy with '.dup' appended."""
    try:
        dup = file.with_name(file.name + '.dup')
        shutil.copyfile(file, dup)
    except Exception:
        pass

def touch_file(file: Path):
    """Update the modification timestamp to now."""
    try:
        file.touch()
    except Exception:
        pass

def main():

    dir_line = read_valid_line(lambda l: parse_dir_line(l) is not None)
    mode, dir_path = parse_dir_line(dir_line)

   
    all_files = get_files_in_dir_recursive(dir_path) if mode == 'R' else get_files_in_dir(dir_path)
    for f in all_files:
        print(str(f), flush=True)

    # Loop so we can process multiple search/action cycles
    while True:
        try:
            search_line = read_valid_line(is_valid_search_line)
        except SystemExit:
            break

        interesting_files = filter_interesting(all_files, search_line, dir_path)
        for f in interesting_files:
            print(str(f), flush=True)
        if not interesting_files:
            continue

        action_line = read_valid_line(is_valid_action_line)
        for f in interesting_files:
            if action_line == 'F':
                print_first_line(f)
            elif action_line == 'D':
                duplicate_file(f)
            elif action_line == 'T':
                touch_file(f)


if __name__ == '__main__':
    main()
