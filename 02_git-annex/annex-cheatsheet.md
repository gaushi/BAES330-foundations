# git-annex Cheat Sheet

## Setup (Lesson 1)
```bash
git init -b main && git annex init "my-laptop"      # name each copy
git annex config --set annex.largefiles 'largerthan=100kb and not (include=*.md or include=*.txt or include=*.tsv)'
git annex add .                                     # big → annex, small → Git
git commit -m "Add data"
```

## Where is my data? (Lessons 1–2)
```bash
git annex whereis <file>          # which repos hold it
git annex list [path]             # table: files × repos
git annex find                    # files whose content is here
git annex find --not --in here    # files NOT here
git annex info                    # repo summary
```

## Moving data around (Lessons 2–3)
```bash
git annex get <path>              # fetch content from anywhere
git annex drop <path>             # free local space (safe: checks numcopies)
git annex copy <path> --to <remote>
git annex copy <path> --from <remote>
git annex move <path> --to <remote>
git annex sync --no-content       # exchange Git + annex metadata
git annex sync --content          # ...and transfer content
git annex numcopies 2             # always keep ≥2 copies
```

## Storage back-ends (Lesson 3)
```bash
git annex initremote lab-backup type=directory directory=/path encryption=none
git annex initremote s3 type=S3 encryption=hybrid keyid=KEY bucket=NAME
git annex enableremote lab-backup directory=/path   # on another clone
git remote add cluster user@host:/path   # SSH repo; then: git annex sync --no-content
```

## Integrity (Lesson 3)
```bash
git annex fsck                    # verify all local content
git annex fsck --from <remote>    # verify a remote
git annex fsck --fast             # quicker, fewer checks
```
Corrupt files are quarantined in `.git/annex/bad/` → re-fetch with `git annex get`.

## Editing & versions (Lesson 4)
```bash
git annex unlock <file>           # make writable (a regular file)
git annex add <file> && git commit  # record the new version
git annex lock <file>             # back to read-only symlink
git annex unused                  # keys no commit refers to anymore
git annex dropunused N            # delete them
```

## Metadata & references (Lesson 4)
```bash
git annex metadata -s population=north <file>
git annex find --metadata population=north
git annex get --metadata population=north
git annex addurl --relaxed --file ref/genome.fa.gz <URL>   # record, don't download
git annex addurl --file ref/genome.fa.gz <URL>             # download + record
```

## Safety rules
1. **Know your copy count.** `git annex whereis` before deleting anything.
2. **Never `--force`** a `drop` on data you can't regenerate.
3. **Back up to a special remote**, not just GitHub — GitHub doesn't hold annexed content.
4. **Run `fsck` regularly** and after any restore or filesystem move.
5. **Raw data stays locked.** Unlock only deliberately, then re-add.
6. **Sensitive data:** follow your institution's rules; use encrypted remotes; never push it to a public place.
7. Clean up practice repos with `chmod -R u+w <dir> && rm -rf <dir>` (annex files are read-only).
