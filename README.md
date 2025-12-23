# Prospector

Prospector is a command‑line filesystem search tool that recursively scans directories and reports files that match user‑defined criteria.

## Features

- Recursive traversal of a directory and all its subdirectories to collect file paths.
- Support for including:
  - A single directory.  
  - A directory and all of its subdirectories.
- Filters for “interesting” files, such as:
  - Name equals a given string.  
  - Name has a given extension.  
  - Text files that contain a given substring.
- Text‑based, line‑oriented input format so searches can be scripted or redirected from a file.

## Input Format

Prospector reads commands from standard input with no interactive prompts.

Core commands (adapt these names to match your code):

- `D <path>`  
  - Consider only the files directly in the given directory.
- `R <path>`  
  - Consider all files in the given directory and recursively in its subdirectories.
- `N <name>`  
  - Filter files whose names match `<name>` exactly.
- `E <extension>`  
  - Filter files whose names end with the given extension (without the dot).
- `T <text>`  
  - Filter text files that contain `<text>`.
- `A`  
  - Combine previous filters so that only files matching all active criteria are reported.
- `F`  
  - Print the final list of matching file paths.

Example usage:

```bash
python prospector.py < commands.txt
```

Example `commands.txt`:

```text
R /Users/me/projects
E py
T import
A
F
```

## Implementation Notes

- Language: Python 3 (standard library only).
- Uses recursion to traverse directory trees, reflecting the recursive nature of filesystems.
- Avoids higher‑level convenience functions that bypass recursion, to emphasize understanding of recursive problem solving.
