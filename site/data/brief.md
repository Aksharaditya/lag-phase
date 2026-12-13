# Lag Phase: the brief (made 13 December 2026)

Lag Phase is an audit of India's public outbreak record. India has two records of its outbreaks: the weekly outbreak reports of the government's Integrated Disease Surveillance Programme (IDSP), and the news. Lag Phase reads both and holds them side by side. Built by one person for HackOdisha 6.0, 12 and 13 December 2026.

## Words to use, and words not to use
- "Not in the record" always means: not in the public weekly outbreak reports. A State's own files, or the national programme for that disease, may hold the outbreak.
- Never say an outbreak was hidden, covered up, undetected or unknown, never say the government lied, and never say this project was the first to do anything.
- Outbreaks listed as "reported late" print no reporting date. Their delay is a floor: say "at least N days".
- A press count can be wrong. Where officials confirmed a count, give both.
- This is not an early-warning system. The weekly reports are published about two months after the events.

## The two records of 2026
- The government record: the weekly outbreak reports. The newest covers the week ending 11 October 2026.
- The press record: 182 local outbreaks that six AI readers (Claude Sonnet models) found in the news of 2026 in 10 languages, told not to open the government reports. 76 come from news not in English. Every entry has a link to its news page. It is what the readers found, not every story printed.
- Plain code, no AI, holds each press outbreak against the government record: same State, district and kind of illness, and the government note names a place the news named (spellings compared by sound: "Poonia Devli" in the news is "Puniya Devari" in the report).
- Of 124 press outbreaks from weeks the government record covers: 89 are in the record (86 in both, 3 listed as another disease) and 35 are not in the public weekly record.
- 17 are too recent to judge (the record may still list them late). 41 were reported after the record ends, with 3,492 people reported ill.
- Who had it first: for half of the outbreaks in both records, the news had reported it at least 44 days before the government's weekly report was made. But the districts usually told the programme as early as the press did: before the news in 25, the same day in 12, after it in 17. What comes late is the public record.
- Deaths: in 13 outbreaks in both records where the press reported deaths, the news counts 83 deaths (60 counting only what officials confirmed) and the government rows print 4. The record prints deaths as known the week the outbreak was listed and is rarely updated.

## Three cases
- **Salumbar, Rajasthan.** A report of 13 April puts the toll at 13, seven of them from Lasadiya tehsil of Salumbar district and the rest from the neighbouring Dhariyawad block. No row of the government's 2026 reports names Salumbar, Lasadiya or Dhariyawad. Verdict: not in the record.
- **Palwal, Haryana.** A report of 16 February counts 12 deaths in two weeks in Chhainsa village. A report of 1 March says officials confirmed between seven and 15 deaths and attributed seven directly to illness, four of them in patients who tested positive for hepatitis B. Verdict: not in the record.
- **Indore, Madhya Pradesh.** On 1 January residents counted 10 deaths and officials between 3 and 7. By mid-January 440 people had been hospitalised and a status report listed 7 deaths. On 27 January the State government put an audit of 23 deaths before the High Court and said 16 may be linked to the contaminated water. In August a judicial commission of inquiry was reported to have counted 24 deaths. Government row MP/IND/2026/01/16 lists it as Acute Diarrhoeal Disease: 227 cases, 0 deaths; that weekly report was made on 12 February 2026.

## What to fix (page: fix.html)
The audit as a list each State surveillance unit can act on: 88 items in 22 States. 35 outbreaks in the news to check and add to the public record; 9 rows where the news reported more deaths than the row prints; 3 listed as another disease; 41 reported since the public record ends. Each item is something to check, not a finding.
Items by State (to add / death counts / another disease / since the record ends):
- Odisha: 5 / 3 / 2 / 2
- Telangana: 8 / 0 / 0 / 3
- Madhya Pradesh: 3 / 3 / 0 / 3
- Uttar Pradesh: 2 / 0 / 0 / 7
- Kerala: 1 / 0 / 0 / 5
- Maharashtra: 0 / 0 / 1 / 5
- Rajasthan: 2 / 0 / 0 / 4
- Chhattisgarh: 1 / 2 / 0 / 1
- Karnataka: 3 / 0 / 0 / 1
- Assam: 1 / 0 / 0 / 2
- Jharkhand: 2 / 0 / 0 / 1
- Uttarakhand: 2 / 1 / 0 / 0
- Andhra Pradesh: 0 / 0 / 0 / 2
- Gujarat: 1 / 0 / 0 / 1
- Bihar: 0 / 0 / 0 / 1
- Haryana: 1 / 0 / 0 / 0
- Himachal Pradesh: 1 / 0 / 0 / 0
- Manipur: 0 / 0 / 0 / 1
- Meghalaya: 0 / 0 / 0 / 1
- Mizoram: 1 / 0 / 0 / 0
- Nagaland: 1 / 0 / 0 / 0
- Tamil Nadu: 0 / 0 / 0 / 1

## Every press outbreak (State | district | place | first news report | illness | ill | deaths in the news | verdict | government row | row deaths)
- Andhra Pradesh | Polavaram | Ashram Boys' Hostel, Devarapalli, Maredumilli mandal | 2026-02-09 | Suspected food poisoning (idli breakfast) | 105 | 0 | in both | AP/ALL/2026/8/296 | 0
- Andhra Pradesh | Srikakulam | Dammalaveedi colony and other wards of Srikakulam municipality | 2026-02-24 | Acute diarrhoeal outbreak (suspected contaminated water) | 76 | 2 (1 official) | in both | AP/SRI/2026/9/306 | 0
- Andhra Pradesh | Anantapur | Kasturba Gandhi Balika Vidyalaya, Gummagatta | 2026-11-17 | Suspected food poisoning after dinner | 40 | 0 | after the record ends | - | -
- Andhra Pradesh | Guntur | SRM University campus, Neerukonda | 2026-12-06 | Suspected food poisoning | 200 | 0 | after the record ends | - | -
- Assam | Kamrup | Jobepara, Rongsepara, Bhogdabari villages near Boko | 2026-01-29 | suspected food poisoning | 127 | 0 | in both | AS/KAM/2026/5/124 | 0
- Assam | Karbi Anglong | Pator Timung / Bahoni Adarsha Timung village near Bokoliaghat | 2026-03-23 | suspected food poisoning after wedding feast | 500 | 0 | in both | AS/KAR/2026/13/492 | 0
- Assam | Tamulpur | Gandhichok Dighalipar, Goreswar | 2026-05-17 | suspected food poisoning after prasad | 100 | 0 | in both | AS/TAM/2026/21/824 | 0
- Assam | Barpeta |  | 2026-06-19 | Japanese encephalitis | 4 | 2 | in both | AS/BAR/2026/25/977 | 1
- Assam | Kamrup | Rangia | 2026-06-22 | Japanese encephalitis | ? | 2 | not in the record | - | -
- Assam | Dhemaji | Jonai (Nam-Kirtan event prasad); patients treated at Assam Medical Col | 2026-07-04 | suspected food poisoning | 58 | 0 | in both | AS/DHE/2026/27/1062 | 0
- Assam | Dima Hasao | Lasang village near Mahur | 2026-08-12 | suspected food poisoning after community feast with pork | 60 | 0 | in both | AS/DIM/2026/33/1345 | 0
- Assam | Dhemaji | Ratkher Farm Basti, Jonai | 2026-09-07 | suspected food poisoning after Naam-kirtan prasad | 10 | 0 | in both | AS/DHE/2026/37/1493 | 0
- Assam | Kokrajhar | Gambari Sikhla Girls' Hostel, Central Institute of Technology | 2026-09-28 | suspected food poisoning | 60 | 0 | in both | AS/KOK/2026/39/1588 | 0
- Assam | Kokrajhar | Kashibari village, Fakiragram police station area | 2026-10-10 | suspected food poisoning (rice and dry fish curry) | 4 | 1 | in both | AS/KOK/2026/41/1666 | 1
- Assam | Kamrup Metropolitan | Hostel No. 7, Assam Engineering College, Jalukbari | 2026-11-03 | illness after drinking contaminated hostel tank water (dead  | 50 | 0 | after the record ends | - | -
- Assam | Lakhimpur | Chakulibharia village | 2026-12-11 | Unidentified illness with high fever and skin rash | 7 | 2 | after the record ends | - | -
- Bihar | Khagaria | Hiyadatpur village, Amni panchayat, Mansi police station area | 2026-08-11 | suspected food poisoning after prasad | 165 | 0 | in both | BR/KHA/2026/33/1366 | 0
- Bihar | West Champaran | Bhawal village, Ramnagar police station area | 2026-09-12 | suspected food poisoning after golgappa | 12 | 0 | in both | BR/PAS/2026/37/1498 | 0
- Bihar | Patna | Kanchanpur village, Bihta block | 2026-09-16 | suspected food poisoning after shraddh feast | 20 | 0 | in both | BR/PAT/2026/38/1546 | 0
- Bihar | Bhagalpur | Bahatra village, Kharik block | 2026-12-03 | Vomiting and diarrhoea deaths (father and daughter) | 2 | 2 | after the record ends | - | -
- Chhattisgarh | Janjgir-Champa | Podi Dalha village | 2026-05-12 | Suspected food poisoning after eating cut watermelon | 4 | 1 | not in the record | - | -
- Chhattisgarh | Durg | Belaudi village, Patan block | 2026-05-13 | Vomiting and diarrhoea after eating gupchup (panipuri) from  | 51 | 1 | in both | CT/DUR/2026/20/771 | 0
- Chhattisgarh | Bemetara | Bhiloni village weekly market, Nawagarh block | 2026-06-12 | Food poisoning after eating gupchup | 21 | 0 | in both | CT/BEM/2026/24/937 | 0
- Chhattisgarh | Kanker | Mardapoti and Irada hostels, Domahrra village | 2026-07-26 | Falciparum malaria, two child deaths from cerebral malaria | 14 | 2 (2 official) | in both | CG/UBK/2026/31/1251 | 0
- Chhattisgarh | Kabirdham | Mudwahi village and five nearby villages, Bodla block | 2026-07-30 | Malaria | 50 | 3 (0 official) | in both | CT/KAB/2026/26/1019 | 0
- Chhattisgarh | Surguja | Matringa, Kharranagar, Musardand and four other villages, Udaipur bloc | 2026-08-08 | Falciparum malaria among Pahadi Korwa and Pando tribal peopl | 39 | 0 | in both | CG/SUR/2026/33/1347 | 0
- Chhattisgarh | Bilaspur | Prayas residential school | 2026-12-03 | Jaundice (suspected contaminated water) | 22 | 0 | after the record ends | - | -
- Goa | South Goa | Prabhu Builders residential complex, Dabolim | 2026-03-20 | Acute diarrhoeal disease from sewage-contaminated borewell w | 156 | 0 | in both | GA/SOU/2026/12/456 | 0
- Gujarat | Gandhinagar | Sectors 24 to 28 and Adivada, Gandhinagar | 2026-01-03 | Typhoid from sewage-contaminated drinking water | 200 | 0 | in both | GJ/GAN/2026/01/09 | 0
- Gujarat | Jamnagar | Bedeshwar area, Jamnagar city | 2026-02-11 | Cholera | 48 | 0 | in both | GJ/JAM/2026/7/207 | 0
- Gujarat | Navsari | Amalsad village, Vikas Faliyu, wedding feast | 2026-02-13 | Food poisoning after a wedding meal | 155 | 0 | in both | GJ/NAV/2026/7/209 | 0
- Gujarat | Ahmedabad | SP Hostel, Memnagar | 2026-04-05 | Suspected food poisoning in a girls' hostel | 60 | 0 | in both | GJ/AHM/2026/15/579 | 0
- Gujarat | Sabarkantha | Himmatnagar Civil Hospital | 2026-07-09 | Suspected Chandipura virus encephalitis in children | 7 | 3 | in both | GJ/SAB/2026/29/1154 | 1
- Gujarat | Patan | Sankhari village, Patan tehsil, and Sami tehsil | 2026-08-03 | Chandipura virus encephalitis | 4 | 2 | not in the record | - | -
- Gujarat | Gandhinagar | Gujarat National Law University hostels, Gandhinagar | 2026-09-29 | Dengue among university students | 93 | 0 | in both | GJ/GAN/2026/41/1669 | 0
- Gujarat | Rajkot | Kagvad village, ward 2, Jetpur taluka | 2026-12-12 | Diarrhoea and vomiting from sewage in drinking water line | 30 | 0 | after the record ends | - | -
- Haryana | Palwal | Chhainsa village | 2026-02-16 | suspected hepatitis / contaminated water, fever deaths | 17 | 20 (7 official) | not in the record | - | -
- Haryana | Ambala | Ugala village, Punjabi Mohalla, near Barara | 2026-02-23 | jaundice in children (suspected pipeline contamination) | 16 | 0 | in both | HR/AMB/2026/9/314 | 0
- Haryana | Sirsa | Desu Jodha village | 2026-08-05 | hepatitis A (jaundice) from contaminated drinking water | 216 | 0 | in both | HR/SIR/2026/32/1300 | 0
- Himachal Pradesh | Mandi | Gohar, Bagsyad health block | 2026-02-17 | jaundice | 137 | 1 | in both | HP/MAN/2026/5/161 | 0
- Himachal Pradesh | Hamirpur | Swahal, Badu, Mohin, Balih and nearby villages | 2026-03-13 | jaundice | 39 | 0 | in both | HP/HAM/2026/11/416 | 0
- Himachal Pradesh | Mandi | Ward 2, Sundernagar Municipal Council | 2026-05-22 | jaundice | 17 | 0 | in both | HP/MAN/2026/22/895 | 0
- Himachal Pradesh | Shimla | Deen Dayal Upadhyay Zonal Hospital, Shimla | 2026-05-25 | viral hepatitis (Hepatitis A) | 11 | 0 | not in the record | - | -
- Himachal Pradesh | Kullu | Kullu town (Akhara Bazaar, Sultanpur, Shishamati), Lagwalley and Gadsa | 2026-07-21 | jaundice (hepatitis A) | 38 | 0 | in both | HP/KUL/2026/30/1204 | 0
- Himachal Pradesh | Kullu | Badi government primary school, Patlikuhal | 2026-08-19 | suspected food poisoning (mid-day meal kheer) | 40 | 0 | in both | HP/KUL/2026/34/1380 | 0
- Jammu and Kashmir | Pulwama | Zarihard area, Tral | 2026-03-26 | jaundice (suspected) | 30 | 0 | in both | JK/PUL/2026/13/502 | 0
- Jammu and Kashmir | Srinagar | Reshipora, Khimber, Zadibal zone | 2026-05-02 | suspected acute viral hepatitis (Hepatitis A or E), jaundice | 18 | 0 | in both | JK/SRI/2026/18/699 | 0
- Jammu and Kashmir | Doda | Doda town and Bhaderwah | 2026-10-14 | Dengue | 200 | 0 | in both | JK/DOD/2026/40/1633 | 0
- Jharkhand | Palamu | Bohita village, Satbarwa block | 2026-03-13 | suspected food poisoning after pre-wedding feast | 100 | 0 | not in the record | - | -
- Jharkhand | Giridih | Bajto and Palmo panchayats | 2026-04-27 | diarrhoea after eating pani puri (suspected food poisoning) | 60 | 1 | in both | JH/GIR/2026/18/717 | 1
- Jharkhand | Garhwa | Kasturba Gandhi Balika Awasiya Vidyalaya, Kharaundhi | 2026-06-26 | suspected food poisoning and contaminated hot tank water | 100 | 0 | in both | JH/GAR/2026/27/1071 | 0
- Jharkhand | Dumka | Deendayal Kaushal Kendra, Masalia | 2026-07-06 | suspected food poisoning | 21 | 0 | not in the record | - | -
- Jharkhand | Koderma | Utkramit Prathmik Vidyalaya, Harijan Tola, Jamu village, Markacho bloc | 2026-09-30 | suspected food poisoning after mid-day meal | 48 | 0 | too recent to judge | - | -
- Jharkhand | Palamu | Jamua Khardiha village, Naudiha Bazar block, Chhatarpur sub-division | 2026-11-22 | food poisoning after housewarming feast | 400 | 0 | after the record ends | - | -
- Karnataka | Shivamogga | Katagaru village, Thirthahalli taluk | 2026-01-28 | Kyasanur Forest Disease (monkey fever) | 1 | 1 | not in the record | - | -
- Karnataka | Chikkaballapur | Chikkatekahalli village, Shidlaghatta taluk | 2026-07-05 | Vomiting and diarrhoea outbreak (E. coli in unlicensed canne | ? | 0 | in both | KN/CHI/2026/27/1075 | 0
- Karnataka | Kalaburagi | Morarji Desai Minority Residential Hostel, Dandoti, Chittapur taluk | 2026-07-10 | Suspected food or water-borne illness after hostel dinner | 45 | 0 | not in the record | - | -
- Karnataka | Bengaluru South | Dr B.R. Ambedkar Residential School, Basavanapura, Ramanagara taluk | 2026-07-10 | Suspected food poisoning | 11 | 0 | not in the record | - | -
- Karnataka | Davanagere | Donihalli village, Channagiri taluk (areca-nut workers) | 2026-12-04 | Suspected food poisoning from canteen lunch | 15 | 0 | after the record ends | - | -
- Kerala | Kollam | Kollam district, rural areas including Kottankara | 2026-01-23 | Hepatitis A (jaundice) | 82 | 3 | not in the record | - | -
- Kerala | Wayanad | Mar Baselios AUP School, Koliyadi | 2026-06-06 | Suspected food poisoning or viral gastro-fever | 150 | 0 | in both | KL/WAY/2026/23/918 | 0
- Kerala | Kozhikode | Ramanattukara | 2026-06-11 | Nipah virus | 1 | 0 | in both | KL/KOZ/2026/24/951 | 0
- Kerala | Kottayam | Toddy shop in Aymanam; victim from Choolabhagam, Kumarakom | 2026-06-22 | Suspected food poisoning (fish curry and toddy) | 6 | 1 | in both | KL/KOT/2026/26/1034 | 1
- Kerala | Kannur | Aralam panchayat (18 of 19 wards) | 2026-08-01 | Jaundice (suspected hepatitis A) | 44 | 1 | in both | KL/KAN/2026/33/1350 | 0
- Kerala | Malappuram | Kalikavu hill region; feast at Nariyakkam Poyil, Tuvvur | 2026-08-07 | Jaundice | 150 | 1 | in both | KL/MAL/2026/34/1393 | 0
- Kerala | Alappuzha | Kayamkulam municipality schools, mainly Government Boys HSS | 2026-09-18 | Chickenpox | 24 | 0 | in both | KL/ALA/2026/38/1554 | 0
- Kerala | Malappuram | Wandoor, Thiruvali and Kalikavu panchayats; restaurant on Manjeri Road | 2026-10-14 | Jaundice | 114 | 2 | in both | KL/MAL/2026/35/1427 | 0
- Kerala | Wayanad | St Joseph's Higher Secondary School, Kalpetta | 2026-11-03 | Fever and vomiting (cause unconfirmed; school water tank and | 100 | 0 | after the record ends | - | -
- Kerala | Thiruvananthapuram | University of Kerala Kariavattom campus and women's hostel | 2026-11-17 | Dengue | 13 | 0 | after the record ends | - | -
- Kerala | Thiruvananthapuram | Chemboor, private school fundraising biryani challenge (Aryancode poli | 2026-12-02 | Suspected food poisoning | 266 | 0 | after the record ends | - | -
- Kerala | Malappuram | Farza Hotel, Manjeri | 2026-12-03 | Hepatitis A (jaundice) linked to hotel food and water | 100 | 1 | after the record ends | - | -
- Kerala | Kottayam | Six panchayats around Vaikom, mainly Vellur and Thalayolaparambu | 2026-12-04 | Jaundice (hepatitis A) | 133 | 0 | after the record ends | - | -
- Madhya Pradesh | Indore | Bhagirathpura and Bhavna Nagar, Indore city | 2026-01-01 | Diarrhoea and vomiting from contaminated drinking water | 440 | 23 (7 official) | in both | MP/IND/2026/01/16 | 0
- Madhya Pradesh | Indore | Patti Bazaar and Chandar Marg, Mhow | 2026-01-24 | Suspected stomach infection and jaundice from contaminated d | 22 | 0 | not in the record | - | -
- Madhya Pradesh | Ratlam | Devla, Ajanawar, Bedawaliya, Pachampada and Senjan villages, Sailana | 2026-03-09 | Suspected measles | 35 | 0 | in both | MP/RAT/2026/10/388 | 0
- Madhya Pradesh | Burhanpur | Burhanpur district hospital catchment | 2026-04-09 | Vomiting and diarrhoea linked to heat and dehydration | 70 | 0 | not in the record | - | -
- Madhya Pradesh | Guna | Ward 9, Guna town | 2026-06-08 | Vomiting, diarrhoea and jaundice (suspected hepatitis A) fro | 18 | 0 | not in the record | - | -
- Madhya Pradesh | Indore | Mahavir Nagar, Bangarda, ward 16, Indore | 2026-06-16 | Vomiting and diarrhoea from drain water mixed into a borewel | 12 | 0 | in both | MP/IND/2026/25/1013 | 0
- Madhya Pradesh | Ratlam | Azampur Dodiya village, Piploda tehsil | 2026-07-18 | Vomiting and diarrhoea from contaminated well water | 80 | 0 | in both | MP/RAT/2026/29/1175 | 0
- Madhya Pradesh | Shivpuri | Satanwada Kalan village, Bagwala Hanuman temple feast | 2026-08-04 | Food poisoning after stale kheer at a religious feast | 56 | 0 | in both | MP/SHI/2026/32/1323 | 0
- Madhya Pradesh | Balaghat | Bondari, Matla and other Baiga villages, Birsa block | 2026-08-24 | Measles and malaria with malnutrition | 431 | 37 (37 official) | in both | MP/BAL/2026/31/1288 | 0
- Madhya Pradesh | Shivpuri | One family near Physical police station, Shivpuri | 2026-09-02 | Unconfirmed infection with fever, vomiting, diarrhoea and lo | 4 | 4 | in both | MP/SHI/2026/36/1466 | 4
- Madhya Pradesh | Morena | Madhogarh village, near Kailaras | 2026-10-07 | Dengue and viral fever | 150 | 2 | in both | MP/MOR/2026/41/1684 | 0
- Madhya Pradesh | Bhopal | Government Shramodaya residential school, Mugaliya Chhap-Neelbad | 2026-10-11 | Suspected food poisoning, lizard reportedly found in dinner | 13 | 0 | too recent to judge | - | -
- Madhya Pradesh | Bhopal | MANIT hostel mess, Bhopal | 2026-10-11 | Suspected food poisoning in a hostel mess | 40 | 0 | too recent to judge | - | -
- Madhya Pradesh | Mandsaur | Chhoti Kotdi village, Bhanpura tehsil | 2026-10-18 | Malaria, with two child deaths | 100 | 2 | too recent to judge | - | -
- Madhya Pradesh | Balaghat | Hiri village fair, Kirnapur police station area | 2026-11-22 | Suspected food poisoning after eating chowmein at a fair | 130 | 0 | after the record ends | - | -
- Madhya Pradesh | Bhopal | Bhopal city | 2026-12-08 | Dengue | 49 | 0 | after the record ends | - | -
- Madhya Pradesh | Indore | Indore city (Bhanwarkuan, Azad Nagar, Khajrana) | 2026-12-10 | Dengue | 200 | 0 | after the record ends | - | -
- Maharashtra | Raigad | Koproli-Pandive village, Uran taluka | 2026-04-08 | Dengue | 15 | 0 | in both | MH/RAI/2026/14/550 | 0
- Maharashtra | Nanded | Kawalguda Budruk village, Umri taluka, community feast | 2026-04-08 | Food poisoning after a community feast (bhandara) | 250 | 0 | in both | MH/NAN/2026/15/603 | 0
- Maharashtra | Nandurbar | Government social welfare hostel, Shahada | 2026-07-12 | Food poisoning and gastritis among hostel students | 40 | 0 | in both | MH/NAN/2026/29/1177 | 0
- Maharashtra | Amravati | Government tribal ashram school, Tittamba, Dharni tehsil | 2026-07-26 | Suspected food poisoning from stale food from a central kitc | 70 | 0 | in both | MH/AMR/2026/30/1225 | 0
- Maharashtra | Palghar | Government tribal ashram school, Masvan | 2026-08-24 | Fever outbreak among ashram school pupils after student deat | 26 | 2 | under another name | MH/PAL/2026/35/1431 | 0
- Maharashtra | Chandrapur | Amaru Naik ashram school, Nagarala village, Jivati taluka | 2026-09-01 | Food poisoning after a lizard fell in dal-vegetable | 30 | 0 | in both | MH/CHA/2026/36/1469 | 0
- Maharashtra | Nashik | Government ashram schools incl. Visapur, Kalwan taluka | 2026-09-05 | Fever and viral-type illness among ashram school students af | 34 | 1 | in both | MH/NAS/2026/41/1704 | 1
- Maharashtra | Satara | Taliye village, Koregaon taluka | 2026-09-27 | Gastro-like infection from contaminated well water | 250 | 0 | in both | MH/SAT/2026/39/1611 | 0
- Maharashtra | Satara | Bhuinj health centre area villages (Degaon, Aasle, Ozarde and others) | 2026-10-02 | Dengue (suspected) | 250 | 0 | in both | MH/SAT/2026/41/1688 | 0
- Maharashtra | Bhandara | Kharashi village, Lakhani taluka | 2026-10-21 | Suspected food poisoning after Navratri community feast (mah | 300 | 0 | after the record ends | - | -
- Maharashtra | Mumbai Suburban | Wedding feast, Bhandup | 2026-11-02 | Food poisoning at a wedding feast | 70 | 0 | after the record ends | - | -
- Maharashtra | Pune | Pune city (Aundh-Baner, Yerawada, Kothrud wards) | 2026-11-03 | Dengue | 843 | 0 | too recent to judge | - | -
- Maharashtra | Raigad | Borlipanchatan primary health centre area | 2026-11-06 | Diarrhoea, water samples sent for testing | 308 | 0 | after the record ends | - | -
- Maharashtra | Wardha | Kutki village, Hinganghat taluka | 2026-11-15 | Dengue | 15 | 1 | too recent to judge | - | -
- Maharashtra | Satara | Mundhe village, Karad taluka | 2026-11-18 | Dengue-like illness | 40 | 0 | after the record ends | - | -
- Maharashtra | Thane | Roadside shawarma stall near Vanjarpatti Naka, Bhiwandi | 2026-11-24 | Suspected food poisoning from shawarma | 120 | 0 | after the record ends | - | -
- Manipur | Imphal West | BSF temporary camp / construction site at Lamshang; patients at RIMS I | 2026-10-15 | suspected food poisoning | 84 | 0 | after the record ends | - | -
- Meghalaya | West Garo Hills | Kamagre village, Anogre sub-centre | 2026-12-08 | measles | 27 | 0 | after the record ends | - | -
- Mizoram | Lawngtlai | Darnamtlang village, about 6 km west of Lawngtlai town | 2026-05-14 | suspected gastroenteritis (cholera suspected first, then rul | 8 | 1 | not in the record | - | -
- Nagaland | Wokha | Wokha town, birthday gathering | 2026-08-07 | suspected food-borne illness | 28 | 0 | not in the record | - | -
- Odisha | Khordha | Jawahar Navodaya Vidyalaya, Gurujang | 2026-01-04 | Jaundice (viral hepatitis suspected) | 70 | 0 | in both | OR/KHO/2026/01/23 | 0
- Odisha | Angul | Tube village near Angul town | 2026-02-28 | Diarrhoea and vomiting after a wedding feast | 200 | 0 | in both | OR/ANU/2026/9/334 | 0
- Odisha | Bargarh | Goudpali village, Kansinga panchayat, Padmapur subdivision | 2026-03-06 | Cholera | 19 | 0 | under another name | OR/BAR/2026/10/394 | 0
- Odisha | Mayurbhanj | Bhaliadiha upper primary school girls' hostel, Morada block | 2026-03-30 | Suspected food poisoning | 14 | 0 | not in the record | - | -
- Odisha | Mayurbhanj | Kakabandh Ashram school, Rasgovindpur block | 2026-04-13 | Suspected food poisoning (stale pakhala) | 146 | 1 | in both | OR/MAY/2026/15/607 | 0
- Odisha | Cuttack | Kalapathar village, Baideshwar police limits, Banki | 2026-04-23 | Diarrhoea and vomiting after a funeral feast (food poisoning | 60 | 0 | not in the record | - | -
- Odisha | Jajpur | Patapur village, Dasarathpur block | 2026-05-02 | Suspected food poisoning from dahi bara | 58 | 0 | in both | OR/JAJ/2026/18/708 | 0
- Odisha | Kalahandi | Khairmal village, Sadar block | 2026-05-08 | Jaundice | 13 | 0 | in both | OR/KAL/2026/18/709 | 0
- Odisha | Balangir | Bartia village, Rengali panchayat, Khaprakhol block | 2026-05-09 | Diarrhoea and vomiting after a wedding feast | 80 | 0 | in both | OR/BAL/2026/19/749 | 0
- Odisha | Kendrapara | Kupuni village, Dihapada panchayat, Pattamundai | 2026-05-16 | Suspected food poisoning (watermelon or biryani) | 5 | 1 | not in the record | - | -
- Odisha | Sundargarh | Nuadihi village, Hemgir block | 2026-05-24 | Food poisoning at a shraddha feast, diarrhoea and vomiting | 30 | 4 | in both | OR/SUN/2026/21/847 | 2
- Odisha | Jajpur | Haladidiha village, Binjharpur block | 2026-06-22 | Suspected diarrhoea outbreak after a wedding feast | 50 | 0 | not in the record | - | -
- Odisha | Mayurbhanj | Kasturba Gandhi Balika Vidyalaya, Saragada, Bijatala block | 2026-07-23 | Suspected food poisoning / diarrhoea at hostel | 50 | 0 | not in the record | - | -
- Odisha | Puri | Aragarh primary school, Matiapada panchayat, Delang block | 2026-07-28 | Food poisoning from mid-day meal with a dead lizard | 33 | 0 | in both | OD/PUR/2026/31/1276 | 0
- Odisha | Balasore | Kharida village, Jaleswar block | 2026-08-06 | Suspected food poisoning at a housewarming feast | 100 | 0 | in both | OD/BAL/2026/32/1332 | 0
- Odisha | Rayagada | Jubapadar village, Kashipur block | 2026-08-24 | Fever (unknown cause) | 20 | 2 | under another name | OD/RAY/2026/37/1524 | 0
- Odisha | Bhadrak | Jayanagar Sevashram School, Munsipatna village, Dhamnagar | 2026-09-07 | Food poisoning from mid-day meal with a dead lizard | 130 | 0 | too recent to judge | - | -
- Odisha | Nabarangpur | Kendughat village (Pujariguda health centre area) | 2026-09-18 | Diarrhoea (cause not determined) | 25 | 1 | too recent to judge | - | -
- Odisha | Rayagada | Government tribal girls' residential school, Rebadi, Kolnara block | 2026-09-18 | Jaundice (viral hepatitis suspected) | 70 | 0 | in both | OD/RAY/2026/37/1526 | 0
- Odisha | Ganjam | Marthapur, Rajanapalli (Sanakhemundi block), Patashala (Dharakote bloc | 2026-09-29 | Diarrhoea and vomiting after a funeral-ritual feast | 15 | 4 (0 official) | in both | OD/GAN/2026/40/1654 | 0
- Odisha | Mayurbhanj | Manatri SSD girls' hostel, Baripada/Badasahi block | 2026-10-08 | Suspected food poisoning or contaminated water | 46 | 0 | in both | OD/MAY/2026/41/1694 | 0
- Odisha | Mayurbhanj | Chaturisahi village, Bishoi police limits | 2026-10-11 | Suspected food poisoning after a funeral feast | 2 | 2 | in both | OD/MAY/2026/41/1694 | 0
- Odisha | Khordha | Vani Vihar women's hostels No. 6 and 7, Utkal University | 2026-11-03 | Diarrhoea and suspected jaundice from contaminated hostel wa | 12 | 0 | after the record ends | - | -
- Odisha | Sambalpur | Vedic College and International School hostels, Sambalpur | 2026-11-04 | Jaundice (suspected contaminated drinking water) | 300 | 0 | too recent to judge | - | -
- Odisha | Angul | Bhaliabeda (Valiyabeda) village, Kaniha block | 2026-11-22 | Suspected food poisoning after homemade biryani | 20 | 0 | after the record ends | - | -
- Odisha | Rayagada | Rayagada town (Raniguda, Sai Priya Nagar) | 2026-12-08 | Scrub typhus (suspected) | ? | 3 (2 official) | in both | OD/RAY/2026/37/1524 | 0
- Punjab | Sangrur | Munak town | 2026-05-27 | suspected food poisoning at wedding reception | 72 | 0 | in both | PB/SAN/2026/22/886 | 0
- Rajasthan | Jaipur | Sushilpura locality, Civil Lines area | 2026-04-04 | diarrhoea and fever from sewage-contaminated drinking water | 150 | 0 | not in the record | - | -
- Rajasthan | Salumbar | Ghata, Lalpura, Semari (Lasadiya block) and Parsola | 2026-04-07 | unidentified child illness with fever, vomiting and diarrhoe | 275 | 13 | not in the record | - | -
- Rajasthan | Sri Ganganagar | Buddha Johad, on the way to a water park near Netewala | 2026-05-14 | suspected food poisoning (lassi, chips) | 48 | 0 | in both | RJ/GAN/2026/20/807 | 0
- Rajasthan | Kota | Poonia Devli village government upper primary school | 2026-08-25 | suspected food poisoning (mid-day meal) | 27 | 0 | in both | RJ/KOT/2026/35/1438 | 0
- Rajasthan | Pali | Pyara Chowk, Chhipon ki Dhal | 2026-10-10 | suspected food poisoning at a feast | 250 | 0 | too recent to judge | - | -
- Rajasthan | Sirohi | Chhitariya Fali, Kala Mahadev Kheda, Bhula area, Pindwara block | 2026-11-15 | Unexplained illness deaths of two children | 3 | 2 | after the record ends | - | -
- Rajasthan | Kota | Girdharpura village, Kota Municipal Corporation area | 2026-11-22 | Hepatitis A / jaundice from contaminated pipeline water | 97 | 1 | after the record ends | - | -
- Rajasthan | Bundi | Pipaliya village, Hindoli | 2026-11-26 | suspected food poisoning at religious feast (dal-bati churma | 60 | 0 | after the record ends | - | -
- Rajasthan | Jaipur | Five-star hotel, Sitapura, during a destination wedding | 2026-12-08 | Suspected food poisoning at a wedding | 150 | 0 | after the record ends | - | -
- Tamil Nadu | Coimbatore | Odakkalpalayam Government Middle School, Sultanpet union | 2026-01-06 | Suspected food poisoning after midday meal | 33 | 0 | in both | TN/COI/2026/2/51 | 0
- Tamil Nadu | Coimbatore | Corporation Middle School, Kavundampalayam | 2026-03-11 | Suspected food poisoning after midday meal | 43 | 0 | in both | TN/COI/2026/11/441 | 0
- Tamil Nadu | Chennai | Chennai city | 2026-09-19 | Dengue | 87 | 0 | too recent to judge | - | -
- Tamil Nadu | Tiruvallur | Kottaiyur Panchayat Union Middle School near Mappedu | 2026-09-25 | Suspected food poisoning (school breakfast, dead lizard repo | 40 | 0 | too recent to judge | - | -
- Tamil Nadu | Kancheepuram | Private factory at Orakadam | 2026-12-08 | Suspected food poisoning (lizard reported in the meal) | 15 | 0 | after the record ends | - | -
- Telangana | Peddapalli | Balasadan children's home, Peddapalli | 2026-02-12 | Suspected food poisoning | 32 | 0 | not in the record | - | -
- Telangana | Bhadradri Kothagudem | Mahatma Jyotiba Phule BC Gurukul (Girls), Manuguru | 2026-03-09 | Food poisoning (spoiled food) | 28 | 0 | not in the record | - | -
- Telangana | Hyderabad | Chilkalguda area, Secunderabad (Chintabai, Doodibavi) | 2026-04-15 | Acute diarrhoeal disease (sewage in water pipes) | 65 | 0 | not in the record | - | -
- Telangana | Hyderabad | Gandhi Medical College undergraduate boys' hostel | 2026-04-16 | Diarrhoea and vomiting from contaminated drinking water, one | 30 | 0 | not in the record | - | -
- Telangana | Kamareddy | MJP BC Gurukulam School, Biknur | 2026-07-06 | Suspected food poisoning | 12 | 0 | not in the record | - | -
- Telangana | Nagarkurnool | PVTG Gurukul boys' hostel, Mannanur village, Amrabad mandal | 2026-07-09 | Suspected food poisoning (khichdi) | 40 | 0 | not in the record | - | -
- Telangana | Warangal | Government Tribal Girls' Ashram School, Wardhannapet | 2026-08-03 | Suspected food poisoning | 27 | 0 | not in the record | - | -
- Telangana | Nalgonda | AVM School hostel, Nakrekal | 2026-08-03 | Suspected food poisoning | 22 | 0 | not in the record | - | -
- Telangana | Siddipet | Kasturba Gandhi Balika Vidyalaya (KGBV), Maddur | 2026-08-17 | Suspected food poisoning | 25 | 0 | in both | TS/SID/2026/34/1408 | 0
- Telangana | Hyderabad | NRS and M-Hostel, University of Hyderabad | 2026-11-20 | Suspected food poisoning in hostel mess | 45 | 0 | after the record ends | - | -
- Telangana | Sangareddy | Girls' hostel, Jogipet | 2026-11-25 | Suspected food poisoning in hostel | 15 | 0 | after the record ends | - | -
- Telangana | Jagtial | Atmakur and Raikal villages, Jagtial; spread to a hospital in Karimnag | 2026-12-07 | Nipah virus disease | 7 | 5 (5 official) | after the record ends | - | -
- Uttar Pradesh | Barabanki | Lalapur locality, Dewa | 2026-03-29 | suspected food poisoning at wedding | 30 | 0 | in both | UP/BAR/2026/14/558 | 0
- Uttar Pradesh | Jaunpur | Mohalla Nasahi, Nagar Panchayat Jafrabad | 2026-05-14 | chickenpox | 30 | 0 | in both | UP/JAU/2026/21/862 | 0
- Uttar Pradesh | Mau | District hospital paediatric ward | 2026-06-27 | diarrhoea in children | 31 | 0 | not in the record | - | -
- Uttar Pradesh | Gautam Buddha Nagar | Saviour Greenarch society, Greater Noida West | 2026-08-06 | gastroenteritis from contaminated water (E. coli) | 25 | 0 | not in the record | - | -
- Uttar Pradesh | Budaun | Naithu (Nethu) village, Jagat block | 2026-10-08 | fever, dengue suspected | ? | 6 | too recent to judge | - | -
- Uttar Pradesh | Rampur | Rampur city, several mohallas | 2026-10-12 | Food poisoning from buckwheat (kuttu) flour during Navratri  | 25 | 0 | too recent to judge | - | -
- Uttar Pradesh | Ghaziabad | Vijay Nagar, Sector 11 | 2026-10-12 | Food poisoning from buckwheat (kuttu) flour during Navratri  | 16 | 0 | too recent to judge | - | -
- Uttar Pradesh | Varanasi | Mangalpur village, Kashi Vidyapith block | 2026-10-24 | fever with joint pain (dengue/malaria claimed by villagers) | 10 | 4 | too recent to judge | - | -
- Uttar Pradesh | Amethi | Kotwa village | 2026-10-30 | suspected food poisoning (khasta from a fair) | 102 | 0 | too recent to judge | - | -
- Uttar Pradesh | Siddharthnagar | Kalanakhor Pedari and nearby villages | 2026-11-08 | suspected food poisoning (golgappa) | 150 | 0 | after the record ends | - | -
- Uttar Pradesh | Lucknow | Khandsara village, Malihabad | 2026-11-12 | Unexplained fever deaths of three siblings | 3 | 3 | after the record ends | - | -
- Uttar Pradesh | Muzaffarnagar | Nagwa village, Budhana | 2026-11-21 | Suspected food poisoning from carrot halwa at wedding feast | 100 | 0 | after the record ends | - | -
- Uttar Pradesh | Etawah | Mohri village, Takha | 2026-11-27 | Viral fever (dengue and malaria tests negative) | 45 | 0 | after the record ends | - | -
- Uttar Pradesh | Amroha | Shergarh village, Adampur police station area | 2026-11-29 | Suspected food poisoning after paneer at a bhaat feast | 50 | 0 | after the record ends | - | -
- Uttar Pradesh | Ballia | Bauldi village, Farsatar gram sabha, Belthara Road | 2026-12-01 | Unexplained deaths of two sisters; one neighbour found with  | 4 | 2 | after the record ends | - | -
- Uttar Pradesh | Basti | Mali Tola ward, Nagar Bazar nagar panchayat | 2026-12-03 | Measles | 10 | 1 | after the record ends | - | -
- Uttarakhand | Chamoli | Kimoli village, Narayanbagad block | 2026-06-13 | jaundice in children (contaminated water) | 10 | 0 | not in the record | - | -
- Uttarakhand | Pithoragarh | Kanar village, Bangapani tehsil | 2026-08-05 | viral illness and diarrhoea | 255 | 0 | not in the record | - | -
- Uttarakhand | Nainital | Jeolikote and nearby villages | 2026-09-07 | jaundice and diarrhoea (suspected water contamination) | 250 | 2 | in both | UK/NAI/2026/33/1361 | 0
- West Bengal | North 24 Parganas | private hospital, Barasat | 2026-01-29 | Nipah virus infection | 2 | 1 | in both | WB/PAR/2026/3/76 | 1

## The government record on its own, [2009, 25] to [2026, 41]
- 904 weekly reports read; 29,041 outbreak rows read; 28,229 outbreaks used.
- 21,102 outbreaks carry both dates (start and reporting): half were reported within 1 day, 94.5% within 7 days.
- 7,127 outbreaks (25.2%) are listed as "reported late" with no reporting date: half took at least 13 days, one in ten at least 45 days.
- At least 22.4% of all outbreaks took more than 7 days to be reported. The 7-1-7 target (Frieden and others, The Lancet, 2021) asks for detection within 7 days, notification within 1 day and first response within 7 days.
- The reports count 6,411 deaths; 2,487 of them were in outbreaks listed as reported late.
- The Dark Count: about 292 outbreaks have probably begun that the public record does not show yet (likely 170 to 520). It is an estimate from seventeen years of measured delays.

By State, whole record (outbreaks | listed late % | at least this % took over 7 days | late median at least, days):
- Maharashtra: 2,796 | 36.1 | 32.2 | 14
- Karnataka: 2,572 | 20.1 | 15.2 | 9
- Kerala: 2,417 | 30.1 | 29.2 | 16
- Tamil Nadu: 1,944 | 10.0 | 8.8 | 10
- Madhya Pradesh: 1,851 | 18.7 | 16.6 | 12
- Bihar: 1,668 | 40.8 | 37.5 | 13
- Assam: 1,583 | 27.7 | 26.2 | 14
- Odisha: 1,569 | 17.7 | 15.8 | 13
- Gujarat: 1,526 | 17.0 | 15.3 | 14
- West Bengal: 1,523 | 21.9 | 19.2 | 15
- Uttar Pradesh: 1,505 | 43.3 | 36.4 | 13
- Jharkhand: 1,172 | 23.3 | 21.6 | 13
- Chhattisgarh: 980 | 32.9 | 26.6 | 11
- Andhra Pradesh: 899 | 14.7 | 14.9 | 12
- Jammu and Kashmir: 758 | 20.4 | 19.8 | 14
- Rajasthan: 644 | 29.3 | 21.6 | 11
- Punjab: 560 | 8.0 | 6.2 | 12
- Uttarakhand: 322 | 17.4 | 18.9 | 12
- Haryana: 303 | 11.6 | 17.2 | 14
- Telangana: 241 | 18.3 | 13.7 | 8
- Arunachal Pradesh: 240 | 32.5 | 23.8 | 12
- Meghalaya: 229 | 40.2 | 32.8 | 13
- Himachal Pradesh: 182 | 23.6 | 19.8 | 11
- Manipur: 107 | 34.6 | 36.4 | 26
- Dadra and Nagar Haveli and Daman and Diu: 96 | 8.3 | 6.2 | 13
- Mizoram: 87 | 27.6 | 24.1 | 17
- Nagaland: 83 | 26.5 | 26.5 | 19
- Tripura: 75 | 20.0 | 22.7 | 14
- Puducherry: 73 | 37.0 | 17.8 | 7
- Delhi: 67 | 67.2 | 55.2 | 21
- Goa: 53 | 32.1 | 28.3 | 19
- Sikkim: 42 | 38.1 | 35.7 | 11
- Chandigarh: 32 | 34.4 | 40.6 | 14

By year (outbreaks | listed late %):
2009: 424 | 29.7, 2010: 967 | 33.5, 2011: 1,611 | 20.2, 2012: 1,538 | 27.1, 2013: 1,915 | 28.0, 2014: 1,513 | 25.8, 2015: 1,842 | 32.0, 2016: 2,585 | 37.4, 2017: 1,688 | 33.4, 2018: 1,498 | 36.8, 2019: 1,636 | 35.8, 2020: 539 | 30.6, 2021: 703 | 31.2, 2022: 992 | 21.6, 2023: 1,849 | 21.8, 2024: 3,018 | 10.7, 2025: 2,272 | 10.6, 2026: 1,639 | 11.2

By disease, the twelve most common (outbreaks | listed late %):
- Acute diarrhoeal disease: 7,700 | 17.0
- Food poisoning: 4,476 | 11.7
- Measles: 2,456 | 43.2
- Chickenpox: 2,424 | 31.2
- Dengue: 2,231 | 40.4
- Hepatitis A or E, jaundice: 1,732 | 27.6
- Fever, cause not established: 1,248 | 28.3
- Cholera: 885 | 16.3
- Chikungunya: 843 | 32.3
- Malaria: 735 | 28.3
- Mumps: 627 | 17.5
- Fever with rash: 374 | 27.8

## Why this matters, in one paragraph
A 2025 paper in The Lancet Regional Health - Southeast Asia (Kaviprawin, Raju, Sakthivel, Ramalingam; https://doi.org/10.1016/j.lansea.2025.100601) studied these same reports for 2018 to 2023 and wrote that the missing dates "prevented us from calculating the median reporting delay". Lag Phase measures what can be measured for every report since 2009, says plainly what is a floor, and then builds a second record from the news to see what the public record is missing and where its counts were never updated.

## How it was checked
- Every press outbreak the code did not find was searched for a second way, on every page of the year's reports, and the pages were read.
- Plain code opened every news page again: 101 of 102 English pages name the place the entry names; 161 of 177 pages carry the count the entry gives.
- The 21 entries that check left open were opened and read one by one by an AI model: 18 carry the count, 2 were corrected to what the page prints, 1 page refuses automatic readers.
- All the numbers are rebuilt by code from the raw rows; 76 automatic tests pass. The method, the checks and the limits are on method.html.

## Pages of the site
- index.html: the story. two-records.html: every press outbreak beside the government record. fix.html: what to fix, State by State. map.html: the map. app.html: look up a district. table.html: States, districts and diseases ranked. method.html: how it was read and checked. data/lag-phase-outbreaks.csv and data/lag-phase-fix-list.csv: downloads.
