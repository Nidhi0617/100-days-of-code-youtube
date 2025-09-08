### TODO CLI (Python)

Simple command-line TODO app using a JSON file for storage.

### Install / Run

Requires Python 3.8+ only.

```bash
python3 /workspace/todo.py --help
```

By default, data is stored at `~/.todo.json`. Override with `--db PATH` or `TODO_DB` env var.

### Usage

- **Add a task**

```bash
python3 /workspace/todo.py add Buy milk
```

- **List tasks**

```bash
python3 /workspace/todo.py list
```

- **Complete a task**

```bash
python3 /workspace/todo.py done 1
```

- **Delete a task**

```bash
python3 /workspace/todo.py delete 1
```

### Tips

- **Multi-word text**: You can write without quotes; the script joins words after `add`.
- **Custom DB path**: Set `TODO_DB=/path/to/file.json` to keep tasks per project.
