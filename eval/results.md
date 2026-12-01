# Retrieval test results

Instance: `https://graphrag-travel-kosher.us-east.true-mcp.com/mcp`. Run on 2026-11-30 with `just eval`; the questions are in `eval/questions.tsv`. Each tool was asked for its top 10; a number is the rank of the first expected entry, `miss` means it was not in the top 10. `query_kb` calls use `context_only`, so they show what retrieval found, not the written answer.

## Hits in the top 5

| Kind | Questions | hybrid_search | search_entities | query_kb naive | query_kb default |
| --- | --- | --- | --- | --- | --- |
| hebrew | 10 | 9/10 | 2/10 | 9/10 | 5/10 |
| english | 10 | 10/10 | 10/10 | 10/10 | 8/10 |
| lookup | 9 | 9/9 | 8/9 | 9/9 | 8/9 |
| keyword | 14 | 12/14 | 3/14 | 13/14 | 9/14 |

## Every question

| ID | Kind | Question | Expected | hybrid_search | search_entities | query_kb naive | query_kb default |
| --- | --- | --- | --- | --- | --- | --- | --- |
| h01 | hebrew | איזה לחם אפשר לאכול בספרד? | `BREAD_SPAIN` | 2 | miss | 2 | miss |
| h02 | hebrew | אפשר לשתות חלב בפורטוגל? | `MILK_EU` | 4 | miss | 2 | 7 |
| h03 | hebrew | האם מותר לשתות בירה ביפן? | `BEER_JAPAN` | miss | miss | miss | 1 |
| h04 | hebrew | מה הדין בחמאה בארצות הברית? | `BUTTER_UNITED_STATES` | 3 | miss | 1 | 8 |
| h05 | hebrew | איך מכשירים את המטבח בדירת נופש? | `KITCHEN_KASHERING_GLOBAL`, `GUIDE_KASHERING_HOLIDAY_KITCHEN` | 1 | 1 | 1 | 1 |
| h06 | hebrew | מותר לעלות במעלית במלון בשבת? | `SHABBAT_ELEVATOR_GLOBAL` | 2 | miss | 5 | 2 |
| h07 | hebrew | איך יודעים אם דג כשר? | `FISH_GLOBAL`, `GUIDE_FISH_IDENTIFICATION` | 1 | miss | 2 | 1 |
| h08 | hebrew | האם וודקה צריכה הכשר? | `VODKA_GLOBAL` | 1 | miss | 1 | 1 |
| h09 | hebrew | מה מותר לאכול בארוחת הבוקר במלון? | `HOTEL_BREAKFAST_GLOBAL` | 1 | 1 | 1 | miss |
| h10 | hebrew | מותר לשתות צ'אי בהודו? | `CHAI_INDIA` | 1 | miss | 1 | miss |
| e01 | english | Is Lurpak butter bought in Denmark kosher without certification? | `BUTTER_EUROPE` | 4 | 3 | 3 | miss |
| e02 | english | Can I drink milk labelled "lait entier UHT" bought in France? | `MILK_EU` | 1 | 1 | 1 | 4 |
| e03 | english | Spanish bread label: "pan de molde, contiene manteca de cerdo" | `BREAD_SPAIN` | 2 | 2 | 1 | 1 |
| e04 | english | German beer labelled "Hefeweizen, Brauerei" bought in Munich | `BEER_EUROPE` | 4 | 5 | 1 | miss |
| e05 | english | Japanese can labelled "ビール" bought in Tokyo | `BEER_JAPAN` | 2 | 3 | 1 | 1 |
| e06 | english | Is whisky aged in sherry casks allowed? | `WHISKY_GLOBAL` | 2 | 2 | 1 | 1 |
| e07 | english | Tequila with "mixto" on the label | `TEQUILA_GLOBAL` | 1 | 1 | 3 | 3 |
| e08 | english | Can I use the electric kettle in my hotel room? | `ELECTRIC_KETTLE_GLOBAL`, `HOTEL_COFFEE_KIT_GLOBAL` | 1 | 1 | 1 | 1 |
| e09 | english | Smoked salmon from a supermarket in Norway, no supervision | `SMOKED_SALMON_GLOBAL` | 2 | 1 | 2 | 4 |
| e10 | english | Bread in Italy with "Emulgatore E471" in the ingredients | `BREAD_ITALY` | 1 | 1 | 1 | 1 |
| l01 | lookup | milk in Portugal | `MILK_EU` | 5 | 4 | 3 | miss |
| l02 | lookup | bread in Spain | `BREAD_SPAIN` | 1 | 1 | 1 | 1 |
| l03 | lookup | beer in Germany | `BEER_EUROPE` | 1 | miss | 1 | 1 |
| l04 | lookup | butter in Canada | `BUTTER_CANADA` | 1 | 1 | 1 | 1 |
| l05 | lookup | milk in China | `MILK_CHINA` | 1 | 1 | 1 | 1 |
| l06 | lookup | bread in Georgia | `BREAD_GEORGIA` | 1 | 1 | 1 | 1 |
| l07 | lookup | tortilla in Mexico | `TORTILLA_LATIN_AMERICA` | 1 | 1 | 1 | 1 |
| l08 | lookup | beer in Egypt | `BEER_AFRICA`, `BEER_ARAB_COUNTRIES` | 2 | 3 | 1 | 1 |
| l09 | lookup | milk in Estonia | `MILK_EU`, `MILK_FORMER_USSR_EUROPE` | 2 | 1 | 2 | 2 |
| l10 | lookup | milk in Turkey | no ruling expected (top 3 shown) | MILK_ARAB_COUNTRIES, BEER_TURKEY, BREAD_TURKEY | MILK_ARAB_COUNTRIES, MILK_FORMER_USSR_EUROPE, MILK_EASTERN_EUROPE | MILK_ARAB_COUNTRIES, MILK_EASTERN_EUROPE, MILK_RUSSIA | MILK_EASTERN_EUROPE, MILK_ARAB_COUNTRIES, MILK_FORMER_USSR_EUROPE |
| k01 | keyword | חלב | `MILK`, `GUIDE_DAIRY_MILK` | 1 | miss | 1 | 2 |
| k02 | keyword | בחלב | `MILK`, `GUIDE_DAIRY_MILK` | 2 | miss | 1 | miss |
| k03 | keyword | החלב | `MILK`, `GUIDE_DAIRY_MILK` | 1 | miss | 1 | 1 |
| k04 | keyword | גבינה | `CHEESE`, `GUIDE_DAIRY_CHEESE`, `CHEESE_GLOBAL` | 1 | miss | 1 | 4 |
| k05 | keyword | הגבינה | `CHEESE`, `GUIDE_DAIRY_CHEESE`, `CHEESE_GLOBAL` | 1 | miss | 1 | 1 |
| k06 | keyword | גבינות | `CHEESE`, `GUIDE_DAIRY_CHEESE`, `CHEESE_GLOBAL` | 2 | miss | 1 | 2 |
| k07 | keyword | בירה | `BEER`, `GUIDE_ALCOHOL_BEER`, `BEER_GLOBAL` | 6 | miss | 1 | 2 |
| k08 | keyword | הבירה | `BEER`, `GUIDE_ALCOHOL_BEER`, `BEER_GLOBAL` | 1 | miss | 2 | 1 |
| k09 | keyword | חלב בפורטוגל | `MILK_EU` | miss | miss | miss | miss |
| k10 | keyword | חו״ל | `GETTING_STARTED`, `GUIDE_INTRO_KEEPING_KOSHER_ABROAD` | 1 | miss | 5 | miss |
| k11 | keyword | חו"ל | `GETTING_STARTED`, `GUIDE_INTRO_KEEPING_KOSHER_ABROAD` | 1 | miss | 4 | miss |
| k12 | keyword | Chazon Ish milk | `GUIDE_DAIRY_MILK`, `MILK_EU` | 3 | 2 | 1 | miss |
| k13 | keyword | food coloring jam | `JAM_GLOBAL` | 1 | 1 | 4 | 4 |
| k14 | keyword | milk | `MILK`, `GUIDE_DAIRY_MILK` | 5 | 2 | 1 | 1 |

## Misses and what came back instead

- h01 · search_entities: nothing
- h01 · query_kb default: TERRITORIES_INDEX, RULINGS_INDEX, CATEGORIES_INDEX
- h02 · search_entities: nothing
- h03 · hybrid_search: BEER_CANADA, BEER_UNITED_STATES, BEER_LATIN_AMERICA
- h03 · search_entities: nothing
- h03 · query_kb naive: GUIDE_ALCOHOL_BEER, BEER_UNITED_STATES, BEER_CANADA
- h04 · search_entities: nothing
- h06 · search_entities: SHABBAT_HOT_WATER_GLOBAL, SHABBAT_HOTEL_CHECKOUT_GLOBAL
- h07 · search_entities: nothing
- h08 · search_entities: nothing
- h09 · query_kb default: BREAD_GLOBAL, SHABBAT_HOTEL_DINING_GLOBAL, BREAD_NORWAY
- h10 · search_entities: nothing
- h10 · query_kb default: FISH_SHAD, FISH_YELLOWTAIL, FISH_GOLDEYE
- e01 · query_kb default: SYMBOLS_INDEX, SMOKED_SALMON_GLOBAL, GUIDE_INTRO_KEEPING_KOSHER_ABROAD
- e04 · query_kb default: BEER_GLOBAL, BREAD_GERMANY, BEER
- l01 · query_kb default: MILK_EUROPE, MILK_SOUTH_AMERICA, MILK_MEXICO
- l03 · search_entities: BEER_GLOBAL
- k01 · search_entities: FISH_BRILL
- k02 · search_entities: FISH_BRILL, FISH_ANABAS
- k02 · query_kb default: FISH_ANABAS, FISH_BRILL, FISH_DAB
- k03 · search_entities: nothing
- k04 · search_entities: nothing
- k05 · search_entities: nothing
- k06 · search_entities: GUIDES_INDEX, BRANDS_INDEX
- k07 · search_entities: nothing
- k08 · search_entities: nothing
- k09 · hybrid_search: GUIDE_DAIRY_MILK, TOASTER_GLOBAL, FISH_TROUT
- k09 · search_entities: nothing
- k09 · query_kb naive: TOASTER_GLOBAL, FISH_TROUT, FLAVOURED_BEER_GLOBAL
- k09 · query_kb default: MILK_EUROPE, MILK_SOUTH_AMERICA, MILK_MEXICO
- k10 · search_entities: nothing
- k10 · query_kb default: SYMBOLS_INDEX, GUIDE_INTRO_BISHUL_NOCHRI, FISH_ANCHOVY
- k11 · search_entities: nothing
- k11 · query_kb default: SYMBOLS_INDEX, SHABBAT_JOURNEYS_GLOBAL, TEA_GLOBAL
- k12 · query_kb default: MILK, MILK_NEW_ZEALAND, MILK_AUSTRALIA
