#!/bin/bash
# Renders the Chapters 5 to 8 graphics and overlays into the film folder.
export PATH="/c/Program Files/nodejs:$PATH"
G="/d/ACViO/Bengaluru - The City Running Out Of Room/05 Videos/Graphics"
mkdir -p "$G/Overlays" out/batch
mp4() { npx remotion render "$1" "out/batch/$2.mp4" --crf 14 >/dev/null 2>&1 && cp "out/batch/$2.mp4" "$G/" && echo "ok $2" || echo "FAIL $2"; }
ov()  { npx remotion render "$1" "out/batch/$2.mov" --codec=prores --prores-profile=4444 --image-format=png --pixel-format=yuva444p10le --props="$3" >/dev/null 2>&1 && cp "out/batch/$2.mov" "$G/Overlays/" && echo "ok $2" || echo "FAIL $2"; }
mp4 CH05-S01-ChapterCard CH05_S01_chapter_card_v1
mp4 CH05-S03-Exodus CH05_S03_exodus_map_v1
mp4 CH05-S06-Rent CH05_S06_rent_line_v1
mp4 CH05-S07-Languages CH05_S07_languages_107_v1
mp4 CH06-S01-ChapterCard CH06_S01_chapter_card_v1
mp4 CH06-S02-RunTimeline CH06_S02_how_city_is_run_v1
mp4 CH06-S03-ManyHands CH06_S03_many_hands_v1
mp4 CH06-S04-GrowthBill CH06_S04_growth_bill_v1
mp4 CH06-S05-Guarantees CH06_S05_five_guarantees_v1
mp4 CH06-S06-Prices CH06_S06_prices_changed_v1
mp4 CH07-S01-ChapterCard CH07_S01_chapter_card_v1
mp4 CH07-S02-KaveriRoute CH07_S02_kaveri_route_v2
mp4 CH07-S03-UnderCity CH07_S03_under_the_city_v1
mp4 CH07-S05-Reservoir2023 CH07_S05_reservoir_2023_v1
mp4 CH07-S06-Borewells CH07_S06_borewells_dry_v1
mp4 CH07-S07-Supply CH07_S07_supply_stage5_v1
mp4 CH07-S09-Reservoir2026 CH07_S09_reservoir_2026_v1
mp4 CH08-S01-Monsoon CH08_S01_monsoon_2026_v1
mp4 CH08-S02-HowLong CH08_S02_how_long_v1
mp4 CH08-S03-CensusForm CH08_S03_census_form_v1
mp4 CH08-S06-EndCard CH08_S06_end_card_v2
ov OV-Stamp CH05_S02_ov_stamp_mar2020_v1 '{"text":"25 MARCH 2020","sub":"LOCKDOWN"}'
ov OV-Place CH05_S02_ov_orr_empty_v1 '{"name":"OUTER RING ROAD","sub":"APRIL 2020"}'
ov OV-Stamp CH05_S05_ov_stamp_2022_v1 '{"text":"2022","sub":"BACK TO THE OFFICE"}'
ov OV-Fact CH05_S07_ov_seven_districts_v1 '{"kicker":"KARNATAKA, SINCE 2011","big":"7 districts","sub":"have fewer people than before"}'
ov OV-Place CH06_S07_ov_unfinished_flyover_v1 '{"name":"EJIPURA FLYOVER","sub":"WORK BEGAN IN 2017"}'
ov OV-Stamp CH07_S04_ov_stamp_sep2022_v1 '{"text":"SEPTEMBER 2022"}'
ov OV-Fact CH07_S04_ov_rain_one_day_v1 '{"kicker":"BENGALURU URBAN, ONE DAY","big":"79.2 mm","sub":"of rain, with nowhere to go"}'
ov OV-Fact CH07_S06_ov_tanker_price_v1 '{"kicker":"TANKER PRICE CAP, MARCH 2024","big":"Rs 1,200","sub":"for 12,000 litres"}'
ov OV-Fact CH07_S07_ov_fine_v1 '{"kicker":"FINE FOR WASTING DRINKING WATER","big":"Rs 5,000","sub":"most cases were car washing"}'
ov OV-Fact CH07_S08_ov_supply_line_v1 '{"kicker":"PIPED SUPPLY TO THE CITY","big":"2,225","sub":"million litres a day, and the cranes keep turning"}'
ov OV-Stamp CH08_S04_ov_stamp_summer2027_v1 '{"text":"SUMMER 2027"}'
echo DONE
