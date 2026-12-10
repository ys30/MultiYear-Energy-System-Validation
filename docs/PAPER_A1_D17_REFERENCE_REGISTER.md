# D20b.4 consolidated reference register
22 prior entries minus four duplicates = 18 unique records (15 academic, three documentation). Two new academic references bring total to 20 (17 academic, three documentation). Prior means carried from repository notes, not independently reverified in this pass.

| ID | DOI or locator | Topic | Verification |
|---|---|---|---|
| R01 | 10.3390/en17071667 | weather | prior |
| R02 | 10.1002/we.2759 | weather | prior |
| R03 | 10.1038/s41597-024-04129-8 | weather | prior |
| R04 | 10.1016/j.energy.2018.05.188 | calibration | prior |
| R05 | 10.1109/OSMSES54027.2022.9769123 | dispatch | prior |
| R06 | https://www.sciencedirect.com/science/article/abs/pii/S136403212100890X | datasets | prior |
| R07 | 10.1016/j.apenergy.2024.122890 | calibration | prior |
| R08 | 10.1088/1748-9326/ad374a | weather | prior |
| R09 | 10.1016/j.energy.2016.08.060 | weather | prior |
| R10 | 10.1371/journal.pclm.0000890 | modeling | prior |
| R11 | https://pypsa-eur.readthedocs.io/en/latest/validation/ | documentation | prior |
| R12 | https://pypsa-usa.readthedocs.io/en/stable/data-generators.html | documentation | prior |
| R13 | 10.1109/EEM68581.2026.11589899 | dispatch | prior |
| R14 | 10.1016/j.energy.2017.12.051 | weather | prior |
| R15 | https://pypsa-gb.readthedocs.io/en/latest/model/generation/renewables.html | documentation | prior |
| R16 | 10.1016/j.apenergy.2015.10.100 | operations | prior |
| R17 | 10.1021/es505027p | storage | metadata verified PubMed 25629631 |
| R18 | 10.1016/j.ijforecast.2006.03.001 | metrics | prior |
| R19 | 10.5334/jors.188 | software | metadata verified official PyPSA citing documentation |
| R20 | 10.1016/j.energy.2016.08.068 | weather | metadata and relevant text verified publisher and author PDF |

| R21 | 10.1002/qj.3803 | ERA5 | prior publisher check |
| R22 | 10.5281/zenodo.24119965 | PUDL | version and DOI recheck pending |
| R23 | https://www.eia.gov/electricity/930-content/about.html | EIA930 | prior documentation |
| R24 | https://www.eia.gov/electricity/data/eia860/ | EIA860 | candidate |
| R25 | 10.1088/1748-9326/aea586 | PyPSA-USA | D20b.1 metadata audit |
| R26 | 10.1016/j.esr.2018.08.012 | PyPSA-Eur | prior metadata check |
| R27 | 10.1016/j.apenergy.2021.116726 | network resolution | D20b.1 metadata audit |
| R28 | 10.1038/s41597-024-03894-w | US wind solar | D20b.2 recorded publisher check |
| R29 | 10.1016/j.apenergy.2015.03.121 | WIND Toolkit | D20b.3 recorded abstract check |
| R30 | 10.1038/s41597-023-02804-w | PLUSWIND | D20b.5 publisher, PubMed and LBNL verified |
| R31 | https://confluence.ecmwf.int/pages/viewpage.action?pageId=185081924 | ERA5 documentation | prior documentation check; ARCO convention pending |

## Verified bibliographic records
- R17 Hittinger ES, Azevedo IML (2015). Bulk energy storage increases United States electricity system emissions. Environmental Science & Technology 49(5), 3203–3210. https://doi.org/10.1021/es505027p. Source https://pubmed.ncbi.nlm.nih.gov/25629631/.
- R19 Brown T, Hörsch J, Schlachtberger D (2018). PyPSA: Python for Power System Analysis. Journal of Open Research Software 6(1), 4. https://doi.org/10.5334/jors.188. Source https://docs.pypsa.org/latest/home/citing/.
- R20 Staffell I, Pfenninger S (2016). Using bias-corrected reanalysis to simulate current and future wind power output. Energy 114, 1224–1239. https://doi.org/10.1016/j.energy.2016.08.068. Publisher and author PDF sections 2.3 and 6 inspected. Geographic bias and calibration transfer/overfitting tradeoff are established.

## Introduction insertion
Reanalysis-based wind generation modeling has demonstrated geographically heterogeneous biases and the need for calibration, with increasingly flexible corrections potentially compromising transferability (Staffell and Pfenninger, 2016). Open power-system optimization frameworks such as PyPSA provide a means to evaluate how renewable inputs interact with dispatch constraints (Brown et al., 2018). Here we focus on conditional fuel-level reconstruction rather than a new calibration algorithm or independent forecast. Our comparison assesses whether input improvements persist across regions, scoring metrics and boundary-slack diagnostics.

## Pending
Resolve R06 DOI, complete and independently verify all prior metadata and source claims, add dataset citations and version-specific software references. Do not count DOI presence as verification. No full bibliography freeze yet.

## D20b.4 reconciliation
31 distinct locator records, including 16 manuscript bibliography entries. Statuses above are inherited audit records, not fresh external verification. Manuscript IDs R07 R09 R16 R17 R18 R19 R20 R21 R23 R25 R26 R27 R28 R29 R30 R31. Remaining 15 are candidates or data provenance references. Do not force citation count to 40. R30 author/title metadata verified in D20b.5 against publisher and PubMed; technical validation excerpts checked. R22 exact PUDL version requires independent confirmation. No new LP.
