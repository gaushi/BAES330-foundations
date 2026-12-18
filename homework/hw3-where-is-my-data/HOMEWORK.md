# Homework 3 — Where is my data? (about 45 min)

> **Homework.** Work through it **alone** (a classmate is welcome where noted). Try each part **before** opening its hint, and open hints one at a time.
> Write your answers in a file as you go; mistakes are fine and useful. **Your instructor posts the answers after the deadline.**
> If you get stuck for more than 15 minutes on one part, write down where, and move on.


```bash
bash setup.sh ~/where
cd ~/where/laptop
git annex whereis
```
The lab keeps read files in three places: your **laptop**, a **server**, and a **usb** drive.
Today the usb drive is **unplugged** (its folder is named `usb.UNPLUGGED`). The lab policy is **at least 2 copies** of everything.

Fill in this table (use `git annex whereis`, `git annex info`, `git annex fsck`). *No guessing: show the command output.*

| File | Copies | Where | Safe? |
|---|---|---|---|
| A_sample1 | | | |
| B_sample2 | | | |
| C_sample3 | | | |
| D_sample4 | | | |

Then:
1. **Try** `git annex drop reads/C_sample3.fastq`. Explain why git-annex says no. Do **not** use `--force`.
2. **Try** `git annex get reads/B_sample2.fastq`. It fails. Why? Plug the drive in (`mv ../usb.UNPLUGGED ../usb`) and try again.
3. Run `git annex fsck --from server`. Which file is damaged and what should you do about it (without deleting the only good copy)?
4. Make the repo **safe**: every file in ≥2 good copies. Show the final `whereis`.
5. Set `git annex numcopies 2` and explain what changes about `drop`.

**Discussion:** what did git-annex refuse to do for you today, and what would have happened with plain `cp` and `rm`?

*Cleaning up afterwards:* annex files are read-only, so use `chmod -R u+w ~/where && rm -rf ~/where`.

## What to submit (on Canvas)

Upload **two files**:

1. **`homework.md`**: copy this template. Paste the command output where it asks (*no guessing*).
2. **`<netid>_hw3.zip`**: the whole practice folder, with the usb drive plugged in (a folder called `usb`, not `usb.UNPLUGGED`):

```bash
cd ~
zip -ry <netid>_hw3.zip where      # -y keeps the git-annex links as links; replace <netid> with yours
```

```markdown
# Homework 3: Where is my data? (<netid>)

## The table (from the start, before any fixes)
| File | Copies | Where | Safe? |
|---|---|---|---|
| A_sample1 | | | |
| B_sample2 | | | |
| C_sample3 | | | |
| D_sample4 | | | |

## 1. `git annex drop reads/C_sample3.fastq`
- **Output (paste):**
- **Why git-annex says no:**

## 2. `git annex get reads/B_sample2.fastq`
- **Why it failed, and what fixed it:**

## 3. `git annex fsck --from server`
- **Which file is damaged, and what I did about it:**

## 4. Safe state
- **Final `git annex whereis` (paste):**

## 5. `git annex numcopies 2`
- **What changes about `drop`:**

## Discussion: what git-annex refused to do, and what plain `cp` and `rm` would have done

## What I learned
```

---

## Hints

### The table
<details><summary>Hint 1</summary>

`git annex whereis reads/A_sample1.fastq` lists every repository holding a copy. Do it for all four files, or `git annex whereis` with no argument.
</details>
<details><summary>Hint 2</summary>

A copy in a repository that is **offline** is not a copy you can use today. Count it, but mark it.
</details>

### 1. Why does `drop` refuse?
<details><summary>Hint</summary>

git-annex checks that your lab's minimum number of copies would still exist **elsewhere** after the drop. How many other copies does C have? Look at the message at the end of the output.
</details>

### 2. Why does `get` fail?
<details><summary>Hint</summary>

Which repository holds B? Where is its folder right now? After you move it back (`mv ../usb.UNPLUGGED ../usb`), `git annex get` should find it.
</details>

### 3. The damaged copy
<details><summary>Hint 1</summary>

`git annex fsck --from server` verifies the checksums of the copies **on the server**.
</details>
<details><summary>Hint 2</summary>

fsck may remove a bad copy for you. Check `whereis` afterwards: how many good copies are left? Then put a good one back with `git annex copy --to server <file>`.
</details>

### 4–5. Safe and numcopies
<details><summary>Hint</summary>

For each file with one copy: `git annex copy --to <remote> <file>`. Then `git annex numcopies 2` sets the minimum; try the `drop` again.
</details>
