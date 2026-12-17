# Recording your terminal (optional)

Recording is **optional**. Use it when you want to review what you did, ask for help with something that
went wrong, or when your instructor asks for evidence of your work. Lessons are taught in class; nothing here
needs to be done before class.

## 1. Install asciinema (once)

| System | Command |
|---|---|
| Linux (Debian/Ubuntu) | `sudo apt install asciinema` |
| Any with Python | `pip install --user asciinema` |
| macOS | `brew install asciinema` |
| Windows | use **WSL2** (Ubuntu) and install inside it; asciinema does not run in plain PowerShell |

Check: `asciinema --version`.

## 2. Record

```bash
asciinema rec <lastname>_<lesson>.cast -i 2     # for example smith_git_L03.cast
# ... work normally ...
exit                                            # or Ctrl-D: stops the recording
asciinema play <lastname>_<lesson>.cast         # replay (Space = pause, -s 2 = double speed)
```
- `-i 2` shortens pauses longer than 2 seconds.
- **Stop with `exit`.** If you close the window, the file may be cut off.
- **Keep your mistakes in.** They are the most useful part. To continue later: `asciinema rec --append <file>.cast`.
- **Do not** run `asciinema upload`: it publishes the recording on the public internet.

## 3. What is recorded: credentials

Everything that appears **on screen** is in the file, including each command you type. If a credential shows on
your screen, it is in the recording.

- Never type a real password or token **on a command line** while recording.
- Never `cat` a file with a real credential (`~/.ssh/id_*`, `.env` with real values).
- Exercises about "leaked credentials" use **fake** ones. Use fake ones.

## 4. Check a recording

```bash
python3 tools/check_cast.py <file>.cast --expect "git commit"
```
It prints the length, warns about anything that looks like a **password or token**, and checks that the
commands you named with `--expect` appear. For lessons that use fake credentials on purpose, add `--allow-fake-secrets`.
This is a self-check, not a grade.

## 5. Submitting (only if your instructor asks)

Your instructor will say where (for example, a Canvas assignment). Upload the `.cast` file. If the site refuses
`.cast`, rename it to `.cast.txt` or put it in a `.zip`. Keep your own copy.
