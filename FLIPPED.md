# How this course runs: flipped classroom + recorded work

> **Short version.** You do each lesson **before** class, on your own computer, and you
> **record your terminal** while you do the exercise. You upload the recording to **Canvas**.
> Class time is for the things that are hard to do alone: fixing what broke, comparing
> approaches, and harder variants of the exercise.

## 1. What "flipped" means here

| | Before class (at home) | In class (`<class time>`) |
|---|---|---|
| **What** | Read the lesson, do **every** exercise yourself, record it | Troubleshoot, pair work, a new exercise where something goes wrong *on purpose*, short check |
| **Time** | See the table in Section 5 | 75 minutes |
| **Output** | A `.cast` recording on Canvas, by `<deadline, e.g. 1 hour before class>` | Your own understanding; sometimes a short check |

Why this way? Typing commands and **making mistakes** is how these tools are learned, and
there is not enough class time to do the typing *and* the discussion. If you arrive without
having tried the exercise, the in-class work will not make sense.

**Stuck at home?** Don't stop and don't skip. Keep recording, try the hints, check the hidden
answers, and write what failed in the Canvas comment box when you submit. A recording of an
honest attempt with a clear question is **worth more than a perfect run**. Bring it to class.

## 2. Recording your terminal with asciinema

[asciinema](https://asciinema.org) records everything that appears in your terminal into a small
text file (`.cast`) that can be replayed.

**Install** (once):

| System | Command |
|---|---|
| Linux (Debian/Ubuntu) | `sudo apt install asciinema` |
| Any with Python | `pip install --user asciinema` |
| macOS | `brew install asciinema` |
| Windows | use **WSL2** (Ubuntu) and install inside it; asciinema does not run in plain PowerShell |

Check: `asciinema --version`.

**Record one lesson:**

```bash
asciinema rec <lastname>_<code>.cast -t "<course> <lesson>" -i 2
# ... do the exercise normally ...
exit            # or press Ctrl-D, to stop recording
```
- The file name comes from the lesson (Section 5), for example `smith_git_L03.cast`.
- `-i 2` shortens pauses longer than 2 s, so thinking time doesn't make the file long.
- **Stop recording with `exit`.** If you close the window, the file may be cut off.
- One recording per lesson. It can be long (up to an hour or more); that is fine.
- **Keep your mistakes in.** Do not re-record because of a typo or an error; the mistakes and your
  fixes are the most useful part. Re-record only if you pasted a secret (below) or recorded the wrong lesson.
- **Out of time?** Continue later into the same file: `asciinema rec --append <file>.cast`.
- Replay it yourself: `asciinema play <file>.cast` (Space = pause, `-s 2` = double speed).
- **Do not** run `asciinema upload`: it puts the recording on the public internet.

**What is recorded:** everything that appears *on screen*, including each command you type
(because the shell echoes it), file listings, and editor screens. Text typed at a **hidden
prompt** (an SSH passphrase) is not echoed and so is not recorded. **If a secret shows on your screen,
it is in the file.** So:

- Never type a real password or token **on a command line** while recording.
- Never `cat` a file that holds a real secret (`~/.ssh/id_*`, `.env` with real values, tokens).
- The exercises that involve "leaked secrets" use **fake** ones. Use fake ones.

## 3. Check your recording before you submit

```bash
python3 tools/check_cast.py <lastname>_<code>.cast --expect "..." --expect "..."
```
(from the repository root; the exact `--expect` words for each lesson are in Section 5).
It prints the length of the recording, warns if something looks like a **password or token**, and
checks that the commands you were supposed to run appear. It exits with **"Looks fine."** when everything is in
order. If it reports **PROBLEM** or **MISSING**, fix it (re-record, or finish the missing part with `--append`).
For lessons that use fake secrets on purpose, add `--allow-fake-secrets`.
This is a **self-check**, not the grade: it can't tell whether you understood the lesson.

## 4. Submitting on Canvas

1. Open the course on Canvas: `<link to the course>`.
2. **Assignments →** the assignment for the lesson (named like the lesson, e.g. "Git L03").
3. **Submit Assignment → File Upload →** choose your `.cast` file → **Submit**.
4. Use the **comment box** to say (a) anything that went wrong and (b) one question for class.
5. Check that the submission page shows your file and the time you submitted.

If Canvas refuses a `.cast` file, rename it to end in `.txt` (for example `smith_git_L03.cast.txt`)
or put it in a `.zip`, and tell me which you used. Keep your own copy of every recording.

**Grading** (`<instructor: describe, for example>`): complete, on-time recordings with honest
attempts earn full credit for the weekly exercise; the content is checked in class and on the exam, not by
grading the recording line by line. Recordings are seen only by the instructor and are used to
help you; copying another student's recording is an integrity violation.

## 5. Your lessons: file names, times and self-check words

Times are estimates for a student working carefully, **not** measured; allow more the first time.
"Optional" lessons are done only if your instructor says so.

| Lesson | File name | About | Check with `--expect` | Notes |
|---|---|---|---|---|
| 01-first-rules | `<lastname>_smk_L01.cast` | 40 min | `snakemake -n`, `snakemake --cores`, `Nothing to be done` |  |
| 02-wildcards-and-dag | `<lastname>_smk_L02.cast` | 45 min | `snakemake -n`, `snakemake --cores` |  |
| 03-config-logs-resources | `<lastname>_smk_L03.cast` | 50 min | `snakemake --cores`, `snakemake --list-changes` |  |
| 04-environments-and-provenance | `<lastname>_smk_L04.cast` | 50 min | `snakemake --report`, `snakemake --list-changes` | optional |
| 05-real-projects | `<lastname>_smk_L05.cast` | 60 min | `datalad run`, `datalad clone`, `snakemake --cores` |  |

## 6. Problems?

| Problem | Try |
|---|---|
| `asciinema: command not found` | install it (Section 2); on Windows use WSL2 |
| `check_cast.py` says the file can't be read | was the recording stopped with `exit`? Re-run the part you need with `--append` |
| It says possible secret but it is fake | add `--allow-fake-secrets` (Git Lesson 3 only); otherwise re-record |
| The recording is huge | normal for editors (nano/vim redraw the screen); it still uploads |
| You forgot to record | redo the exercise quickly with recording on; mistakes in a rerun are fine |
