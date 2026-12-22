# Chapter epigraphs: chapter file name -> (quote, attribution).  Edit or delete freely; rebuild with ./build.sh.
# Checked against web sources (see the summary in the commit message); remaining caveats are noted per quote below.
# Torvalds: dated via secondary sources (lkml.org/lkml/2000/8/25/132), original message not opened.
# Lao Tzu: the popular wording is a loose translation (Chinese: a journey of a thousand li starts beneath one's feet).
# Donne: the sentence continues ", a part of the main"; Pope: 1711 spelling is "Humane".
EPIGRAPHS = {
    "getting-started": ("Talk is cheap. Show me the code.",
                        "Linus Torvalds, linux-kernel mailing list, 25 August 2000"),
    "lesson-01": ("A journey of a thousand miles begins with a single step.",
                  "Lao Tzu, Tao Te Ching, ch. 64 (traditional English rendering)"),
    "lesson-02": ("Those who cannot remember the past are condemned to repeat it.",
                  "George Santayana, The Life of Reason, 1905"),
    "lesson-03": ("To err is human; to forgive, divine.",
                  "Alexander Pope, An Essay on Criticism, 1711"),
    "lesson-04": ("Two roads diverged in a wood, and I— I took the one less traveled by, "
                  "and that has made all the difference.",
                  "Robert Frost, The Road Not Taken, 1916"),
    "lesson-05": ("Let us never negotiate out of fear. But let us never fear to negotiate.",
                  "John F. Kennedy, Inaugural Address, 20 January 1961"),
    "lesson-06": ("He who lights his taper at mine, receives light without darkening me.",
                  "Thomas Jefferson, letter to Isaac McPherson, 13 August 1813"),
    "lesson-07": ("If I have seen further it is by standing on the shoulders of giants.",
                  "Isaac Newton, letter to Robert Hooke, 5 February 1675/6"),
    "lesson-08": ("Civilization advances by extending the number of important operations "
                  "which we can perform without thinking about them.",
                  "Alfred North Whitehead, An Introduction to Mathematics, 1911"),
    "annex-lesson-01": ("A map is not the territory \u2026",
                        "Alfred Korzybski, Science and Sanity, 1933"),
    "annex-lesson-02": ("Lots of copies keep stuff safe.",
                        "Motto of the LOCKSS Program, Stanford Libraries"),
    "annex-lesson-03": ("\u0414\u043e\u0432\u0435\u0440\u044f\u0439, \u043d\u043e \u043f\u0440\u043e\u0432\u0435\u0440\u044f\u0439.\nTrust, but verify.",
                        "Russian proverb; Ronald Reagan learned it from Suzanne Massie"),
    "annex-lesson-04": ("The core guiding principle is simple: Someone unfamiliar with your project should be able "
                        "to look at your computer files and understand in detail what you did and why.",
                        "William Stafford Noble, PLoS Computational Biology, 2009"),
    "dl-lesson-01": [
        ("The first principle is that you must not fool yourself \u2014 and you are the easiest person to fool.",
         "Richard P. Feynman, Cargo Cult Science, Caltech commencement address, 1974"),
        ("For every result, keep track of how it was produced.",
         "Sandve, Nekrutenko, Taylor and Hovig, Ten Simple Rules for Reproducible Computational Research, "
         "PLoS Computational Biology, 2013 (Rule 1)"),
    ],
    "dl-lesson-02": ("An article about computational science in a scientific publication is not the scholarship itself, "
                     "it is merely advertising of the scholarship. The actual scholarship is the complete software "
                     "development environment and the complete set of instructions which generated the figures.",
                     "Buckheit and Donoho, WaveLab and Reproducible Research, 1995 (distilling Jon Claerbout)"),
    "dl-lesson-03": ("Weniger, aber besser.\nLess, but better.",
                     "Dieter Rams, design motto and title of his book Weniger, aber besser"),
    "dl-lesson-04": ("Make each program do one thing well.",
                     "M. D. McIlroy, E. N. Pinson and B. A. Tague, Foreword, Bell System Technical Journal, 1978"),
    "dl-lesson-05": ("As open as possible, as closed as necessary.",
                     "European Commission, Horizon 2020 Guidelines on FAIR Data Management"),
    "dl-lesson-06": ("Use tools in preference to unskilled help to lighten a programming task.",
                     "M. D. McIlroy, E. N. Pinson and B. A. Tague, Foreword, Bell System Technical Journal, 1978"),
    "sm-lesson-01": ("Simplify, simplify.",
                     "Henry David Thoreau, Walden, 1854"),
    "sm-lesson-02": ("Every piece of knowledge must have a single, unambiguous, authoritative representation within a system.",
                     "Andrew Hunt and David Thomas, The Pragmatic Programmer, 1999 (the DRY principle)"),
    "sm-lesson-03": ("Config varies substantially across deploys, code does not.",
                     "The Twelve-Factor App, III. Config"),
    "sm-lesson-04": ("You can\u2019t trust code that you did not totally create yourself.",
                     "Ken Thompson, Reflections on Trusting Trust, 1984 (Turing Award lecture)"),
    "sm-lesson-05": ("A distributed system is one in which the failure of a computer you didn\u2019t even know existed can render your own computer unusable.",
                     "Leslie Lamport, email to a DEC SRC bulletin board, 28 May 1987"),
    "fair-lesson-01": ("Good data management is not a goal in itself, but rather is the key conduit leading to knowledge discovery and innovation.",
                       "Mark D. Wilkinson et al., The FAIR Guiding Principles for scientific data management and stewardship, Scientific Data, 2016"),
    "fair-lesson-02": ("Given enough eyeballs, all bugs are shallow.",
                       "Eric S. Raymond, The Cathedral and the Bazaar, 1999 (\u201cLinus\u2019s Law\u201d)"),
    "annex-intro": [
        ("Git\u2019s man page calls it \u201ca stupid content tracker\u201d. With git-annex, git is instead "
         "\u201ca stupid filename and metadata tracker\u201d.",
         "Joey Hess, git-annex documentation, \u201chow it works\u201d"),
        ("It is not the man who has too little, but the man who craves more, that is poor.",
         "Seneca, Letters to Lucilius, Letter 2 (translated by R. M. Gummere)"),
    ],
}
