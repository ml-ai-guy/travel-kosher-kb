# Proofreading list for `source/guide.txt`

Word content is machine-checked (`just check-reference` proves every page of `guide.txt` has exactly the PDF's words); only the order of words and the position of punctuation, brackets and footnote markers needs a human eye.

Check the page image (`source/pages/pNN.png`, made by `just extract`) against each line below.

## Conventions used

- Prose: one paragraph per line (printed line wraps joined); headings, list items, diagram labels on their own lines.
- Tables: one row per line, cells separated by ` | `, rightmost column first, header row first; an empty cell is left empty.
- Footnote markers sit where printed, directly after the word or punctuation (`החליבה.10`); footnote texts at the foot of the page, one per line, starting with their number.
- Page numbers (and the duplicated page number on pages 31-39) moved to the end of their page; diagrams flattened to one label per line, title first, branches right to left.

## Check these first: order decisions I am not sure of

- p2: advertisement page; order of blocks (event title, bookshelf title "בין דורות: גשרים וקשרים", book spines, locations, lecture list) is a layout choice. Price line: `שלוש הרצאות... חוויית למידה. ליחיד 50 ₪ >> לזוג 90 ₪` vs `... לזוג 90 ₪ >> ליחיד 50 ₪`.
- p2 line "נ ו שא א חד. 6 מ ו קדים." keeps the PDF's letter-spaced splits (merging would change tokens).
- p3: TOC written as `entry | page`.
- p5, p7, p9: diagrams flattened to one label per line (centre/title first, then branches right to left).
- p8, item 'ב) פתרון אפשרי': footnote 7 placed after the colon (`השו"ע:7`) vs before it (`השו"ע7:`).
- p10 Norway: `Bynes Beste Grovbrød.` - is "Grovbrød" its own item or part of "Bynes Beste"? kept as printed.
- p18: the summary is printed as two separate one-column tables side by side ("כשר ללא השגחה", right; "חייב השגחה", left). Written as two lists, right first, rather than one two-column table whose rows would pair unrelated items.
- p11 table header is a single cell spanning both columns: written `שם המדינה / האזור |`.
- p15 fn 35 "המקי.לים" is the PDF's own typo; kept.
- p20 summary bullets: the PDF prints a bullet before 'שיהודי ידליק...' (mid-sentence) and none before 'מותר לצרוך פרוסות סלמון...'. Written as the sentence reads: 'כאשר גוי מכין... יש להקפיד שיהודי ידליק... פעמיים.' one item, 'מותר לצרוך...' the next.
- p22 last table row `| | anchoa europea o aladroque |` is the wrapped end of the anchovy's Spanish name (one cell in print); kept as its own row as the table extraction has it, per instruction.
- p22 `Rape, ... Gallineta, Rodaballo,` and p23 `Bass, Sea Bass,`: the print shows a comma on the left of the Latin run (",Rodaballo", ",Bass"); read as a trailing comma. Could be a leading comma.
- p23 Marlin row: footnote marker 53 written `ה-CRC1 53` with a space, since `CRC153` would tokenise as one number. Last row `53 | | |` is the stray sliver from the table extraction.
- p1: the cover title "כשר בחו"ל" is extracted twice (the letters and their drop shadow); both copies kept at the top.
- p26: diagram branches written קפה then תה, and within each אסור before מותר (the right-hand box first); could equally be read מותר first.
- p40: `מונחית G.P.S.,` - the print shows ",G.P.S." (comma read as trailing).
- Throughout: where the print has an en dash in a Hebrew-Latin compound (`ב–Airbnb`, `ה–CRC1`, `מרץ–אפריל`) the PDF text layer has a hyphen; the hyphen is kept.
- p25 fn 57 `קה; שו"ת` normalises the printed `קה ;שו"ת`; p29 fn 71 keeps the printed `צב ; חלקת`.

## Questions for the Rabbi (content, not word order)

- p19 fn 44, fn 46 vs p21 table: the species table lists sturgeon (חדקן, Acipenser) among kosher fish with the note "לא כל המינים כשרים", while fn 46 says "החדקן (Acipencer) שנחשב דג טמא" and fn 44 gives it as an example of a fish without the kosher sign. Is sturgeon (and its caviar) forbidden, or are some species kosher? `fish-sturgeon` currently tells travellers the guide is inconsistent and to follow the stricter footnotes until this is settled.

- p26 diagram vs p11 milk table: "צ'אי הודי עם חלב בהודו בלבד" is permitted, but the India milk row allows only imported UHT milk ("חלב עמיד מיובא"). Is Indian chai made with local milk permitted in India (and if so, why does the milk restriction not apply), or only chai made with imported UHT milk? `chai-india` notes the tension.

- p34 fn 40: "אם מפעיל עבור קבוצה שיש בה גויים, אזי אם ברור שהיה עושה זה גם עבור הגויים מצד עצמם, אין צורך בכך שיהיו רוב יהודים (שו"ע או"ח רעו, ו)." Shulchan Aruch OC 276:6 speaks of a majority of non-Jews. Is "רוב יהודים" what is meant, or is it a slip for "רוב גויים" (the non-Jews need not be the majority)? shabbat-elevator-global renders it as 'the share of Jews in the group does not matter' and quotes the words.

## Every table row and every line mixing Hebrew with Latin text, by page

### Page 2

- `לתכנית הכנסים ברחבי הארץ ולרכישת כרטיסים היכנסו לאתר www.tzohar.org.il`

### Page 3

- `הקדמה | 4`
- `כשרות מזון בחו"ל | 5`
- `מבוא: איך שומרים כשרות בחו"ל? | 5`
- `פרק א: כשרות בטיסה ובנמל התעופה | 7`
- `פרק ב: כשרות הלחם בחו"ל | 8`
- `פרק ג: חלב ומוצריו | 11`
- `פרק ד: משקאות אלכוהוליים | 15`
- `פרק ה: דגים | 19`
- `פרק ו: "אכילה בחוץ" - אכילה במסעדה צמחונית, בית קפה וערכת הקפה | 24`
- `פרק ז: מוצרים בסיסיים שניתן לקנות ללא השגחה ברוב המדינות בעולם | 27`
- `פרק ח: הכשרת צימר או דירה | 28`
- `שבת בחו"ל | 31`
- `מבוא | 31`
- `פרק א: נסיעות בערב שבת ובשבת | 31`
- `פרק ב: שהייה במלון ובצימר בשבת | 34`
- `פרק ג: טיולים ובילויים בשבת | 36`
- `מהדורה שנייה (מורחבת) | תמוז תשע"ח`

### Page 5

- `ברור מאליו כי ישנו הבדל בין נסיעה לחופשה עם הילדים ובין חופשה זוגית-רומנטית או נסיעת עסקים. ישנו הבדל בין שהייה בצימר או בדירה כשאתם מבשלים לעצמכם כמו ב-Airbnb ובין שהייה במלון. סגנון החופשה או הנסיעה שלכם והשאלה אם אתם מתבססים על ארוחות שאתם מכינים בעצמכם – ישפיעו על ההתנהלות שלכם גם מבחינת הכשרות. לכן, אנו ממליצים להתארגן לפי הרשימה הבאה:`

### Page 6

- `5 שו"ת יחוה דעת ה, נד; שו"ת מנחת יצחק ז, סב. כמו כן כך שמעתי לא פעם מפוסקי ועד הכשרות KLBD – Beit Din of London ומפוסקי ועד הכשרות OU – Orthodox Union.`

### Page 7

- `בטיסות של חברות התעופה הזרות אין שום ודאות שתקבלו ארוחה כשרה, וכך אף לגבי כרטיס טיסה של "אל-על" כאשר בפועל הטיסה מתבצעת בחברה אחרת ("שותפות קוד" – code share). בכל הזמנת טיסה יש לציין בשעת ההזמנה שאתם מעוניינים בארוחה כשרה, ויש לוודא באתר האינטרנט של החברה לפחות 48 שעות מראש שאכן תוגש ארוחה כשרה ומומלץ לבדוק זאת פעם נוספת בשעת הכרטוס. אם זכיתם לשדרוג ממחלקה למחלקה, עליכם לבדוק מחדש את נושא הארוחה הכשרה. בטיסות חֶסֶך (Low-cost) בדרך כלל אין ארוחה סדירה אלא מכירה של מוצרים שונים, ובחברות תעופה זרות אלו לרוב מוצרים לא כשרים.`
- `בטיסת code share`
- `טיסות שכר וטיסות low-cost`

### Page 9

- `בארצות רבות באירופה מכניסים ללחם שומן מן החי (טרף, כמובן) או משמנים את התבניות בשומן אסור. בארצות אחרות (בעיקר בדרום אמריקה) ישנה תקנה ממשלתית להוסיף ללחם אחוז מסוים של חלב (מה שכמובן הופך את הלחם לחלבי). 'האימולספיירים' – חומרים מתחלבים שמטרתם לקשור מים וחלבונים (בטווח E420–E475), חומרי תפיחה ומשפרי אפייה המבוססים על אנזימים וחומצה אסקורבית (E300) – גם כל אלה בעייתיים מבחינת כשרותם.`
- `רושם בסיסי (אם כי לא גורף) שיכול לעזור לנו להבין אם הלחם שלפנינו עשוי להיות כשר, נוכל לקבל מהתבוננות ברשימת הרכיבים וחומרי הגלם. אם נמצא שם חומרים מתחלבים, אמוגלטורים או חומרי הלחה בטווח E470a–E495, זו אינדיקציה ברורה שהלחם אסור באכילה (אלא אם כן יש עליו השגחה). הוא הדין לגבי לחם המכיל ethylic alcohol (מצוי בעיקר בלחמים ללא גלוטן ובלחמים הנמכרים בחנויות טבע). נזכיר שוב כי לחמים רבים עשויים להיות חלביים.`

### Page 10

- `המדינה | הלחם הכשר | הערות`
- `איטליה | במאפיות, לחם הנקרא panini | יש לבדוק שאינו מכיל struto (שומן) ושהתבניות אינן משומנות במרגרינה.`
- `אנגליה | Kingsmill, Hovis | בכשרות SKA בית הדין הספרדי ובכשרות KLBD. יש לוודא סימון על המוצר, כי לא כל הלחמים כשרים.`
- `גיאורגיה | שוטיס פורי (ידוע גם כ"לאבאש") | דומה בצורתו לפיתה עירקית, נאפה בטאבון ייעודי. ניתן בקלות לאפותו כ"פת ישראל" על ידי הדלקת האש בטבון.`
- `| לחם לבן – כיכר לחם הדומה בצורתה ללחם הרגיל בישראל. | יש לוודא שהלחם לא חומם מחדש בתנור של בעלי הגסט-האוס או המלון וכן שלא מדובר בלחם שהם אפו בעצמם.`
- `גרמניה ואוסטריה | Bauern Brot ולחמניות בשם Wasser Brotchen |`
- `דרום ומרכז אמריקה | Bimbo | הלחם מקמח מלא בלבד.`
- `הודו | צ'פאטי, נאן | עשויים להיות חלביים.`
- `יוון | psomi | זהו לחם הנמכר במאפיות. מגיע בצורת כיכר גדולה, חומה וקשה מבחוץ.`
- `ירדן | פיתות |`
- `מצרים | פיתות |`
- `מקסיקו | Bimbo | הלחם מקמח מלא בלבד.`
- `נורווגיה | Molde bakeri, Martin Nordby, Brennåsen, bakehuset, Kristiana Brød | יש לבדוק שהלחמים אינם חלביים. הסוגים הבאים אינם כשרים: Møllhausen, Krististølsbrød, Bakerns Ferske Gourmetloff, Molde Bakeri Bynes Beste Grovbrød.`
- `ספרד | אין לחם כשר בחנויות הרגילות. | הלחם מכיל שומן מן החי.`
- `פולין | אין לחם כשר בחנויות הרגילות. | ישנן טורטיות כשרות (שברכתן המוציא) בשם: poco loco.`
- `פורטוגל | אין לחם כשר בחנויות הרגילות. | הלחם מכיל שומן מן החי.`
- `צ'כיה | Meste macher: all kinds (KG) | כל הסוגים.`
- `| Dr Schär: all kinds – gluten free | רק ללא גלוטן.`
- `| Wasa | הסוגים הבאים בלבד: Knäckebrot Köstlich, Roggen dünn, Rustikal, Sesam, Vollkorn, Mjolk (M) (KG)`
- `צרפת | Baguette non moule, Baguette tradicional |`
- `קרואטיה | Spar | מצוי ברשתות השיווק.`
- `רוסיה | כל לחם גרוזיני בחזקת כשר. | על פי הוראת רבני הקהילות.`
- `שוויץ | Ruchbrot, halbweisbrot | מצוי ברשתות migros, coop.`
- `תורכיה | לחם פשוט במאפיות הנקרא sade ekmek | לקנות במאפיות קטנות ולא ברשתות שיווק.`

### Page 11

- `שם המדינה / האזור |`
- `מדינות האיחוד האירופי | כל מוצרי חלב ניגר ועמיד ללא תוספות`
- `מדינות מזרח אירופה (מלבד מדינות שהיו שייכות לברית המועצות) | כל מוצרי חלב ניגר ללא תוספות`
- `מדינות אירופאיות שהיו שייכות לברית המועצות | חלב עמיד מיובא מאירופה בלבד`
- `רוסיה ומדינות חבר העמים | חלב טרי ועמיד בלבד`
- `ארצות הברית וקנדה | כל מוצרי חלב ניגר ועמיד ללא תוספות`
- `מקסיקו, מרכז ודרום אמריקה | כל מוצרי חלב ניגר ועמיד ללא תוספות`
- `דרום אפריקה | כל מוצרי חלב ניגר ועמיד ללא תוספות`
- `הודו | חלב עמיד מיובא בלבד (מאוסטרליה, ניו זילנד, אירופה או ארצות הברית וקנדה)`
- `ארצות המזרח | כל מוצרי חלב ניגר ועמיד ללא תוספות המיובאים מאירופה, אוסטרליה או ניו זילנד`
- `אוסטרליה, ניו זילנד ופפואה | כל מוצרי חלב ניגר ועמיד ללא תוספות`

### Page 13

- `באשר לגבינות הרכות, לכאורה היה מקום לומר כי הן לא כלולות בגזירה שהרי הן מיוצרות על ידי מחמצת או שאריות חמאה כפי שהסברנו לעיל. תרביות של חיידקים מוכנסות לחלב וגורמות לירידת החומציות שלו ולקרישת השומנים.25 ערוך השולחן אסר את כל סוגי הגבינות ואילו הרב משה פיינשטיין זצ"ל התלבט האם הגבינות הרכות אמנם אסורות.26 בשו"ת שרידי אש כתב להתיר במקום שיש מחסור במוצרים כשרים.27 כיום, גבינת פילדלפיה המפורסמת, שהיא למעשה גבינת שמנת (33% אחוז שומן), מצויה ברוב המקומות תחת השגחת OU. אולם אין להסיק מכך שהיא כשרה בכל מקום בעולם, משום שכמעט כל גבינה רכה זקוקה לחומרים מייצבים שלא תמיד מגיעים ממקור כשר (ארגוני כשרות אחרים באירופה ובארצות הברית סומכים על היתר השרידי אש ועל דבריו של האגרות משה, ומתירים גבינות רכות שאין בהן מגבן המיוצרות במחמצת או בשיטת הטפטוף).`

### Page 15

- `31 מאלט (malt) – גרעיני שעורה שהונבטו לאחר שהושרו במים לכמה שעות, ואז קלו אותם בהתאם לרמה הנדרשת לסוג הבירה המבוקש; ככל שהקלייה חזקה יותר הבירה כהה יותר.`

### Page 16

- `בעבר הייתה הוודקה מוצר פשוט וזול, אולם בשנים האחרונות היא מקבלת מעמד יוקרתי ומחייבת דיון מחודש בשאלת כשרותה. רוב הוודקה האיכותית מיוצרת מחיטה או שעורה (Absolut השוודית, Grey Goose הצרפתית, Van Gogh ההולנדית). ישנם מעט סוגי וודקה המיוצרים מחומרים אחרים (Chopin הפולנית – מתפוחי אדמה; Wyborowa – משיפון).36`
- `רוב מותגי הוודקה המפורסמים בעולם ידועים ככשרים. קיימים בשוק האלכוהול עשרות מותגי וודקה בטעמים העלולים להיות בעייתיים מבחינת הכשרות בגלל תמציות הטעם שנוספו להם. כך למשל לגבי הוודקה פינלד (הוודקה הנצרכת ביותר בישראל): רוב המותגים של פינלנדיה כשרים, אולם Finlandia Blackcurrant, Finlandia Cranberry וכן Finlandia Lime אינם כשרים כיוון שאין ודאות לגבי מרכיבים מסוימים בהם.37`
- `1) רוב סוגי הוויסקי בעולם מיושנים בחביות bourbon שלא הכילו יין כלל. על אלו נכתבה תשובה של הרב אשר פדווא מבית הדין בלונדון והם מותרים ללא ספק.`
- `2) ויסקי sherry cask מותר לכל הדעות: טעם היין אינו מורגש, מדובר בחביות ישנות או שרק חלק מהוויסקי התיישן ב-sherry cask (ומותר מדין "זה וזה גורם").`
- `3) ויסקי special cask (או כינוי דומה) שיושן בכוונה בחביות יין (בדרך כלל יין ספרדי כמו pedro ximenez) וטעם היין חזק ומורגש יותר. הפוסקים התירו על פי הנודע ביהודה בסימן נו המקל בטעם יין שאינו היין עצמו, ועל פי הט"ז והאגרות משה הפוסקים שבמקרה זה היין בטל ביחס של אחד לשישה (עובדתית ייתכן שיש אפילו ביטול בשישים לשיטות המחמירות).`
- `4) Special finish, triple cask או double matured – מיושן תחילה בחביות רגילות ולאחר מכן`

### Page 17

- `1) Blanco – טקילה צלולה ושקופה האהובה בברים ובמסיבות כיוון שאפשר להכין ממנה קוקטיילים. טקילה זו מבוקבקת מיד לאחר הזיקוק השני.`
- `2) Oro – טקילה לא מיושנת בעלת צבע זהבהב בדרך כלל בתוספת מעט קרמל.`
- `3) Reposado – טקילה שיושנה 6–8 שבועות בחביות עץ אלון בעל צבע זהב וטעם עז.`
- `4) Añejo – יושנה בחביות עץ אלון במשך שנה עד שלוש שנים. צבעה חום והיא בעלת נוכחות חזקה, אחוזי אלכוהול גבוהים ולפעמים טעם מעושן.`
- `בייצור טקילה משתמשים תמיד בשמרים שנוצרו באופן טבעי בתהליך התסיסה של הטקילה ולכן אין הם מהווים בעיה. כאמור, כדי ליצור את ה-reposado ואת ה-añejo משתמשים בחביות שנקנו ממזקקות ויסקי (לרוב Jack Daniel's ו-Johnnie walker). מזקקות הטקילה מקפידות שאלו יהיו חביות ויסקי ולא חביות יין, ולכן מבחינת הכשרות גם סוגיית החביות אינה בעיה.41`
- `הערה חשובה: בשנים האחרונות, עם הגידול בצריכת הטקילה בעולם, אפשר למצוא בשוק שני סוגי בקבוקים: הסוג האחד הוא טקילה שבוקבקה במקסיקו עצמה. על הבקבוק כתוב puro agave ו-Hecho en Mexico. בטקילה זו, כאמור, אין שום חשש כשרות.`
- `הסוג השני הוא בקבוקים שעליהם נכתב Tequila Mixto טקילה זו מיוצאת במכלים ממקסיקו למדינות אחרות ומבוקבקת שם. לגביה ייתכנו בעיות כשרות בגלל הובלה במכלים שאינם כשרים, הוספה של חומרי גלם אסורים (כמו טעמים או חיזוק באלכוהול אסור) ועוד. מובן מאליו שאין לצרוך טקילה כזו ללא אישור כשרות. רק בטקילה שיוצרה ובוקבקה במקסיקו אין בעיות כשרות.`
- `40 את הטקילה מפיקים מהפינייה (piña), הפקעת של צמח האגבה הכחולה. הצמח עצמו בעל עלים ארוכים וקוצניים והפקעת דומה לאננס ענק. למעשה מדובר בתהליך יקר למדי משום שהצמח מגיע לבשלות במשך 8–12 שנים לאחר שתילתו. הפינייה הבשלה מבושלת בתנור מסורתי של אבן שחורה (horno) או בדוד קיטור כדי לפרק את העמילן לסוכר שתוסס בעזרת שמרים. העיסה שנוצרת מועברת למכלי תסיסה מנחושת למשך יומיים. בשלב זה נוצר נוזל בעל ריכוז אלכוהולי נמוך, ואותו מעבירים לזיקוק שני לקבלת המשקה.`
- `41 כיוון שוויסקי נחשב חמץ עולה השאלה האם יישון הטקילה בחביות הוויסקי הופך אותה לחמץ. בשאלה זו אנו נתקלים בהבדל מעניין. ועדי הכשרות הגדולים בעולם אינם מחשיבים טקילה שיושנה בחביות ויסקי כחמץ, אבל יהודי מקסיקו במשך דורות רבים ועד היום נמנעים מלשתות את הטקילה reposado ו-añejo בפסח ומסתפקים רק ב-Blanco.`

### Page 18

- `רוב מותגי הרום המפורסמים (Bacardi, Capitan Morgan) נחשבים כשרים (Negrita אינו כשר!). רום בטעמים חייב אישור כשרות (ל-Bacardi ישנם כמה מותגים כאלה ולא כולם כשרים) וכך גם משקה המבוסס על רום (Breezer וכדומה). לפסח יש צורך בכשרות מיוחדת.`

### Page 19

- `בהלכה קיימים גם סימנים נוספים:43 לדגים הטורפים (למשל כריש) יש ראש מחודד (המסייע לשחייה מהירה ותקיפה במים) והפה נמצא בתחתית הראש; לדגים הטהורים יש בדרך כלל ראש עגול ופה הנמצא בקדמת הראש.44 כל יצור שאין לו עמוד שדרה נחשב טמא (פרט לחגבים טהורים); לדג הטהור יש תמיד שדרה (המאפשרת את פתיחת הדג לאכילה). לכל הדגים בעלי הקשקשת והסנפיר יש שלפוחית שחייה (swim bladder או fish maw; בין מערכת העיכול לשדרה) המאפשרת להם לשלוט בציפה שלהם.45`
- `יש ספקות לגבי כמה סוגי דגים, כגון: הדגים המעופפים נחשבים בדרך כלל טהורים; מרלין כחול, שקשקשיו חודרים לתוך עורו ואינם נקלפים, בעבר נהגו לאסרו וכיום מקובל להתירו (מלבד העדה החרדית); דג החזיר (Balistes), שקשקשיו מחוברים זה לזה ואינם נקלפים.48 ישנם אלפי סוגי דגים וקשה לגבש רשימה שלמה של סוגי הדגים הטהורים והטמאים. מדי פעם מנסים ועדי הכשרות השונים להרכיב רשימה כזו. מוכרות הרשימות שהכינו הרב ישראל לוינגר (מאור לכשרות, חלק ב), ד"ר אטץ (עבור ארגון OU), הרב ליפשיץ ופרופסור שפירנגר, אולם הן אינן שלמות.`
- `46 עיינו: עבודה זרה מ ע"א (מבחינה זואולוגית הדגים הטמאים מטילים ביצים ומשריצים מבפנים בעוד שהדגים הטהורים מטילים ביצים בחוץ והזכר מפרה אותן במים). יוצא דופן הוא החדקן (Acipencer) שנחשב דג טמא אך מטיל את הביצים השחורות וממנו מפיקים את הקוויאר המפורסם.`

### Page 21

- `שם הדג | שם באנגלית | שם בספרדית | הערות`
- `בתרן | Surgeonfish | Trata de pez | לצעירים אין קשקשים`
- `חדקן | Sturgeon | Acipenser | לא כל המינים כשרים`
- `אלבולה | Albula | Macabijo |`
- `אנבס | Anabas | Anábasis |`
- `בלאק קוד | Black Cod | Bacalao Negro | הקשקשים נמצאים בחלק המרכזי של הגוף בין שני הסנפירים העליונים`
- `קרפיון | Sea crap | Crapa | נקרא גם Marbelfish`
- `| Herring smelt | Argentina \ Argentinidea | נקרא גם Great silver smelt`
- `דקר | Indian driftfish | Savorin indio |`
- `| Ruff | acerina | נקרא גם Australian Salmon, אולם לא מדובר בזן של דג הסלמון`
- `סמלט | Smelt | Eperlanos, Capallenas | נקרא גם Silverside הקשקשים נמצאים בקדמת הגוף, מאחורי הסנפיר הקדמי בצד`
- `וויטפיש | Whitebait | Barbus | גם הוא נקרא Silverside. נחשב יחסית נגוע בתולעים`
- `סקלר | Flagfin | Legrato | נקרא גם Aulopus או Flagfin. הקשקשים נמצאים במרכז הגוף בצד תחת הסנפיר הגבי`
- `- | Spider fish | - | סוג של סרדין. הקשקשים נמצאים במרכז הגוף תחת הסנפיר הגבי`
- `שיפודן | Garfish | Aguja \ belone belone |`
- `חניתן | Needlefish | Agujón | נקרא גם Keel Jawed או Needlefish. הדג דק וראשו מאורך. הקשקשים דקים וקטנים מאוד`
- `בריל | Brill | Remol, Rumbo, corujo |`

### Page 22

- `שם הדג | שם באנגלית | שם בספרדית | הערות`
- `רעפנון | Ocean whitefish | Rape, Faneca, Merluza, Lenguado, Maruca, Bacalao, Cabracho, Congrio, Gallineta, Rodaballo, |`
- `רעפנון | Tilefish | Blanquillo | הזנב לא מפוצל`
- `צנינית | Green mackerel Blue mackerel Golden mackerel | Caballa | יש מחמירים לאוסרם אך למעשה יש להם קשקשים בגודל מ"מ וכן הורו הפוסקים בארצות הברית`
- `סמרנון | Mackerel round Scad | Mackarel \ verdel |`
- `אריאן | Leerfish | Lichia amia |`
- `סריולה | Yellowtail | Jurel |`
- `כחלון | Pompano | Pompano |`
- `- | Moonfish | Pez luna |`
- `קטסטומוס | Sucker | - | נקרא גם Bufallo fish. הקשקשים נמצאים במרכז בצדי הגוף`
- `חמנוני | Rock bass | Robalo | נקרא גם Red eye. הקשקשים נמצאים במרכז בצדי הגוף`
- `דג שמש | Sunfish | Mola Mola |`
- `בס שחור | Black bass | Lobina |`
- `בס לוע קטן | Smallmouth bass | Boca pequeño |`
- `אכנס | Milkfish | Chanos chanos |`
- `- | Fingerfin | - | יש לדג כמה תתי מינים וכולם כשרים`
- `- | Wolf herring | Arenque lobo | חסר סנפיר עליון, קשקשים במרכז בצדי הגוף`
- `אמנון מושט | Tilapia | Tilapia |`
- `טברנון דג כלב | St. peters fish | Tilapia | נקרא גם Tristam`
- `- | Shad | Alosa | נקרא גם King of herring או Twaite shad`
- `כסיף | Silver carp | crapa |`
- `דג מעופף דאון | Flying gurnard, flyingfish | Aleta de Vela | בעל קשקשים אך יש לגביו מחלוקת`
- `אנשובי | Anchovy | boquerón, bocarte, |`
- `| | anchoa europea o aladroque |`

### Page 23

- `שם הדג | שם באנגלית | שם בספרדית | הערות`
- `זאב מים | Pike | Luccio |`
- `שיבוט | Code fish | Bacalao |`
- `מרלן | Merlan | Merlan |`
- `- | Goldeye, mooneye | - |`
- `דג משה רבנו (הליבוט) | Dab, Halibut | limanda |`
- `מפרשן | Sailfish | Pes vela | דומה בצורתו לדג החרב אך בעל קשקשים דקים`
- `נסיכת הנילוס | Victoria pereche | Perca del nilo |`
- `זאב ים | Whiting | - |`
- `לברק | Bass, Sea Bass, | Lubina |`
- `לברק הסלע | White bass | - |`
- `| Whitefish | Merlán |`
- `טרוטה (פורל) | Trout | Trucha | יש כמה סוגים`
- `רד דראם | Red Drum | Corbina \ Corvina |`
- `- | Queenfish | - |`
- `סקומברון | Spanish Mackerel | caballa, macarela xarda | הקשקשים קטנים מאוד`
- `טונה | Tuna | Atún |`
- `| Buffalo fish \ Suckers | - |`
- `דניס | Red snapper | Huachinango |`
- `דניס (דג ציפורה) | Snapper | Huachinango |`
- `מפרשן | Marlin | Marlin | היה ספק ובשנים האחרונות הוכרע שכשר על פי פסק של הגר"ש אלישיב וכן הובא ברשימות ה-CRC1 53`
- `| Redfin \ European Perch | Perca \ Perca del rio |`
- `מוסר | Redfish | - |`
- `לוקוס (דקר) | Grouper | Mero |`
- `אמנון | Tilapia/ Cichlids | Tilapia |`
- `סלמון | Atlantic Salmon, Pacific Salmon, Red Salmon | Salmon |`
- `53 | | |`
- `53 הרב לוינגר מכשיר אבל ב-OU אוסרים.`

### Page 26

- `תה: לצמח התה (הקמליה – camellia) יש שני זנים עיקריים: ההודי והסיני. הזנים נבדלים זה מזה בכמות העלים וגודלם, ומנעד ייבוש העלים וחמצונם יוצר סוגי תה שונים. חלק מחכמת עיבוד התה הוא המומחיות למנוע פטריות ועובש על העלים במשך תהליך החמצון, מה שיהפוך את התה לבלתי ראוי.`
- `לאחר הקטיף שמתבצע באביב ובסתיו, לרוב ידנית, מתחיל התהליך הבא: קמילה – הנחת העלים בשמש כדי לאדות את שאריות המים ולעודד התפרקות החלבונים לחומצות קפאין שידגישו את טעמו של התה. חמצון – העלים מונחים במקום אפל וקריר, מתחילים לתסוס ואז משתחררות חומצות הטאנין הנותנות לתה את טעמו וצבעו האופייני. ככל שהחמצון גבוה יותר צבעו של התה כהה יותר וכך יכול היצרן לשלוט על טעמו. קיבוע (fixation) – הפסקת החמצון על ידי חימום מבוקר. ייבוש – גלגול העלים לרצועות למיצוי מלא של הארומה שבעלים וייבוש העלים בשיטות שונות (בשמש, וואקום, אוויר חם). חלק מסוגי התה דורשים יישון כדי למצות את פוטנציאל הטעם.`
- `תה שחור (במזרח נקרא "תה אדום") – העלים מתחמצנים לחלוטין והעיבוד נעשה בטמפרטורה של 20–30 מעלות צלזיוס. הוא מסומן לרוב CTC (ראשי התיבות של התהליך: crush, tear, curl).`
- `כל עוד מדובר בתה העשוי מעלי התה בלבד, התה אמור להיות כשר. הבעיה היא שסוגים רבים אינם עשויים מתה אלא מ"שאר ירקות" – מנטה, פירות ועשבים. גם בגלל הרתיעה מקפאין יש המעדיפים תה שאינו מכיל תה. לחלק מסוגי תה מוסיפים תמציות טעם; תערובת התה האנגלית המפורסמת ארל גריי (Earl Gray) מעורבת בשמן תפוזי ברגמוט.62`
- `לסיכום:63 בתה טהור אין בעיית כשרות ולרוב החברות הגדולות (lipton, twinings, tazo) יש מוצרים כשרים המופיעים ברשימות ועדי הכשרות וניתן לקנות בשווקים את העשבים בתפזורת. "תה בטעמים" או "תה פירות" אין לצרוך בלי כשרות. במשקאות קלים המכונים "תה קר", מחמת ריבוי חומרי הגלם, נדרש אישור כשרות.`

### Page 27

- `דגני בוקר: ברוב המדינות דגני הבוקר הפשוטים ביותר מסוג Kellogg's נחשבים כשרים (גם מחיטה המלאה).`
- `דגני בוקר של Kellogg's | הסוג הפשוט בלבד`
- `חלב סויה | ללא שום תוספת`
- `טחינה גולמית | ללא שום תוספת`
- `ירקות קפואים לסוגיהם | לא צ'יפס קפוא`
- `מיצים טריים בלבד | לבדוק שאין תוספת מיץ ענבים`
- `סלמון מעושן | בדרך כלל מגיע עם השגחה או סמל כשרות`
- `פסטה טרייה וקשה | לא פסטה ממולאת`
- `פטריות בקופסה | רק במים ומלח ולא בחומץ`
- `ריבות | לא אדומות, ויש לבדוק שאינן מכילות מיץ ענבים`

### Page 28

- `בשנים האחרונות ישנה תופעה שכיחה של משפחות רבות מעדיפות להתאכסן בחופשתן בצימרים או בדירות שמושכרות במנגנון כלכלה משתפת (CBPP – כדוגמת Airbnb או Homeaway; אדם פרטי המשכיר את ביתו לתיירים). אין ספק שיש לכך יתרון גם מבחינת הנוחות וגם מבחינת הכשרות, כיוון שכך אפשר לפקח בצורה טובה על הכלים, המטבח, חומרי גלם והבישול.`

### Page 29

- `סוג הכלי | האם ניתן להכשיר?`
- `כלי חרס, חרסינה ופורצלן67 | אם השתמשו בהם בחם לא ניתן להגעיל. כלי חרס ששהה בו אוכל קר לכמה ימים, יש מי שהקל על ידי הגעלה.68`
- `כלי זכוכית | לדעת השו"ע אין צריך להכשיר ודי בשטיפה ולדעת הרמ"א לא ניתן להגעיל.69 יש רבים הסוברים שגם לדעת הרמ"א ניתן להכשיר כלי זכוכית חסיני אש (כמו פיירקס).70 נמצא שמי שמקל לאכול מאכלים קרים בכלי זכוכית יש לו על מה לסמוך.`
- `כלי מתכת | הגעלה או ליבון.`
- `כלי פלסטיק | נהגו להקל להגעיל בתנאי שאין בהם חריצים.71`
- `כלים עם ידיות | כאשר הידית מחוברת היטב לכלי ואין חריץ שבו מצטברות שאריות מאכל, יש להקל ולהכשיר.72`
- `הכלי / הציוד | דרך ההכשרה | הערות`
- `זכוכית | ניתן לסמוך על הדעות המקילות ולהשתמש בלי הכשרה74 | פיירקס ניתן להגעיל`
- `חרס | לא ניתן להכשיר |`
- `טוסטר | לא ניתן להכשיר |`
- `כיור | עירוי רותחים | נהגו להקל אפילו בכלי חרס75`

### Page 30

- `הכלי / הציוד | איך מכשירים | הערות`
- `כיריים של גז | מעיקר הדין לא דרושה הכשרה76 | ניתן להדר ולעטפן בנייר כסף`
- `כיריים חשמליות או קרמיות | כנ"ל | יש המהדרים לערות מים רותחים אם אפשר או להבעיר למידת החום המקסימלית`
- `מדיח כלים | הפעלה בתוכנית המלאה והחמה ביותר עם כמות משמעותית של סבון | יש לבדוק שהמסננים נקיים משאריות מאכל`
- `מיקרוגל | חימום מים בכוס חד פעמית עד שהתא מתמלא באדים | עירוי רותחים על צלחת הזכוכית`
- `מחבת | ליבון77 | נהגו לא להכשיר וכדאי להביא מהבית`
- `סכו"ם ממתכת | הגעלה |`
- `קומקום חשמלי | מעיקר הדין אינו צריך הגעלה כי מיועד למים בלבד | יש המכשירים על ידי הרתחת מים`
- `תנור אפייה | חימום התנור לחום מקסימלי למשך מחצית השעה78 | יש להקפיד שהתנור נקי ללא שאריות מאכל. בתנור פירוליטי יש להפעיל את התוכנית הפירוליטית`
- `תבנית אפייה | לא ניתן להכשיר | ניתן להשתמש לאחר ציפוי התבנית בנייר כסף מכל צדדיה`

### Page 32

- `15 עיינו: שו"ת ציץ אליעזר א, כא; רץ כצבי שבת א; פניני הלכה שבת ב, יב; שו"ת במראה הבזק בכתובת: https://www.yeshiva.org.il/midrash/19659.`

### Page 40

- `מערכת טכנולוגית ייחודית מונחית G.P.S.,`
- `מערך הכשרות של צהר | צהר פיקוח מזון | 073-3321901 | kashrut@tzohar.org.il`
- `יום ראשון | י"א תמוז (24.6) | 19:00 | מסעדת דוסה בר, בן יהודה 188 תל אביב`

## Which countries each group contains

Group membership decides which ruling a traveller gets, so check it against the guide's wording. Generated from `tools/data/groups.tsv` (`just group-membership`). A country links up only to its most specific containers: Estonia links to the European Union and to the European former Soviet states, not also to Eastern Europe or Europe, which it reaches through them. A country whose groups do not already lead to its continent also links to the continent (Egypt: Arab countries and Africa).

Exceptions are not taken out of a group unless the country was never in it: South Africa stays in Africa (its own ruling overrides `…-africa`), China and India stay in the Far East (their own rulings override). Turkey is not an Arab country and is not in `arab-countries`.

- **European Union** (`eu`, "מדינות האיחוד האירופי", page 11; inside Europe): Austria (AT), Belgium (BE), Bulgaria (BG), Croatia (HR), Cyprus (CY), Czechia (CZ), Denmark (DK), Estonia (EE), Finland (FI), France (FR), Germany (DE), Greece (GR), Hungary (HU), Ireland (IE), Italy (IT), Latvia (LV), Lithuania (LT), Luxembourg (LU), Malta (MT), Netherlands (NL), Poland (PL), Portugal (PT), Romania (RO), Slovakia (SK), Slovenia (SI), Spain (ES), Sweden (SE).
- **Eastern Europe** (`eastern-europe`, "מדינות מזרח אירופה", page 11; inside Europe): Albania (AL), Bosnia and Herzegovina (BA), Bulgaria (BG), Croatia (HR), Czechia (CZ), the group European former Soviet states, Hungary (HU), Montenegro (ME), North Macedonia (MK), Poland (PL), Romania (RO), Serbia (RS), Slovakia (SK), Slovenia (SI).
- **European former Soviet states** (`former-ussr-europe`, "מדינות אירופאיות שהיו שייכות לברית המועצות", page 11; inside Eastern Europe): Belarus (BY), Estonia (EE), Latvia (LV), Lithuania (LT), Moldova (MD), Ukraine (UA).
- **Russia and the CIS** (`russia-and-cis`, "רוסיה ומדינות חבר העמים", page 11; inside Global): Armenia (AM), Azerbaijan (AZ), Belarus (BY), Kazakhstan (KZ), Kyrgyzstan (KG), Moldova (MD), Russia (RU), Tajikistan (TJ), Turkmenistan (TM), Uzbekistan (UZ).
- **Arab countries** (`arab-countries`, "מדינות ערב", page 11; inside Global): Algeria (DZ), Bahrain (BH), Comoros (KM), Djibouti (DJ), Egypt (EG), Iraq (IQ), Jordan (JO), Kuwait (KW), Lebanon (LB), Libya (LY), Mauritania (MR), Morocco (MA), Oman (OM), Palestinian Territories (PS), Qatar (QA), Saudi Arabia (SA), Somalia (SO), Sudan (SD), Syria (SY), Tunisia (TN), United Arab Emirates (AE), Yemen (YE).
- **Far East** (`far-east`, "ארצות המזרח", page 11; inside Asia): Bangladesh (BD), Bhutan (BT), Brunei (BN), Cambodia (KH), China (CN), Hong Kong (HK), India (IN), Indonesia (ID), Japan (JP), Laos (LA), Macao (MO), Malaysia (MY), Maldives (MV), Mongolia (MN), Myanmar (MM), Nepal (NP), North Korea (KP), Philippines (PH), Singapore (SG), South Korea (KR), Sri Lanka (LK), Taiwan (TW), Thailand (TH), Timor-Leste (TL), Vietnam (VN).
- **Latin America** (`latin-america`, "אמריקה הלטינית", page 16; inside Global): Argentina (AR), Bolivia (BO), Brazil (BR), Chile (CL), Colombia (CO), Costa Rica (CR), Cuba (CU), Dominican Republic (DO), Ecuador (EC), El Salvador (SV), Guatemala (GT), Honduras (HN), Mexico (MX), Nicaragua (NI), Panama (PA), Paraguay (PY), Peru (PE), Puerto Rico (PR), Uruguay (UY), Venezuela (VE).
- **Central and South America** (`central-and-south-america`, "מרכז ודרום אמריקה", page 11; inside Global): Argentina (AR), Belize (BZ), Bolivia (BO), Brazil (BR), Chile (CL), Colombia (CO), Costa Rica (CR), Ecuador (EC), El Salvador (SV), Falkland Islands (FK), French Guiana (GF), Guatemala (GT), Guyana (GY), Honduras (HN), Nicaragua (NI), Panama (PA), Paraguay (PY), Peru (PE), Suriname (SR), Uruguay (UY), Venezuela (VE).

Continents (UN M49 regions, Hebrew names from CLDR): Africa (page 11, "מדינות אפריקה"), Asia, Europe (page 16), North America (with Central America and the Caribbean), Oceania, South America (page 27). Departures from M49: Cyprus is put in Europe (it is in the EU; M49 says Asia). Antarctica (AQ) links straight to global. Turkey, Georgia, Armenia and Azerbaijan stay in Asia as in M49.

Decisions the guide does not state outright (please confirm or correct):

- **Eastern Europe** is read in the Cold-War sense, the former communist states of Europe, because the guide's own exception "(מלבד מדינות שהיו שייכות לברית המועצות)" shows it counts former Soviet states as Eastern European. So it holds Poland, Czechia, Slovakia, Hungary, Romania, Bulgaria, the former Yugoslav states and Albania, plus the European former Soviet states as a sub-group. The EU members among them (PL, CZ, SK, HU, RO, BG, SI, HR) are in both the EU and Eastern Europe; for milk the two rows differ ("ניגר ועמיד" against "ניגר"), so these are expected ties in `eval/ties.md`.
- **European former Soviet states** are Estonia, Latvia, Lithuania, Belarus, Ukraine and Moldova. Russia is not included because the next row of the milk table names it separately.
- **Caucasus**: Armenia and Azerbaijan are CIS members, so they are in "Russia and the CIS" and not in the European former Soviet states (M49 counts them as Asia). Georgia left the CIS in 2009 and the guide does not place it, so Georgia is in Asia only and has no group ruling for milk. If the Rabbi means "Russia and the CIS" as all the non-European former Soviet republics, Georgia should be added to `russia-and-cis`.
- **Russia and the CIS** uses formal membership at the time of the 2024 edition: Belarus and Moldova are in it as well as in the European former Soviet states, so for milk they will show as ties ("עמיד מיובא מאירופה בלבד" against "טרי ועמיד בלבד"). Ukraine (left 2018) and Georgia (left 2009) are not.
- **Question: Turkmenistan.** It is only an associate member of the CIS. It is included in "Russia and the CIS", so it gets that row's milk ruling ("חלב טרי ועמיד בלבד"). Should it?
- **Arab countries** are the 22 members of the Arab League, including the Palestinian Territories, Comoros, Djibouti, Mauritania and Somalia. The African ones are also in Africa; for milk both say the same.
- **Far East ("ארצות המזרח")**: East Asia, South-East Asia and the South Asian countries Israeli travellers mean by "the East" (India, Nepal, Sri Lanka, Bangladesh, Bhutan, Maldives). Not Pakistan, Afghanistan or Iran. India, China and Japan, which the guide names separately, are members and their own rulings override.
- **Latin America ("אמריקה הלטינית")**, controller ruling R11: the Spanish- and Portuguese-speaking states of the Americas only: Mexico, Guatemala, Honduras, El Salvador, Nicaragua, Costa Rica, Panama, Cuba, Dominican Republic, Puerto Rico, Colombia, Venezuela, Ecuador, Peru, Bolivia, Chile, Argentina, Uruguay, Paraguay and Brazil. It is not nested over Central and South America, so Belize, Guyana, Suriname, the Falklands and French Guiana do not inherit the guide's Latin America beer permission. Haiti and the French Caribbean are out: page 18 itself separates "הקריביים הספרדיים" from the French and Dutch Caribbean. Both Latin America and Central and South America span two continents, so each links up to global; a member country also links to its own continent (Brazil: Latin America, Central and South America, South America).
- **Central and South America ("מרכז ודרום אמריקה")** is geographic, as the milk row reads it: the seven Central American states and South America (with French Guiana and the Falklands). Mexico is not in it, because the bread table lists "מקסיקו" and "דרום ומרכז אמריקה" as separate rows and the milk table names "מקסיקו, מרכז ודרום אמריקה"; Mexico gets its own rulings.
- **Not made into groups**: "ארצות הברית וקנדה" and "אוסטרליה, ניו זילנד ופפואה" (milk table) and "גרמניה ואוסטריה" (bread table) are pairs or triples of countries, so their rulings are written per country. "פפואה" is read as Papua New Guinea. "ארצות צפוניות כמו שבדיה, פינלנד ורוסיה" (page 15) is an open list of examples and is not a group.
- **EU outermost regions** (French Guiana, Guadeloupe, Martinique, Réunion, Mayotte, Saint Martin) have their own ISO codes and are not in the EU group; they are legally part of France. Say if they should be.
- **Israel** is the traveller's home. The bundle's `-global` rulings mean "abroad" (חו"ל). Israel stays an ordinary Asian territory in the graph, but the connector must not answer questions about Israel from this bundle's `-global` rulings. This is a note for the connector design.
- **Kosovo (XK)** has no entry because pycountry (ISO 3166-1) does not list it. It can be added later as `kosovo` in Eastern Europe.
- **Group aliases** name exactly the group's set. Wider or narrower names were removed: "former USSR" and "Baltic states" on the European former Soviet states, "Southeast Asia" and "East Asia" on the Far East, "Caribbean" on North America, "Central America" on Central and South America, and "Eastern Bloc" on Eastern Europe.
- **England and Scotland** are not ISO 3166-1 countries. The guide's "אנגליה" (bread, whisky) and "סקוטלנד" (whisky, smoked salmon) are aliases of `united-kingdom`.

Hebrew names: countries from CLDR (Babel `Locale("he")`), without CLDR's trailing parenthetical (so "הונג קונג", "מקאו", "מיאנמר", with "בורמה" as an alias), and with the guide's own spellings added as aliases where they differ (תורכיה, גיאורגיה, צ'כיה, שוויץ, שבדיה, צ'ילה, ג'מייקה, פורטו-ריקו, אנגליה, סקוטלנד, פפואה). Group names are the guide's words on the page given. Continents and global use the CLDR names (אסיה, צפון אמריקה, אוקיאניה, העולם); the guide does not name Asia, North America or Oceania. Africa, Europe and South America use the guide's words, which match CLDR.

## Table place names

How each place named in the bread (p10), milk (p11) and alcohol-summary (p18) tables became territory stems (`tools/data/table-map.tsv`). A single country named plainly (איטליה → `italy`, הודו → `india` …) is not listed. A row naming several places gives one ruling per place, each with the row's whole text.

- p10 "אנגליה" → `united-kingdom` (England is not an ISO 3166-1 country; "אנגליה" is an alias of the United Kingdom).
- p10 "גרמניה ואוסטריה" → `germany` and `austria`, same text.
- p10 "דרום ומרכז אמריקה" → the group `central-and-south-america`.
- p10 "צ'כיה" → `czechia`; "תורכיה" → `turkey`; "גיאורגיה" → `georgia`.
- p10 Georgia's second row (empty place cell, "לחם לבן …") and Czechia's second and third rows (Dr Schär, Wasa) are continuations: they join `bread-georgia` and `bread-czechia`.
- p11 "מדינות האיחוד האירופי" → `eu`; "מדינות מזרח אירופה (מלבד מדינות שהיו שייכות לברית המועצות)" → `eastern-europe` (the exception is carried by `milk-former-ussr-europe`); "מדינות אירופאיות שהיו שייכות לברית המועצות" → `former-ussr-europe`; "רוסיה ומדינות חבר העמים" → `russia-and-cis`; "ארצות המזרח" → `far-east`.
- p11 "ארצות הברית וקנדה" → `united-states` and `canada`.
- p11 "מקסיקו, מרכז ודרום אמריקה" → `mexico` and `central-and-south-america`.
- p11 "אוסטרליה, ניו זילנד ופפואה" → `australia`, `new-zealand` and `papua-new-guinea` ("פפואה" read as Papua New Guinea).
- p18 "בירה נקייה ללא תוספות (אירופה, ארצות הברית, קנדה, אמריקה הלטינית, דרום אפריקה, רוסיה, אוסטרליה, ניו זילנד ופפואה, תורכיה)" → `europe` (the continent), `united-states`, `canada`, `latin-america`, `south-africa`, `russia` (the country, not the CIS group), `australia`, `new-zealand`, `papua-new-guinea`, `turkey`.
- p18 "בירה מיובאת בהודו, סין, ארצות המזרח, יפן, אפריקה ומדינות ערב" → `india`, `china`, `far-east`, `japan`, `africa` (the continent), `arab-countries`. The Arab countries of Africa get two equal rulings with the same text (listed in `eval/ties.md`).
- p18 "ויסקי (תוצרת: אנגליה, סקוטלנד, אירלנד, יפן)" and "טקילה (מיוצרת ומבוקבקת במקסיקו בלבד)": the places say where the drink is made, not where the traveller is, so these are `whisky-global` and `tequila-global` and the places stay in the ruling text. **Please confirm.**
- p18 items with no place, and the whole "חייב השגחה" list, are `<drink>-global`. "בירות עם תוספות וטעמים" is `flavoured-beer-global`, under the category `flavoured-beer`, which sits under `alcohol` (not inside `beer`, R19) and cross-references `beer` under See also, so it does not read as a ruling on all beer and plain-beer rulings do not cover flavoured beer. The p18 table makes no `beer-global`; the hand-written `beer-global` (R21) holds the pp15–16 prose on beer without a place (permitted when made in a country with a developed brewing tradition and without additives, subject to chadash). Plain beer in a place the p18 list does not name therefore gets only that conditional `beer-global` (see `eval/not-covered.md`).
- `milk-former-ussr-europe` lists `milk-eastern-europe` as its broader ruling, because the group European former Soviet states sits inside Eastern Europe in the territory graph, although the guide's Eastern Europe row excludes those states ("מלבד מדינות שהיו שייכות לברית המועצות"). Governing is unaffected: for Ukraine, say, the former-Soviet ruling is the more specific and is the one returned.
- p29–30 kashering tables have no place: one `<utensil>-global` ruling per row. Glass and earthenware appear in both p29 tables ("סוג הכלי" and "הכלי / הציוד"); each has one ruling holding both rows.

Fish stems (`fish-<first English name>`), pp21–23: the p22 anchovy row's wrapped Spanish line "anchoa europea o aladroque" is part of `fish-anchovy`; the p23 sliver `53 | | |` is skipped. Where the English cell is an evident misprint, the stem and title use the correct name; the `## Ruling` lines keep the guide's text and `Also known as:` carries both names:

- "Sea crap" (Hebrew קרפיון, carp; Spanish Crapa) → `fish-sea-carp`, title "Sea carp".
- "Code fish" (Hebrew שיבוט, cod; Spanish Bacalao) → `fish-cod`, title "Cod".
- "Victoria pereche" (Hebrew נסיכת הנילוס, Nile perch; Spanish Perca del nilo) → `fish-victoria-perch`, title "Victoria perch" (also called Nile perch).

Other stems and titles: "Green mackerel Blue mackerel Golden mackerel" (one cell, no separator) → `fish-green-mackerel`, title "Green, blue and golden mackerel"; "Tilapia/ Cichlids" → `fish-tilapia-cichlids` (the p22 "Tilapia" row is `fish-tilapia`); "Mackerel round Scad" → `fish-mackerel-round-scad`, title "Mackerel scad (round scad)". Titles of rows listing several English names join them ("Dab and halibut", "Bass and sea bass").
