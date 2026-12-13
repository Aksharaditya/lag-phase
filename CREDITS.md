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

Photographs shown on the site, each with its source, licence and a caption that says what it really shows. The modern ones (era "modern") are from Wikimedia Commons under the licence named, shown in black and white by the page's styles. They show the everyday ground of the outbreaks in this record: drinking water, hand pumps, mosquito control, a school kitchen, village health centres. None is a picture of an outbreak of 2026, and none is of a place named in the record. The archive ones are from the Wellcome Collection under the Public Domain Mark (outbreak work in India in the 1890s and 1910s).

- `site/img/photos/gujarat-women-fetching-drinking-water-2013.jpg`: A woman carrying drinking water home at Poshina, north-east Gujarat, 2013. Photograph by Ranbir S Phogat, CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/). https://commons.wikimedia.org/wiki/File:Women_at_Poshina_fetching_potable_water_for_home_use.jpg
- `site/img/photos/howrah-mosquito-fogging-2016.jpg`: Fogging against adult mosquitoes in a lane in Howrah, West Bengal, by the municipal corporation, December 2016. Photograph by Biswarup Ganguly, CC BY 3.0 (https://creativecommons.org/licenses/by/3.0/). https://commons.wikimedia.org/wiki/File:Adulticide_Spray_-_Howrah_2016-12-04_2019.JPG
- `site/img/photos/rajasthan-village-hand-pump.jpg`: An India Mark II hand pump in Jhanjar village, Kotra tehsil, Udaipur district, Rajasthan. Photograph by Deccantrap, CC BY-SA 3.0 (https://creativecommons.org/licenses/by-sa/3.0/). https://commons.wikimedia.org/wiki/File:Hand_pump_in_Rajasthan,_India.jpg
- `site/img/photos/odisha-women-fetching-water-2022.jpg`: Women of the Dongria Kondh community fetching water, Odisha, 2022. Photograph by Amitt M Patell, CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/). https://commons.wikimedia.org/wiki/File:DONGARIA_KONDH_TRIBE_LADIES_FETCHING_WATER_FROM_WELL.jpg
- `site/img/photos/midday-meal-being-cooked-2014.jpg`: The mid-day meal being cooked for nine hundred school students at Ramakrishna Mission Ashrama, Sargachi, West Bengal, 2014. Photograph by Biswarup Ganguly, CC BY 3.0 (https://creativecommons.org/licenses/by/3.0/). https://commons.wikimedia.org/wiki/File:Bulk_Meal_Preparation_-_Ramakrishna_Mission_Ashrama_-_Sargachi_-_Murshidabad_2014-11-11_8338.JPG
- `site/img/photos/dhenkanal-primary-health-centre-2018.jpg`: A primary health centre at Bata Gaon, Dhenkanal district, Odisha, 2018. Photograph by Biswarup Ganguly, CC BY 3.0 (https://creativecommons.org/licenses/by/3.0/). https://commons.wikimedia.org/wiki/File:Primary_Health_Centre_-_Bata_Gaon_-_Dhenkanal_2018-01-25_9846.JPG
- `site/img/photos/school-hand-pump-2015.jpg`: A hand pump at a school in India, photographed for a WaterAid report on water and sanitation in schools, 2015. Photograph by SuSanA Secretariat, CC BY-SA 2.0 (https://creativecommons.org/licenses/by-sa/2.0/). https://commons.wikimedia.org/wiki/File:Hand_pump_-_WASH_in_schools_-_India_(38435071821).jpg
- `site/img/photos/sasapasi-primary-health-centre-2018.jpg`: A primary health centre at Sasapasi, Dhenkanal district, Odisha, 2018. Photograph by Biswarup Ganguly, CC BY 3.0 (https://creativecommons.org/licenses/by/3.0/). https://commons.wikimedia.org/wiki/File:Primary_Health_Centre_-_Sasapasi_-_Dhenkanal_2018-01-25_9705.JPG
- `site/img/photos/howrah-mosquito-spray-2016.jpg`: Mosquito-control spraying in Howrah, West Bengal, by the municipal corporation, December 2016. Photograph by Biswarup Ganguly, CC BY 3.0 (https://creativecommons.org/licenses/by/3.0/). https://commons.wikimedia.org/wiki/File:Adulticide_Spray_-_Howrah_2016-12-04_2029.JPG
- `site/img/photos/bombay-plague-inoculation.jpg`: Bombay plague epidemic, 1896-1897: inoculation against plague. Photograph attributed to Clifton & Co. Public Domain Mark. https://wellcomecollection.org/works/w8qna525
- `site/img/photos/karachi-man-injected-by-doctor.jpg`: Man being injected by doctor, during the outbreak of bubonic plague in Karachi, India. Photograph, 1897. Public Domain Mark. https://wellcomecollection.org/works/fer536p9
- `site/img/photos/bombay-plague-hospital-interior.jpg`: Bombay plague epidemic, 1896-1897: interior of a plague hospital. Photograph attributed to Clifton & Co. Public Domain Mark. https://wellcomecollection.org/works/qh3s5xg6
- `site/img/photos/bombay-plague-hospital-stretcher-carriers.jpg`: Bombay plague epidemic, 1896-1897: plague hospital, with stretcher carriers and staff standing outside the buildings. Photograph by Clifton & Co. Public Domain Mark. https://wellcomecollection.org/works/hh7wy3sw
- `site/img/photos/karachi-plague-house-marked.jpg`: Plague house being marked with paint, during an outbreak of bubonic plague in Karachi, India. Photograph, 1897. Public Domain Mark. https://wellcomecollection.org/works/fk83d8qq
- `site/img/photos/karachi-staff-disinfecting-patients.jpg`: Hospital staff disinfecting patients during the outbreak of bubonic plague in Karachi, India. Photograph, 1897. Public Domain Mark. https://wellcomecollection.org/works/vhsmutfu
- `site/img/photos/kasauli-patients-awaiting-treatment.jpg`: The Pasteur Institute Hospital, Kasauli, India: Indian patients awaiting treatment (with the rabies vaccine?). Photograph, ca. 1910. Public Domain Mark. https://wellcomecollection.org/works/m5gkfc6t
- `site/img/photos/karachi-examining-post.jpg`: An examining post set up by the Karachi Plague Committee, India. Photograph, 1897. Public Domain Mark. https://wellcomecollection.org/works/jmy483bk
- `site/img/photos/karachi-patients-about-to-be-discharged.jpg`: Patients who are about to be discharged from hospital, during bubonic plague outbreak, Karachi, India. Photograph, 1897. Public Domain Mark. https://wellcomecollection.org/works/zqbuywvd
- Behind the LAG PHASE title: three wall telephones. Photograph by Pavan Trikutam, 2014, Wikimedia Commons, public domain (CC0).
