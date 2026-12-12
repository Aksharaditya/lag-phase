# Credits and sources

## Data
- **Weekly outbreak reports, 2009 to 2026.** Integrated Disease Surveillance Programme (IDSP), National Centre for Disease Control, Ministry of Health and Family Welfare, Government of India. Listing page: https://idsp.mohfw.gov.in/index4.php?lang=1&level=0&linkid=406&lid=3689
- **State and district boundaries.** geoBoundaries (William & Mary geoLab), India ADM1 and ADM2, 2021 boundaries, sourced from Pathways Data Pvt. Ltd. and lgdirectory.gov.in. Open Data Commons Open Database License 1.0. https://www.geoboundaries.org
  Runfola, D. et al. (2020) geoBoundaries: A global database of political administrative boundaries. PLoS ONE 15(4): e0231866.

## Prior work this project builds on
- Mogan et al. (2025), on zoonotic outbreaks in the IDSP weekly reports, The Lancet Regional Health Southeast Asia (PMC12148586). Their paper notes that the delay between start and reporting could not be calculated for outbreaks listed as reported late; that gap is the starting point of this project.
- The 7-1-7 target for outbreak detection, notification and response (Frieden T. R. et al., The Lancet, 2021).

## Software
- PyMuPDF (reading the tables in the PDF reports), AGPL 3.0. Used as a tool at build time; not shipped in the site.
- Python standard library for everything else.

## AI
- Code written with Claude (Anthropic) under the builder's direction. See the README.
