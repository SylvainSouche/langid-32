# Training tasks: definition, queue, runner and supervision

Long work (training, quantizing, evaluating) runs as **tasks**. A task is a file that says
what to run, where and on what; each machine runs a **runner** that takes its queued tasks
one at a time and records what happens; the dashboard and `status` only read those records.
Nothing is written by hand for a new run but the task file.

The runner is one file, [`training/runner.py`](../training/runner.py), standard library only
(Python 3.11 or later), so the same file serves macOS, Linux and Windows.

## Machines

`runs/machines.toml` (local, not in the repository) names the machines, the one you type
commands on included. A machine without `ssh` is this one.

```toml
[machine.mac]
root = "/Users/me/langid-32"            # the folder that holds runs/
python = ".venv/bin/python"             # relative to root, or absolute
sandbox = "runs/r6/no-network.sb"       # optional (macOS): steps run with no network
hardware = "Apple M3"                   # shown on the dashboard

[machine.gpu-box]
ssh = "gpu-box"                         # an ssh host (keys, no password prompt)
os = "windows"                          # windows or omitted
root = "C:/Users/me/langid32"
python = "venv/Scripts/python.exe"
hardware = "RTX A2000"
```

Once per machine, and again after `runner.py` changes:

```bash
python runs/tasks/runner.py install gpu-box   # copies runner.py to ROOT/runs/tasks/ there
python runs/tasks/runner.py stop gpu-box      # a running runner ends after its current task
python runs/tasks/runner.py start gpu-box     # starts it, detached; Mac: under caffeinate
```

On the control machine itself, copy `training/runner.py` to `runs/tasks/runner.py` first.

## A task file

```toml
id = "r16/a2-neighbours"          # also its output folder: runs/r16/a2-neighbours/
title = "A2, eight close languages as languages"
detail = "what differs from the reference run"
machine = "mac"                   # a name of runs/machines.toml
code = "runs/r16/code-neighbours" # a frozen copy of the code; steps run inside it
reference = "r16/a2-other20"      # optional: the run it is compared with (dashboard)
after = ["r16/b2"]                # optional: start only once these tasks are done
priority = 0                      # optional: higher first
network = false                   # default: no network (offline variables; sandbox on macOS)
inputs = ["{data}/monolingual.parquet"]   # checked on the machine when queued

[vars]                            # names usable as {name} in arguments; lists as "{*name}"
data = "{root}/runs/r16/training-data"
extra = []

[trial.vars]                      # the trial: the same steps with these vars, id + "-trial"
extra = ["--max-epochs", "2", "--max-train-per-language", "200", "--device", "cpu"]

[[step]]
name = "train"
python = ["-m", "langid32.training.train", "--route", "a2", "--data", "{data}", "--output", "{out}", "{*extra}"]
metrics = true                    # its log has one JSON line per epoch: graphs and table

[[step]]
name = "int8"
python = ["{code}/training/quantize_checkpoint.py", "--checkpoint", "{out}/best.pt", "--output", "{out}/best-int8.pt"]
env = { LANGID32_DEVICE = "cpu" } # this step only
needs = "{out}/best.pt"           # skipped when missing
required = false                  # a failure does not stop the task (default: it does)
```

Built-in names: `{root}` (the machine's root), `{code}`, `{out}` (`runs/<id>`), `{id}`,
`{python}`. `python = [...]` runs the runner's Python; `command = [...]` runs a program.
Every step runs in the code folder, with `PYTHONPATH=<code>/src`, and writes its output to
`runs/<id>/logs/NN-<step>.log`.

Task files are kept in `runs/task-files/` (local), one folder per round, for instance
`runs/task-files/r16/a2-neighbours.toml`.

## Queue, follow, stop

```bash
python runs/tasks/runner.py send runs/r16/code-neighbours --to gpu-box   # code or data, checked by hash
python runs/tasks/runner.py submit runs/task-files/r16/a2-neighbours.toml --with-trial
python runs/tasks/runner.py status
python runs/tasks/runner.py cancel r16/a2-neighbours --on mac
python runs/tasks/runner.py retry r16/a2-neighbours --on mac
```

- `submit` sends the file to its machine, which checks it there (code folder, inputs, names)
  before queuing it. `--trial` queues only the trial; `--with-trial` queues the trial and then
  the task, which starts only if the trial ends well.
- `send` copies a folder or file under the root to the same place on another machine, and
  checks the copy by hash. It never replaces something different that is already there:
  frozen code and data keep their contents, a change gets a new name.
- A task ends `done` (a failed optional step is noted), `failed` (a required step failed),
  `cancelled`, or `blocked` (a task in `after` did not end well). `retry` queues it again; the
  logs keep every attempt.
- If a runner stops while a task runs (machine restart), the task is marked failed
  (interrupted) when the runner starts again; `retry` runs it from the first step.

## Files

Under each machine's root:

| File | What |
|---|---|
| `runs/tasks/<id, / as __>.toml` | the task as queued |
| `runs/tasks/<id>.status.json` | state, attempt, steps (state, start, end, exit), reason |
| `runs/tasks/<id>.cancel` | a request to stop it |
| `runs/tasks/runner.json` | the runner: pid, heartbeat, task in progress |
| `runs/tasks/runner.log` | the runner's own output |
| `runs/<id>/` | the task's outputs; `logs/` its steps' output |

## Dashboard

`training/dashboard.py` (run from the root: `python training/dashboard.py`) asks each machine's runner for `dump` every 30 seconds (over ssh for
the others) and shows, per machine, whether its runner answers, the running task with its
step and last log line, the queue and the last finished tasks. Tasks with epoch metrics
join the table of training runs and the graphs, next to their reference run.

Work started before the runner (runs/queue.json and its progress logs) is still shown
until it ends; nothing new is added there.
