# DepositPages

**Your Zenodo records, live on the web, from one link.**

Zenodo keeps your work and gives it a DOI, but it offers an interactive .html file only as a download. DepositPages makes a free website on GitHub Pages from your records:

- every .html file in a record opens in the browser
- **every .zip can be looked into, on a phone too.** The reader sees the files inside, opens words, pictures and pages, saves one file or all of them, and can test every file against the list of checksums the zip carries
- every record gets a page with its description, files, checksums and citation
- a link you share shows the picture from the record
- it looks at Zenodo again every Monday, so a new version appears by itself
- **any visitor can check the copy.** A button downloads the page again, works out its checksum in the visitor's own browser, asks Zenodo for the one it holds, and says "The same" or "DIFFERENT"
- search engines and reference managers are told the title, authors, date, version and DOI; there is a BibTeX file for each record and a feed of new versions
- pages you have opened once open again with no signal
- a page **Unzip or check a file** does the same for files of your own. It shows the size and MD5 of each one, and compares them with a Zenodo record or with a list you paste. Nothing leaves the device

There is nothing to install, no account beyond GitHub and Zenodo, and no key.

## Only want to open a record? No site and no account needed

**[Open any Zenodo record](https://loialabsllc.github.io/depositpages/open/)**: paste a link or a DOI of any public record.

- Its .html pages run in your browser, on a phone too.
- Its zips can be looked into. From a very large one only the parts you ask for are fetched.
- Each page is set beside the checksum Zenodo lists before it opens. If it differs, it stays shut.
- A page has an address you can share or put in a paper: `https://loialabsllc.github.io/depositpages/open/#RECORD/FILE.html`, with the number of the record and the name of the file.

Your browser asks Zenodo itself; nothing passes through the site. A page runs shut in a frame, under a bar that says whose record it is.

## Three steps, from a phone or a computer

1. Press **Use this template**, then **Create a new repository**. Make it public.
2. In your new repository open **Settings**, **Pages**, and under **Source** choose **GitHub Actions**.
3. Open **Actions**, **Build the site from Zenodo**, **Run workflow**. Paste a link to any one of your records into the box and press the green button.

That is all. No file has to be edited. In a few minutes the run shows a green tick and the address of your site: about seven for a list of ninety records, less for a short one. On a phone use the browser for steps 1 and 2; step 3 also works in the GitHub app.

Every page fits a phone. **Share** opens the phone's own share sheet, and the site can be put on the home screen with its own icon.

## Settings, all optional, in `deposit.json`

| Line | What it does |
| --- | --- |
| `title`, `intro` | the words at the top of the site; the title can also be typed in the box |
| `for` | whose copy this is; it is filled in when you paste a link, so that a copy never shows somebody else's records |
| `leave_out` | record numbers you do not want on the site |
| `records` | only these records, instead of all of yours |
| `open_zips` | `false` leaves every zip a download |
| `open_any` | `true` puts the page **Open any Zenodo record** on your site; a new copy starts without it |
| `owner` | your Zenodo user number, instead of a link |
| `orcid` | every record that names this ORCID |
| `look_for` | words you never want to find in a description, for the list **Worth a look** |

## What it checks

A file is used only if it matches the checksum Zenodo lists. If anything goes wrong the build stops, says what and why, and the site that is up stays as it was. Scripts inside a description are dropped. `python3 tools/test_build_site.py` runs 49 tests; 17 of them are things that must be refused, kept off the site or reported.

It also reads your records over, and lists what a reader may trip over on Zenodo itself: no description, a blank left in ("DOI to be filled"), one title on two records, a description that belongs to another record, a file that is named but is nowhere. The list is in the run's summary, under **Worth a look**. It is a screen and not a verdict; it never stops a build and never goes on the site. The summary of a public repository can be read by anyone. `node tools/test_unzip.js` runs 19 on the unzip, against the zlib that comes with Node; ten must be refused or caught, among them 400 single flipped bits. Every file taken out of a zip is tested against the CRC-32 the zip holds for it. `tools/browser/check_button.js`, `check_unzip.js` and `check_open.js` press the buttons in a real browser at phone size, 4, 17 and 25 checks. The workflow **Check that a browser can read Zenodo**, run by hand, opens a real record in Chromium, Firefox and WebKit, the engine of Safari.

## Before you use it

- An .html file from your records runs on your site's address. List only records you trust.
- With `open_any` a visitor may open anybody's record on your site. Such a page runs shut in a frame and cannot reach your site, but nobody has looked at it. That is why it is off in a new copy.
- A page in a frame cannot keep things in the browser, and one that needs other files beside it may not run.
- Pages and zips over 25 MB stay downloads, and so do zips past 400 MB in all: a free site holds 1 GB.
- A zip locked with a password, or of the very large kind (zip64), is not opened.
- **Save all** appears where the browser allows it: into a folder, or through the phone's share sheet. Elsewhere save the files one by one.
- Zenodo is the record of origin. Do not switch this repository on under Zenodo, Settings, GitHub: that would make a second record of the same work.

## What is like it, and what is not

We looked before releasing this and found nothing that does the same. Zenodo's own GitHub link goes the other way, from a GitHub release to a Zenodo record. Software Heritage keeps software from Zenodo and lets you read the code, not run a page. zenodo_get, zenodo-dl and the uploaders move files to and from Zenodo. zenstats counts views and downloads. zenodo-html-export makes a table of a community's records, and lab-website-template builds a lab's site around a list of works. ZenodoZipDownloader takes single files out of a zip in a record, in Python. Several people build their own site by hand and link each DOI. We found no tool that opens deposited pages live, on a site of one's own or by a link alone, and lets the reader test them against the deposit. If you know of something closer, please open an issue and we will name it here.

## Your list

<!-- LIST -->
### Open live

- [Checking NASA in 3D: thirty-four interactive scenes for the paper "Checking NASA"](https://loialabsllc.github.io/depositpages/25513013/), DOI [10.5281/zenodo.25513013](https://doi.org/10.5281/zenodo.25513013)
- [Checking the Ancients in 3D](https://loialabsllc.github.io/depositpages/25557934/), DOI [10.5281/zenodo.25557934](https://doi.org/10.5281/zenodo.25557934)
- [Driving in Space in 3D: eighteen interactive scenes for absolute beginners](https://loialabsllc.github.io/depositpages/25567872/), DOI [10.5281/zenodo.25567872](https://doi.org/10.5281/zenodo.25567872)
- [Physics without calculus in 3D: twenty-one interactive scenes, from the on-ramp to orbit to the spiral of fifths](https://loialabsllc.github.io/depositpages/25561235/), DOI [10.5281/zenodo.25561235](https://doi.org/10.5281/zenodo.25561235)
- [Rocket limits in 3D: nine interactive scenes on a dip that every edge check misses, and how a proof covers the whole box](https://loialabsllc.github.io/depositpages/25607918/), DOI [10.5281/zenodo.25607918](https://doi.org/10.5281/zenodo.25607918)
- [The six-variable cube in 3D: nineteen interactive scenes for three papers on the Dumont–Foata polynomials](https://loialabsllc.github.io/depositpages/25559413/), DOI [10.5281/zenodo.25559413](https://doi.org/10.5281/zenodo.25559413)
- [The star in 3D: fifteen interactive scenes on the Star of Bethlehem and numbers in Scripture](https://loialabsllc.github.io/depositpages/25609923/), DOI [10.5281/zenodo.25609923](https://doi.org/10.5281/zenodo.25609923)

### Papers

- [A Calculus-Free Lean 4 Formalization of Eventual Total Positivity and Quantitative Log-Derivative Bounds for Negative-Support Jacobi Chains](https://loialabsllc.github.io/depositpages/24761104/), DOI [10.5281/zenodo.24761104](https://doi.org/10.5281/zenodo.24761104)
- [A monotonicity property of the six-variable Dumont–Foata polynomials: certificates, proofs and computations](https://loialabsllc.github.io/depositpages/23827461/), DOI [10.5281/zenodo.23827461](https://doi.org/10.5281/zenodo.23827461)
- [Asymptotics of centered inverse-binomial moments: regimes, bounds and open questions (working note)](https://loialabsllc.github.io/depositpages/23489287/), DOI [10.5281/zenodo.23489287](https://doi.org/10.5281/zenodo.23489287)
- [Bridging the Tech Gap: One Exact Check from Pencil and Paper to CPUs, GPUs and a Prototype Exact Processor](https://loialabsllc.github.io/depositpages/24934381/), DOI [10.5281/zenodo.24934381](https://doi.org/10.5281/zenodo.24934381)
- [C engine results: all large-k certificates for the six-variable Dumont–Foata monotonicity theorem reproduced exactly on a second machine (k = 21–51)](https://loialabsllc.github.io/depositpages/23891157/), DOI [10.5281/zenodo.23891157](https://doi.org/10.5281/zenodo.23891157)
- [Census Air-Import Audit: Rare Materials, Chemicals and DFARS](https://loialabsllc.github.io/depositpages/25021278/), DOI [10.5281/zenodo.25021278](https://doi.org/10.5281/zenodo.25021278)
- [Centered inverse-binomial moments: polynomial decomposition, continuous dual Hahn moments, and non-holonomicity](https://loialabsllc.github.io/depositpages/23325628/), DOI [10.5281/zenodo.23325628](https://doi.org/10.5281/zenodo.23325628)
- [Certificates as Data: Exact Minimisers of Two Residual Objectives](https://loialabsllc.github.io/depositpages/24941836/), DOI [10.5281/zenodo.24941836](https://doi.org/10.5281/zenodo.24941836)
- [Certified Algebra: Exact Checks from Pencil to AI](https://loialabsllc.github.io/depositpages/24817879/), DOI [10.5281/zenodo.24817879](https://doi.org/10.5281/zenodo.24817879)
- [Checking NASA: exact checks on public space data](https://loialabsllc.github.io/depositpages/25021196/), DOI [10.5281/zenodo.25021196](https://doi.org/10.5281/zenodo.25021196)
- [Checking published numbers exactly: reactor periods, molecular spectra, rocket stability and reported means](https://loialabsllc.github.io/depositpages/24941932/), DOI [10.5281/zenodo.24941932](https://doi.org/10.5281/zenodo.24941932)
- [Checking the Ancients: an exact-arithmetic audit of claims about ancient mathematics, calendars and scripts](https://loialabsllc.github.io/depositpages/24520617/), DOI [10.5281/zenodo.24520617](https://doi.org/10.5281/zenodo.24520617)
- [Checking the Palomar transients: exact arithmetic on the nuclear-test, Earth-shadow and alignment statistics of the VASCO studies](https://loialabsllc.github.io/depositpages/24519754/), DOI [10.5281/zenodo.24519754](https://doi.org/10.5281/zenodo.24519754)
- [Checking the Patterns](https://loialabsllc.github.io/depositpages/24833270/), DOI [10.5281/zenodo.24833270](https://doi.org/10.5281/zenodo.24833270)
- [Cleared-Denominator Padé-Bernstein Certificates in Lean 4 for Powered-Descent Thrust-Acceleration Dispersion Boxes](https://loialabsllc.github.io/depositpages/24760978/), DOI [10.5281/zenodo.24760978](https://doi.org/10.5281/zenodo.24760978)
- [Closed-Form Free Cumulants and Sharp ⊞-Infinite Divisibility Phase Duality in the Planar Quartic One-Matrix Model](https://loialabsllc.github.io/depositpages/24534520/), DOI [10.5281/zenodo.24534520](https://doi.org/10.5281/zenodo.24534520)
- [Continued-fraction certificates for Sokal's Conjecture 2: what is excluded and what is open](https://loialabsllc.github.io/depositpages/24342236/), DOI [10.5281/zenodo.24342236](https://doi.org/10.5281/zenodo.24342236)
- [Exact Algebra in Place of Calculus: What Can Be Replaced, Why, and Where It Stops](https://loialabsllc.github.io/depositpages/24825037/), DOI [10.5281/zenodo.24825037](https://doi.org/10.5281/zenodo.24825037)
- [Exact Checks Against Floating-Point Tools: Two Registered Head-to-Head Studies](https://loialabsllc.github.io/depositpages/25026184/), DOI [10.5281/zenodo.25026184](https://doi.org/10.5281/zenodo.25026184)
- [Exact Hardware Release: Certified Multi-Output Boolean Synthesis (Serpynt HW-v4), a 64-Lane Tri-Mode Systolic RNS Accelerator, and the Verified Engines Catalog](https://loialabsllc.github.io/depositpages/24540314/), DOI [10.5281/zenodo.24540314](https://doi.org/10.5281/zenodo.24540314)
- [Exact rational certificates in Lean 4 and a Meixner–Pollaczek moment representation](https://loialabsllc.github.io/depositpages/24409973/), DOI [10.5281/zenodo.24409973](https://doi.org/10.5281/zenodo.24409973)
- [Exact-Rational Hankel Positivity Checks Across Five Domains: Ten Verification Bundles, Algebraic Boundary Projections, and What Remains Open](https://loialabsllc.github.io/depositpages/24534895/), DOI [10.5281/zenodo.24534895](https://doi.org/10.5281/zenodo.24534895)
- [Folded lengths of planar random walks and Hamburger moment sequences: a test that works one way](https://loialabsllc.github.io/depositpages/24517537/), DOI [10.5281/zenodo.24517537](https://doi.org/10.5281/zenodo.24517537)
- [Franel polynomials as moment sequences: where they fail](https://loialabsllc.github.io/depositpages/24410975/), DOI [10.5281/zenodo.24410975](https://doi.org/10.5281/zenodo.24410975)
- [G\_δ \< 0 on the whole cube: standalone argument for every k ≥ 4, and for k = 3 when α ≥ 1/10](https://loialabsllc.github.io/depositpages/24424875/), DOI [10.5281/zenodo.24424875](https://doi.org/10.5281/zenodo.24424875)
- [Hagihara's Example 3.7 below α: exact witnesses that the sequence is not positive](https://loialabsllc.github.io/depositpages/24863402/), DOI [10.5281/zenodo.24863402](https://doi.org/10.5281/zenodo.24863402)
- [Hankel failure sizes for the zeta(2) Apéry polynomials](https://loialabsllc.github.io/depositpages/24421504/), DOI [10.5281/zenodo.24421504](https://doi.org/10.5281/zenodo.24421504)
- [Hankel positivity of row polynomials of column-weight triangles: a necessary condition from the top degree](https://loialabsllc.github.io/depositpages/24332238/), DOI [10.5281/zenodo.24332238](https://doi.org/10.5281/zenodo.24332238)
- [How Surprising Is a Match? The Look-Elsewhere Count for 137, Worked by Hand](https://loialabsllc.github.io/depositpages/24659996/), DOI [10.5281/zenodo.24659996](https://doi.org/10.5281/zenodo.24659996)
- [Law B: where the Dumont–Foata ratios stop decreasing near a face of the cube](https://loialabsllc.github.io/depositpages/24410465/), DOI [10.5281/zenodo.24410465](https://doi.org/10.5281/zenodo.24410465)
- [Magnet Motors: Why a Closed Loop Does No Work, Worked by Hand](https://loialabsllc.github.io/depositpages/24659634/), DOI [10.5281/zenodo.24659634](https://doi.org/10.5281/zenodo.24659634)
- [Monotonicity thresholds for the six-variable Dumont–Foata ratios](https://loialabsllc.github.io/depositpages/24423913/), DOI [10.5281/zenodo.24423913](https://doi.org/10.5281/zenodo.24423913)
- [One reuse of a Winternitz key: the exact chance of a forgery](https://loialabsllc.github.io/depositpages/24886914/), DOI [10.5281/zenodo.24886914](https://doi.org/10.5281/zenodo.24886914)
- [Physics Without Calculus: One Family, Two Gaps](https://loialabsllc.github.io/depositpages/24816136/), DOI [10.5281/zenodo.24816136](https://doi.org/10.5281/zenodo.24816136)
- [PropCert: exact-rational throttle-envelope certificates checked in Lean 4, with portable C99 checkers](https://loialabsllc.github.io/depositpages/24760865/), DOI [10.5281/zenodo.24760865](https://doi.org/10.5281/zenodo.24760865)
- [Proteins and Peptides Under Exact Checks: Codon Counts, Levinthal's Number and the 037 Claim](https://loialabsllc.github.io/depositpages/24658318/), DOI [10.5281/zenodo.24658318](https://doi.org/10.5281/zenodo.24658318)
- [Quantitative Log-Derivative Bounds and Eventual TP2 for Tridiagonal Moment Sequences Over Ordered Fields](https://loialabsllc.github.io/depositpages/24654776/), DOI [10.5281/zenodo.24654776](https://doi.org/10.5281/zenodo.24654776)
- [Radiation Pressure in a Closed Cavity: Worked by Hand](https://loialabsllc.github.io/depositpages/24660173/), DOI [10.5281/zenodo.24660173](https://doi.org/10.5281/zenodo.24660173)
- [The AES S-box Needs Exactly 221 Product Terms: A Proof Checked Without a Solver, Worked by Hand](https://loialabsllc.github.io/depositpages/24657128/), DOI [10.5281/zenodo.24657128](https://doi.org/10.5281/zenodo.24657128)
- [The Apéry polynomials as Hamburger and Stieltjes moment sequences](https://loialabsllc.github.io/depositpages/24331815/), DOI [10.5281/zenodo.24331815](https://doi.org/10.5281/zenodo.24331815)
- [The Dumont-Foata Shift Identity Holds for Every n: A Proof Worked by Hand](https://loialabsllc.github.io/depositpages/24656901/), DOI [10.5281/zenodo.24656901](https://doi.org/10.5281/zenodo.24656901)
- [The four faces of the Dumont–Foata cube: the first failure lies below the corner threshold for every k](https://loialabsllc.github.io/depositpages/24517068/), DOI [10.5281/zenodo.24517068](https://doi.org/10.5281/zenodo.24517068)
- [The Periodic Table Under Exact Checks: Shell Counts, the Filling Rule and the 137 Limit, Worked by Hand](https://loialabsllc.github.io/depositpages/24657290/), DOI [10.5281/zenodo.24657290](https://doi.org/10.5281/zenodo.24657290)
- [The sums Σ\_k C(n,k)³ x^k are Hamburger moment sequences only at x = 0 and x = 1](https://loialabsllc.github.io/depositpages/24455421/), DOI [10.5281/zenodo.24455421](https://doi.org/10.5281/zenodo.24455421)
- [What is checked in Lean 4: code and logs](https://loialabsllc.github.io/depositpages/24950426/), DOI [10.5281/zenodo.24950426](https://doi.org/10.5281/zenodo.24950426)
- [What is checked in Lean 4: the closing record for the corner threshold and the cube theorem](https://loialabsllc.github.io/depositpages/24950484/), DOI [10.5281/zenodo.24950484](https://doi.org/10.5281/zenodo.24950484)
- [Which Sequences Fold? The 2D HP Lattice Model, Enumerated Exactly](https://loialabsllc.github.io/depositpages/24659344/), DOI [10.5281/zenodo.24659344](https://doi.org/10.5281/zenodo.24659344)

### Code, data and more

- [A monotonicity property of the six-variable Dumont–Foata polynomials, version 7: programs and logs](https://loialabsllc.github.io/depositpages/24900833/), DOI [10.5281/zenodo.24900833](https://doi.org/10.5281/zenodo.24900833)
- [Bridging the Tech Gap: code and data record](https://loialabsllc.github.io/depositpages/24934315/), DOI [10.5281/zenodo.24934315](https://doi.org/10.5281/zenodo.24934315)
- [Census Air-Import Audit: code and run notes](https://loialabsllc.github.io/depositpages/25021240/), DOI [10.5281/zenodo.25021240](https://doi.org/10.5281/zenodo.25021240)
- [Certificates as Data: code record](https://loialabsllc.github.io/depositpages/24941622/), DOI [10.5281/zenodo.24941622](https://doi.org/10.5281/zenodo.24941622)
- [Certified Algebra: Exact Checks from Pencil to AI (code record)](https://loialabsllc.github.io/depositpages/24817918/), DOI [10.5281/zenodo.24817918](https://doi.org/10.5281/zenodo.24817918)
- [Checking NASA: exact checks on public space data. Code and run notes](https://loialabsllc.github.io/depositpages/25021132/), DOI [10.5281/zenodo.25021132](https://doi.org/10.5281/zenodo.25021132)
- [Checking published numbers exactly: code and logs](https://loialabsllc.github.io/depositpages/24942003/), DOI [10.5281/zenodo.24942003](https://doi.org/10.5281/zenodo.24942003)
- [Checking the Ancients: check scripts and claims ledger](https://loialabsllc.github.io/depositpages/24520554/), DOI [10.5281/zenodo.24520554](https://doi.org/10.5281/zenodo.24520554)
- [Checking the Palomar transients: code record](https://loialabsllc.github.io/depositpages/24520237/), DOI [10.5281/zenodo.24520237](https://doi.org/10.5281/zenodo.24520237)
- [Checking the Patterns: code record](https://loialabsllc.github.io/depositpages/24836694/), DOI [10.5281/zenodo.24836694](https://doi.org/10.5281/zenodo.24836694)
- [Code and data for version 4 Asymptotics of centered inverse-binomial moments: regimes, bounds and open questions](https://loialabsllc.github.io/depositpages/24431533/), DOI [10.5281/zenodo.24431533](https://doi.org/10.5281/zenodo.24431533)
- [Code and verification record for "Quantitative Log-Derivative Bounds and Eventual TP2 for Tridiagonal Moment Sequences Over Ordered Fields"](https://loialabsllc.github.io/depositpages/24650544/), DOI [10.5281/zenodo.24650544](https://doi.org/10.5281/zenodo.24650544)
- [Code record for "Folded lengths of planar random walks and Hamburger moment sequences": programs and logs](https://loialabsllc.github.io/depositpages/24517464/), DOI [10.5281/zenodo.24517464](https://doi.org/10.5281/zenodo.24517464)
- [Code record for "The four faces of the Dumont–Foata cube": programs, pre-registrations and logs](https://loialabsllc.github.io/depositpages/24513867/), DOI [10.5281/zenodo.24513867](https://doi.org/10.5281/zenodo.24513867)
- [Continued-fraction certificates for Sokal's Conjecture 2: code and data](https://loialabsllc.github.io/depositpages/24342487/), DOI [10.5281/zenodo.24342487](https://doi.org/10.5281/zenodo.24342487)
- [Driving in Space for Absolute Beginners: A Certified Algebra Field Manual](https://loialabsllc.github.io/depositpages/24831545/), DOI [10.5281/zenodo.24831545](https://doi.org/10.5281/zenodo.24831545)
- [Driving in Space for Absolute Beginners: code record](https://loialabsllc.github.io/depositpages/24945694/), DOI [10.5281/zenodo.24945694](https://doi.org/10.5281/zenodo.24945694)
- [Exact Checks Against Floating-Point Tools: code and logs](https://loialabsllc.github.io/depositpages/25026210/), DOI [10.5281/zenodo.25026210](https://doi.org/10.5281/zenodo.25026210)
- [Exact rational certificates in Lean 4 and a Meixner–Pollaczek moment representation: code and data](https://loialabsllc.github.io/depositpages/24409917/), DOI [10.5281/zenodo.24409917](https://doi.org/10.5281/zenodo.24409917)
- [Franel polynomials as moment sequences: where they fail: code and data](https://loialabsllc.github.io/depositpages/24410967/), DOI [10.5281/zenodo.24410967](https://doi.org/10.5281/zenodo.24410967)
- [G\_δ \< 0 on the whole cube: standalone argument for every k ≥ 4, and for k = 3 when α ≥ 1/10: code and data](https://loialabsllc.github.io/depositpages/24424691/), DOI [10.5281/zenodo.24424691](https://doi.org/10.5281/zenodo.24424691)
- [Hagihara's Example 3.7 below α: code and logs](https://loialabsllc.github.io/depositpages/24863384/), DOI [10.5281/zenodo.24863384](https://doi.org/10.5281/zenodo.24863384)
- [Hankel failure sizes for the zeta(2) Apéry polynomials: code and data](https://loialabsllc.github.io/depositpages/24421334/), DOI [10.5281/zenodo.24421334](https://doi.org/10.5281/zenodo.24421334)
- [Hankel positivity of row polynomials of column-weight triangles: code and data](https://loialabsllc.github.io/depositpages/24332211/), DOI [10.5281/zenodo.24332211](https://doi.org/10.5281/zenodo.24332211)
- [Interval-arithmetic bounds for the Taylor-remainder constants of a uniform expansion of centred inverse-binomial moments (Theorem U, K = 1, 2): computer-verified, conditional, unreviewed](https://loialabsllc.github.io/depositpages/24426088/), DOI [10.5281/zenodo.24426088](https://doi.org/10.5281/zenodo.24426088)
- [Law B: where the Dumont–Foata ratios stop decreasing near a face of the cube: code and data](https://loialabsllc.github.io/depositpages/24410456/), DOI [10.5281/zenodo.24410456](https://doi.org/10.5281/zenodo.24410456)
- [Lean 4 formalization and exact-rational verification suite for eventual TP2 and family F3 (code, version 5)](https://loialabsllc.github.io/depositpages/24761069/), DOI [10.5281/zenodo.24761069](https://doi.org/10.5281/zenodo.24761069)
- [Lean 4 Pade-Bernstein dispersion-box certificates and exact-rational verification suite (code, version 5)](https://loialabsllc.github.io/depositpages/24760949/), DOI [10.5281/zenodo.24760949](https://doi.org/10.5281/zenodo.24760949)
- [Monotonicity thresholds for the six-variable Dumont–Foata ratios: code and data](https://loialabsllc.github.io/depositpages/24423810/), DOI [10.5281/zenodo.24423810](https://doi.org/10.5281/zenodo.24423810)
- [One reuse of a Winternitz key: code and logs](https://loialabsllc.github.io/depositpages/24886922/), DOI [10.5281/zenodo.24886922](https://doi.org/10.5281/zenodo.24886922)
- [Physics Without Calculus: code and logs](https://loialabsllc.github.io/depositpages/24816710/), DOI [10.5281/zenodo.24816710](https://doi.org/10.5281/zenodo.24816710)
- [PropCert: exact-rational throttle-envelope certificates checked in Lean 4, with portable C99 checkers and a hardware-in-the-loop protocol (code, version 1)](https://loialabsllc.github.io/depositpages/24760790/), DOI [10.5281/zenodo.24760790](https://doi.org/10.5281/zenodo.24760790)
- [The Apéry polynomials as moment sequences: code, registrations and data](https://loialabsllc.github.io/depositpages/24331681/), DOI [10.5281/zenodo.24331681](https://doi.org/10.5281/zenodo.24331681)
- [The sums Σ\_k C(n,k)³ x^k are Hamburger moment sequences only at x = 0 and x = 1: code, certificate and logs](https://loialabsllc.github.io/depositpages/24455300/), DOI [10.5281/zenodo.24455300](https://doi.org/10.5281/zenodo.24455300)
- [Verification bundles for "Exact-Rational Hankel Positivity Checks Across Five Domains" (all ten, with a replay script)](https://loialabsllc.github.io/depositpages/24536679/), DOI [10.5281/zenodo.24536679](https://doi.org/10.5281/zenodo.24536679)
- [Verification code for "Closed-Form Free Cumulants and Sharp ⊞-Infinite Divisibility Phase Duality in the Planar Quartic One-Matrix Model"](https://loialabsllc.github.io/depositpages/24534464/), DOI [10.5281/zenodo.24534464](https://doi.org/10.5281/zenodo.24534464)
- [Worked-by-Hand Notes, 26 November 2026: Check Scripts, Logs and Replay Kits](https://loialabsllc.github.io/depositpages/24654975/), DOI [10.5281/zenodo.24654975](https://doi.org/10.5281/zenodo.24654975)

<!-- /LIST -->

Made by Loia Labs LLC. MIT licence, see LICENSE. Not connected with Zenodo, CERN or GitHub.
