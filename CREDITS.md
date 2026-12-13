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

Photographs shown on the site, each with its source, licence and a caption that says what it really shows. The modern ones (era "modern") are from Wikimedia Commons under the licence named, shown in black and white by the page's styles (the files are unchanged). The archive ones are from the Wellcome Collection under the Public Domain Mark. None is a picture of an outbreak of 2026: they show vaccination, testing and hospital work in India in 2020 and 2021, and outbreak work in the 1890s and 1910s.

- `site/img/photos/bihar-vaccination-cards-2021.jpg`: Frontline workers filling out COVID-19 vaccination cards in Bihar before a vaccination, May 2021. Photograph by DiplomatTesterMan, CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/). https://commons.wikimedia.org/wiki/File:Frontline_workers_filling_out_COVID19_vaccination_cards_in_Bihar.jpg
- `site/img/photos/bihar-vaccine-vial-2021.jpg`: A vial of Covaxin in use in a sub-district of Bihar, May 2021. Photograph by DTM, CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/). https://commons.wikimedia.org/wiki/File:BBV152.jpg
- `site/img/photos/nagpur-vaccination-queue-2021.jpg`: A COVID-19 vaccination queue in Nagpur on 1 May 2021, the day vaccination opened to ages 18 to 45. Photograph by Ganesh Dhamodkar, CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/). https://commons.wikimedia.org/wiki/File:COVID-19_vaccination_queue_01052021.jpg
- `site/img/photos/nagpur-testing-centre-queue.jpg`: People queuing at a COVID-19 testing centre at the Urban Primary Health Centre, Bidipeth, Nagpur. Photograph by Ganesh Dhamodkar, CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/). https://commons.wikimedia.org/wiki/File:Urban_Primary_Health_Centre_Ayushman_Bharat_Bidipeth_Nagpur.jpg
- `site/img/photos/ernakulam-rt-pcr-lab-2020.jpg`: The RT-PCR laboratory at Government Medical College, Ernakulam, set up for COVID-19 testing, April 2020. Photograph by Gokulsanjeevan, CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/). https://commons.wikimedia.org/wiki/File:RT-PCR_Lab_EMC.jpg
- `site/img/photos/kerala-testing-kiosk-2020.jpg`: A COVID-19 testing kiosk in Kerala, June 2020. Photograph by Shabeer KPO, CC0. https://commons.wikimedia.org/wiki/File:COVID-19_testing_kiosk_1.jpg
- `site/img/photos/kolkata-rg-kar-hospital-2020.jpg`: R. G. Kar Medical College and Hospital, Kolkata, during the COVID-19 crisis, May 2020. Photograph by Indrajit Das, CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/). https://commons.wikimedia.org/wiki/File:R._G._Kar_Medical_College_%26_Hospital_during_Covid-19_01.jpg
- `site/img/photos/waiting-for-second-dose-2021.jpg`: People waiting for a second dose of vaccine, August 2021. Photograph by Sumita Roy Dutta, CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/). https://commons.wikimedia.org/wiki/File:People_waiting_for_2nd_dose_of_vaccination_to_prevent_spreading_of_COVID-19_pandemic-Abahan_KMC_Kolkata_West_Bengal-August_2021_IMG_20210802_122417.jpg
- `site/img/photos/warora-antigen-testing-centre-2020.jpg`: A COVID-19 antigen testing centre at Warora, Maharashtra, September 2020. Photograph by Ganesh Dhamodkar, CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/). https://commons.wikimedia.org/wiki/File:COVID-19_antigen_testing_centre_Warora_Maharashtra_India.jpg
- `site/img/photos/bombay-plague-inoculation.jpg`: Bombay plague epidemic, 1896-1897: inoculation against plague. Photograph attributed to Clifton & Co. Public Domain Mark. https://wellcomecollection.org/works/w8qna525
- `site/img/photos/karachi-man-injected-by-doctor.jpg`: Man being injected by doctor, during the outbreak of bubonic plague in Karachi, India. Photograph, 1897. Public Domain Mark. https://wellcomecollection.org/works/fer536p9
- `site/img/photos/bombay-plague-hospital-interior.jpg`: Bombay plague epidemic, 1896-1897: interior of a plague hospital. Photograph attributed to Clifton & Co. Public Domain Mark. https://wellcomecollection.org/works/qh3s5xg6
- `site/img/photos/bombay-plague-hospital-stretcher-carriers.jpg`: Bombay plague epidemic, 1896-1897: plague hospital, with stretcher carriers and staff standing outside the buildings. Photograph by Clifton & Co. Public Domain Mark. https://wellcomecollection.org/works/hh7wy3sw
- `site/img/photos/karachi-plague-house-marked.jpg`: Plague house being marked with paint, during an outbreak of bubonic plague in Karachi, India. Photograph, 1897. Public Domain Mark. https://wellcomecollection.org/works/fk83d8qq
- `site/img/photos/karachi-staff-disinfecting-patients.jpg`: Hospital staff disinfecting patients during the outbreak of bubonic plague in Karachi, India. Photograph, 1897. Public Domain Mark. https://wellcomecollection.org/works/vhsmutfu
- `site/img/photos/kasauli-patients-awaiting-treatment.jpg`: The Pasteur Institute Hospital, Kasauli, India: Indian patients awaiting treatment (with the rabies vaccine?). Photograph, ca. 1910. Public Domain Mark. https://wellcomecollection.org/works/m5gkfc6t
- `site/img/photos/karachi-examining-post.jpg`: An examining post set up by the Karachi Plague Committee, India. Photograph, 1897. Public Domain Mark. https://wellcomecollection.org/works/jmy483bk
- `site/img/photos/karachi-patients-about-to-be-discharged.jpg`: Patients who are about to be discharged from hospital, during bubonic plague outbreak, Karachi, India. Photograph, 1897. Public Domain Mark. https://wellcomecollection.org/works/zqbuywvd
