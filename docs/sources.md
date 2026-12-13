# Sources and versions

## 1. Flight records (the data)

BTS TranStats, **Reporting Carrier On-Time Performance (1987-present)**, prezipped monthly files. The URL pattern is
`https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_{M}.zip`
(downloaded with `download.py`). Each ZIP holds one flight-record CSV and `readme.html`. HTTP Last-Modified is the server's own header. Each file was last modified near the release of the ATCR issue that publishes that month, which is the release BTS describes ("raw data are made available to the public at the time the Air Travel Consumer Report is released", TranStats delay-cause page). No later revision was served.

| Month | Rows | Zip bytes | Last-Modified (server) | sha256 |
| --- | ---: | ---: | --- | --- |
| 2025-01 | 539,747 | 27,108,664 | Thu, 08 May 2025 14:59:27 GMT | `868387dcedaef1b8d8392e608e642219fde50d594c3cf2094aec858167629ccf` |
| 2025-02 | 504,884 | 25,302,583 | Wed, 28 May 2025 14:22:03 GMT | `12dc8dbdb3c8b3c20d4c00a8b188196ae202f781a8760871ae502a9c733d0ecd` |
| 2025-03 | 600,872 | 30,544,825 | Wed, 18 Jun 2025 14:37:56 GMT | `9c80fbc2112cdbf3f0613ec2001ba019b3ad75511cd69657080736e7eda9cef4` |
| 2025-04 | 583,950 | 29,369,186 | Wed, 09 Jul 2025 14:33:36 GMT | `f3718431e988e2afd53a1714dfca37f67355b6fc06b02eb506bffa39300d608c` |
| 2025-05 | 605,648 | 30,830,593 | Mon, 11 Aug 2025 14:35:30 GMT | `17c3419d7169b313b2bc8ddd3fd57e1e2d4d959c35f2da17f6a5610d4bac7d63` |
| 2025-06 | 611,575 | 31,131,411 | Thu, 11 Sep 2025 14:35:32 GMT | `087b75e4e059516ca1181e58955d062f341933adb2706e5b2404ed10c9ecbdc6` |
| 2025-07 | 631,428 | 32,208,704 | Tue, 14 Oct 2025 14:36:20 GMT | `74309a3a734d5104b4c212390c06eb3acacff15124b9cea49ba7d69a609a0d19` |
| 2025-08 | 602,378 | 30,864,245 | Fri, 12 Dec 2025 13:35:36 GMT | `405668b8a807266236a635efbc1e9364abfb756db1a5c895e45abc9c7b7684f1` |
| 2025-09 | 562,439 | 28,151,630 | Fri, 12 Dec 2025 13:36:50 GMT | `adc722b1c14944451b20ddcdbeec69bbc092310ab8044f758b8f4b82fde8d017` |
| 2025-10 | 605,844 | 30,723,803 | Tue, 13 Jan 2026 14:50:17 GMT | `05d14d3fd67fa3e04b97c4d6bc7386f4a6c1cda13d2506cf0e9f0a6c620ed111` |
| 2025-11 | 570,550 | 28,847,755 | Tue, 10 Feb 2026 13:16:23 GMT | `6d5b68eea3ebb25f3cb2843e701a6c809b5455301b3bbd7802a20d522ed770c8` |
| 2025-12 | 582,304 | 30,337,431 | Fri, 20 Mar 2026 12:51:57 GMT | `a2af96d186bc9997fef47382b8589198281c9a722286d88f30032af8ee7dcd0f` |

Machine-readable copy: `sources.json`. The August and September 2025 files share one date (12 Dec 2025). That fits the delayed release of those two ATCR issues, which came out together in December 2025, after the autumn 2025 federal shutdown.

## 2. Official controls and documentation

The direct DOT and BTS document URLs returned HTTP 403 for scripted downloads. The files were fetched from the Internet Archive's raw captures of the same government URLs (`https://web.archive.org/web/<timestamp>id_/<government URL>`). See `fetch_docs.sh` and `docs/atcr_snapshots.txt` for the URLs and capture timestamps. The SHA-256 hashes identify the exact files. Current government URLs may serve different bytes.

**Air Travel Consumer Report (DOT Office of Aviation Consumer Protection).** Controlling issue per data month: the latest revision available.

| Data month | Issue (file name on transportation.gov) | Government URL folder | sha256 |
| --- | --- | --- | --- |
| 2025-01 | March 2025 ATCR January Data revised 5-9-2025.pdf (supersedes the unrevised issue) | `/sites/dot.gov/files/2025-05/` | `0793171b0faf18b12ce44df56ca8efe9d7f4eb0d9b7f140edc1a8a3cc6679cc9` |
| 2025-02 | April 2025 ATCR February data.pdf | `2025-05/` | `a10f7b8c6af77ed59bf76278ea3078f83b3b440a3fda16e5eb93d8a37c00e6a1` |
| 2025-03 | May 2025 ATCR March Data_0.pdf | `2025-06/` | `57b4df99ee0c2604fea7a6928347ab0d4f52d030bc20645a15dcf5ca0368ea8d` |
| 2025-04 | June 2025 ATCR - April Data.pdf | `2025-07/` | `00cda0717b6f728966dcdfd8609b3aa23ec18cad87d73d546821ce08f6f617ac` |
| 2025-05 | July 2025 ATCR.pdf | `2025-08/` | `d2c7843959309013fe4ea4847e441d0cfab1765e4e0be10e770f4541ecd607b9` |
| 2025-06 | August 2025 ATCR - June 2025 and Jan-Jun Data.pdf (a second file, "- June Data", has identical Table 7A) | `2025-09/` | `135c34af19db49123df5b4ae8a1b8376829eeae5447ad7506d180a65ec7a05bb` |
| 2025-07 | September 2025 ATCR.pdf | `2025-10/` | `01c5b0f15d83d9ec4580ec587b1c13dad3a62dc6521ac154c6de2cff091604ae` |
| 2025-08 | October 2025 ATCR Revised 12152025.pdf (supersedes the unrevised issue) | `2025-12/` | `ca3be37cf762c4ffe26de905b3c4342959a4d969687cf857b872c6fbab0b70d7` |
| 2025-09 | November 2025 ATCR.pdf | `2025-12/` | `b93e07ec22402d0127eaa0a928cc27d6a760f871c6b2cfe0d349cbbf50dcd8e8` |
| 2025-10 | December 2025 ATCR.pdf | `2026-01/` | `47e984db8d474d58c723fe0583cc01bcd3fcc0be7c5d9305ec04cbe3195b954a` |
| 2025-11 | January 2026 ATCR revised.pdf (supersedes the unrevised issue; one Table 7A cell changed) | `2026-02/` | `2c8f54a739807456812ba924f82d8831764927372571e6fe0ae2c7cef23512f4` |
| 2025-12 | February  2026 ATCR.pdf (two spaces in the file name, as on the site) | `2026-03/` | `1c06fd71d49e8e4b7b879721f83b8795dff3eb23d327bb080553337d90a83d53` |

Full URL = `https://www.transportation.gov/sites/dot.gov/files/<folder><file name with spaces as %20>`; `controls.json` carries each one.

**BTS Technical Reporting Directive #39, On-Time Performance** (issued 2024-12-03, effective 2025-01-01, 34 pages):
`https://www.bts.gov/sites/bts.dot.gov/files/2024-12/Technical%20Directive%20No%20%2039%20On-Time%202025.pdf`, capture 2025-02-03, sha256 `b363001427798a66d6de67f99a9cf63cb1b6bb3bdf4cd7b335d2290ab5778765`.

**TranStats "Airline On-Time Performance: Delay Causes"**: `https://www.transtats.bts.gov/OT_Delay/OT_DelayCause1.asp`, capture 2026-01-01 (gzip-encoded HTML).

**BTS FAQ "Understanding the Reporting of Causes of Flight Delays and Cancellations"**: `https://www.bts.gov/topics/airlines-and-airports/understanding-reporting-causes-flight-delays-and-cancellations`, capture 2026-01-19. We read it. It contains no counting rule beyond Excerpt E, and it reports cause shares in delay *minutes*, a different measure from ATCR's share of flights.

## 3. Data credit

BTS flight records and DOT reports are U.S. government works. Credit the U.S. Department of Transportation's Bureau of Transportation Statistics for the flight data and the Air Travel Consumer Report for the published totals. This repository distributes aggregate scores and controls.
