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

## Three steps, from a phone or a computer

1. Press **Use this template**, then **Create a new repository**. Make it public.
2. In your new repository open **Settings**, **Pages**, and under **Source** choose **GitHub Actions**.
3. Open **Actions**, **Build the site from Zenodo**, **Run workflow**. Paste a link to any one of your records into the box and press the green button.

That is all. No file has to be edited. In a minute or two the run shows a green tick and the address of your site. On a phone use the browser for steps 1 and 2; step 3 also works in the GitHub app.

Every page fits a phone. **Share** opens the phone's own share sheet, and the site can be put on the home screen with its own icon.

## Settings, all optional, in `deposit.json`

| Line | What it does |
| --- | --- |
| `title`, `intro` | the words at the top of the site; the title can also be typed in the box |
| `for` | whose copy this is; it is filled in when you paste a link, so that a copy never shows somebody else's records |
| `leave_out` | record numbers you do not want on the site |
| `records` | only these records, instead of all of yours |
| `open_zips` | `false` leaves every zip a download |
| `owner` | your Zenodo user number, instead of a link |
| `orcid` | every record that names this ORCID |

## What it checks

A file is used only if it matches the checksum Zenodo lists. If anything goes wrong the build stops, says what and why, and the site that is up stays as it was. Scripts inside a description are dropped. `python3 tools/test_build_site.py` runs 39 tests; eleven of them are things that must be refused. `node tools/test_unzip.js` runs 15 on the unzip, against the zlib that comes with Node; eight must be refused or caught, among them 400 single flipped bits. Every file taken out of a zip is tested against the CRC-32 the zip holds for it. `tools/browser/check_button.js` and `tools/browser/check_unzip.js` press the buttons in a real browser at phone size, 4 and 17 checks.

## Before you use it

- An .html file from your records runs on your site's address. List only records you trust.
- Pages and zips over 25 MB stay downloads, and so do zips past 400 MB in all: a free site holds 1 GB.
- A zip locked with a password, or of the very large kind (zip64), is not opened.
- **Save all** appears where the browser allows it: into a folder, or through the phone's share sheet. Elsewhere save the files one by one.
- Zenodo is the record of origin. Do not switch this repository on under Zenodo, Settings, GitHub: that would make a second record of the same work.

## What is like it, and what is not

We looked before releasing this and found nothing that does the same. Zenodo's own GitHub link goes the other way, from a GitHub release to a Zenodo record. Software Heritage keeps software from Zenodo and lets you read the code, not run a page. zenodo_get, zenodo-dl and the uploaders move files to and from Zenodo. zenstats counts views and downloads. Several people build their own site by hand and link each DOI. We found no tool that opens deposited pages live and lets the reader test them against the deposit. If you know of something closer, please open an issue and we will name it here.

## Your list

<!-- LIST -->
The list appears here after the first build.
<!-- /LIST -->

Made by Loia Labs LLC. MIT licence, see LICENSE. Not connected with Zenodo, CERN or GitHub.
