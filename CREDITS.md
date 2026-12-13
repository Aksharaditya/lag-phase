# Credits and sources

## Data
- **Weekly outbreak reports, 2009 to 2026.** Integrated Disease Surveillance Programme (IDSP), National Centre for Disease Control, Ministry of Health and Family Welfare, Government of India. Listing page: https://idsp.mohfw.gov.in/index4.php?lang=1&level=0&linkid=406&lid=3689
- **Copies of reports whose government link is dead.** Internet Archive, Wayback Machine (https://web.archive.org). Each such report is listed on the "How we read it" page, and its link on this site points to the archived copy.
- **State and district boundaries.** geoBoundaries (William & Mary geoLab), India ADM1 and ADM2, 2021 boundaries, sourced from Pathways Data Pvt. Ltd. and lgdirectory.gov.in. Open Data Commons Open Database License 1.0. https://www.geoboundaries.org
  Runfola, D. et al. (2020) geoBoundaries: A global database of political administrative boundaries. PLoS ONE 15(4): e0231866.

## Prior work this project builds on
- Kaviprawin M., Raju M., Sakthivel M., Ramalingam A. et al. (2025). Zoonotic disease outbreaks reported under India's Integrated Disease Surveillance Programme, 2018–2023: a cross-sectional analysis of national surveillance data. The Lancet Regional Health - Southeast Asia 37: 100601. https://doi.org/10.1016/j.lansea.2025.100601 (PMC12148586). The authors write that the weekly reports lack the date of reporting for delayed outbreaks, "which prevented us from calculating the median reporting delay", and recommend adding those dates. That gap is the starting point of this project. Their count of all outbreaks in the 2018 to 2023 reports is also used as an outside check on our reading.
- The 7-1-7 target for outbreak detection, notification and response (Frieden T. R. et al., The Lancet, 2021).

## Software
- PyMuPDF (reading the tables in the PDF reports), AGPL 3.0. Used as a tool at build time; not shipped in the site.
- Python standard library for everything else.

## Fonts
- **Instrument Serif** (the Instrument Serif Project Authors), **Anton** (the Anton Project Authors) and **Fira Sans / Fira Mono / Fira Sans Compressed** (Mozilla, Carrois Apostrophe). All under the SIL Open Font Licence 1.1; the licence texts are in `site/fonts/`. Instrument Serif was taken unchanged from https://github.com/google/fonts.

## Icons
- **Freehand free icons** by Streamline (https://www.streamlinehq.com), Creative Commons Attribution 4.0 (https://creativecommons.org/licenses/by/4.0/). Sixteen icons, in `site/icons/`, taken unchanged from the open set at https://github.com/webalys-hq/streamline-vectors through the Iconify API, and shown in the site's red.

## AI
- Code written with Claude (Anthropic) under the builder's direction. See the README.


## Press and other reports used in "Press against record"

Each entry in `data/press_outbreaks.json` names the page it came from (newspapers, journals and official statements, 2015 to 2026). They are linked from the table on the "How we read it" page. Nothing from those pages is reproduced: only the date, the place, the disease and the counts they report. The list was compiled by an AI model (Claude Sonnet) and the counts are the sources', not ours.

## Press reports used in "Two records"
- The source page of every outbreak in the press record of 2026 is listed with its entry in `data/press_record_2026.json` and linked from the Two records page. No article text is copied; only the place, the dates and the counts each report gives.

## Photographs

All photographs on the site are from the Wellcome Collection (https://wellcomecollection.org) under the Public Domain Mark. They show outbreaks in India in the 1890s and 1910s, not the outbreaks of 2026. Each caption on the site is the title the Wellcome Collection gives the photograph.

- `site/img/photos/bombay-plague-inoculation.jpg`: Bombay plague epidemic, 1896-1897: inoculation against plague. Photograph attributed to Clifton & Co. https://wellcomecollection.org/works/w8qna525
- `site/img/photos/karachi-man-injected-by-doctor.jpg`: Man being injected by doctor, during the outbreak of bubonic plague in Karachi, India. Photograph, 1897. https://wellcomecollection.org/works/fer536p9
- `site/img/photos/bombay-plague-hospital-interior.jpg`: Bombay plague epidemic, 1896-1897: interior of a plague hospital. Photograph attributed to Clifton & Co. https://wellcomecollection.org/works/qh3s5xg6
- `site/img/photos/bombay-plague-hospital-stretcher-carriers.jpg`: Bombay plague epidemic, 1896-1897: plague hospital, with stretcher carriers and staff standing outside the buildings. Photograph by Clifton & Co. https://wellcomecollection.org/works/hh7wy3sw
- `site/img/photos/karachi-plague-house-marked.jpg`: Plague house being marked with paint, during an outbreak of bubonic plague in Karachi, India. Photograph, 1897. https://wellcomecollection.org/works/fk83d8qq
- `site/img/photos/karachi-staff-disinfecting-patients.jpg`: Hospital staff disinfecting patients during the outbreak of bubonic plague in Karachi, India. Photograph, 1897. https://wellcomecollection.org/works/vhsmutfu
- `site/img/photos/kasauli-patients-awaiting-treatment.jpg`: The Pasteur Institute Hospital, Kasauli, India: Indian patients awaiting treatment (with the rabies vaccine?). Photograph, ca. 1910. https://wellcomecollection.org/works/m5gkfc6t
- `site/img/photos/karachi-examining-post.jpg`: An examining post set up by the Karachi Plague Committee, India. Photograph, 1897. https://wellcomecollection.org/works/jmy483bk
- `site/img/photos/karachi-patients-about-to-be-discharged.jpg`: Patients who are about to be discharged from hospital, during bubonic plague outbreak, Karachi, India. Photograph, 1897. https://wellcomecollection.org/works/zqbuywvd
- `site/img/photos/wall-telephones.jpg` (the one exception to the Wellcome photographs: behind the LAG PHASE title, shown in black and white, chosen by the builder): three wall telephones. Photograph by Pavan Trikutam, 2014 (Unsplash), Wikimedia Commons, CC0 public domain dedication. https://commons.wikimedia.org/wiki/File:Vintage_telephone_on_the_wall._(Unsplash).jpg. It is not a photograph of an outbreak, and its caption on the site says what it is.
