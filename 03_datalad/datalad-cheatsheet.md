# DataLad Cheat Sheet

## Create & save (Lesson 1)
```bash
git config --global datalad.repo.backend SHA256E   # once: SHA-256 keys (DataLad default is MD5E)
datalad create my-dataset                 # Git + annex + dataset ID
datalad create -c yoda my-analysis        # + code/ (Git), README, CHANGELOG
datalad create -c text2git refs           # text → Git, binary → annex  ⚠ FASTQ/SAM/VCF are text!
# genomics: size-based rule in .gitattributes
#   * annex.largefiles=(largerthan=100kb)
#   *.md annex.largefiles=nothing
datalad status [--annex all]              # like git status (+ annex sizes)
datalad save -m "msg" [path]              # annex add / git add + commit
datalad unlock <file>                     # make writable; save re-locks it
```

## Provenance (Lesson 2)
```bash
mkdir -p results                          # run does not create directories
datalad run -m "msg" -i <in> -o <out> "cmd {inputs} > {outputs}"
datalad run -i 'raw/*.fastq' …            # globs; {inputs[0]} for one path
datalad run --explicit -o <out> "cmd"     # save only declared outputs, dirty dataset OK
datalad rerun [<commit>]                  # re-execute; identical output → no new commit
datalad rerun --report <commit>           # show, don't run
git log --grep "DATALAD RUNCMD"           # all run records
```

## Consuming data (Lesson 3)
```bash
datalad clone <url|path> [dir]            # Git only — no annexed content
datalad get <path>                        # fetch content (installs subdatasets as needed)
datalad drop <path>                       # free space — only if a copy exists elsewhere
datalad drop --reckless availability <p>  # only for regenerable run outputs!
datalad siblings                          # remotes; (+) = holds content
datalad download-url -m "msg" -O <file> <URL>   # download + record URL as a source
```

## Nesting & YODA (Lesson 4)
```bash
datalad clone -d . <src> inputs/ref       # add as subdataset (pinned commit)
datalad create -d . <path>                # new empty subdataset
datalad subdatasets                       # list
datalad get -n inputs/ref                 # install without content
datalad status -r / save -r               # recursive
datalad update -d inputs/ref --how merge  # move an input to a newer version …
datalad save -m "Update reference"        # … and record that decision
```
YODA: one analysis = one dataset · inputs are subdatasets under `inputs/` · relative paths only.

## Sharing (Lesson 5)
```bash
datalad create-sibling-ria -s store -r --new-store-ok --alias NAME ria+file:///path
#                                         (or ria+ssh://user@host/path)
datalad push --to store -r                # Git + annex content, all subdatasets
datalad clone 'ria+file:///path#~NAME'    # clone by alias
datalad update --how merge [--sibling S]  # like git pull
datalad create-sibling-github -s github --publish-depends store-storage NAME
datalad push --to github                  # Git → GitHub, content → store first
```

## Power tools (Lesson 6)
```bash
datalad addurls table.csv '{url}' 'raw/{sample}.fastq.gz'   # [-J 8] [--fast] [--ifexists skip]
git annex find --metadata column=value                       # extra columns become metadata
datalad containers-add NAME --url docker://quay.io/biocontainers/TOOL:TAG
datalad containers-run -n NAME -i <in> -o <out> "tool {inputs} > {outputs}"
datalad rerun --since=                    # replay ALL runs
datalad rerun --branch=verify --since= && git diff master..verify --stat
datalad rerun --script - --since=         # export commands as a script
datalad run --dry-run basic "cmd"
# braces in commands: awk '{{print $1}}'
```

## Under the hood
| DataLad | ≈ Git / git-annex |
|---------|-------------------|
| `create` | `git init` + `git annex init` + dataset ID |
| `save` | `git annex add` / `git add` + `git commit` |
| `clone` | `git clone` + `git annex init` |
| `get` / `drop` | `git annex get` / `drop` (+ install subdatasets) |
| `push` | `git push` + `git annex copy --to` |
| `update --how merge` | `git pull` + annex merge |
| subdataset | git submodule |

## Safety rules
1. **Don't use `text2git` for uncompressed sequence data** — use a size rule.
2. **Clean dataset before `datalad run`** (or `--explicit`).
3. **Declare every input** (`-i`), including index files (`'ref/genome.fa*'`).
4. **Raw data: never `--reckless`.** Only regenerable outputs may be dropped recklessly.
5. **Push to storage, not just GitHub** — GitHub holds no annexed content.
6. **Inputs are read-only subdatasets**; update them deliberately and save that change.
7. **Sensitive data:** follow your institution's rules; keep its Git side off public hosting.
8. Clean up practice data with `chmod -R u+w <dir> && rm -rf <dir>`.
