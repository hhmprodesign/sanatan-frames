"""Our own rashifal and numerology sentences, in English and Hindi.

Everything here was written for the Mantras app. Nothing is copied or
reworded from any website or book; the astrology rules behind each line
(which houses are good for which planet, nakshatra natures, planet
friendships) are traditional, common knowledge.

Each list of options says the same thing in different words, so the text
changes from day to day without changing its meaning.
"""

ORD_EN = ['1st', '2nd', '3rd', '4th', '5th', '6th', '7th', '8th', '9th', '10th', '11th', '12th']
ORD_HI = ['पहले', 'दूसरे', 'तीसरे', 'चौथे', 'पाँचवें', 'छठे', 'सातवें', 'आठवें', 'नौवें', 'दसवें', 'ग्यारहवें', 'बारहवें']

RASHI_EN = ['Mesh', 'Vrishabh', 'Mithun', 'Kark', 'Simha', 'Kanya', 'Tula', 'Vrishchik', 'Dhanu', 'Makar', 'Kumbh', 'Meen']
RASHI_HI = ['मेष', 'वृषभ', 'मिथुन', 'कर्क', 'सिंह', 'कन्या', 'तुला', 'वृश्चिक', 'धनु', 'मकर', 'कुंभ', 'मीन']

NAKSHATRA_EN = ['Ashwini', 'Bharani', 'Krittika', 'Rohini', 'Mrigashira', 'Ardra', 'Punarvasu', 'Pushya', 'Ashlesha', 'Magha', 'Purva Phalguni', 'Uttara Phalguni', 'Hasta', 'Chitra', 'Swati', 'Vishakha', 'Anuradha', 'Jyeshtha', 'Mula', 'Purva Ashadha', 'Uttara Ashadha', 'Shravana', 'Dhanishta', 'Shatabhisha', 'Purva Bhadrapada', 'Uttara Bhadrapada', 'Revati']
NAKSHATRA_HI = ['अश्विनी', 'भरणी', 'कृत्तिका', 'रोहिणी', 'मृगशिरा', 'आर्द्रा', 'पुनर्वसु', 'पुष्य', 'आश्लेषा', 'मघा', 'पूर्वा फाल्गुनी', 'उत्तरा फाल्गुनी', 'हस्त', 'चित्रा', 'स्वाति', 'विशाखा', 'अनुराधा', 'ज्येष्ठा', 'मूल', 'पूर्वाषाढ़ा', 'उत्तराषाढ़ा', 'श्रवण', 'धनिष्ठा', 'शतभिषा', 'पूर्वा भाद्रपद', 'उत्तरा भाद्रपद', 'रेवती']

# Traditional nakshatra natures: fixed, movable, swift, soft, fierce, sharp, mixed.
NAKSHATRA_NATURE = ['swift', 'fierce', 'mixed', 'fixed', 'soft', 'sharp', 'movable', 'swift', 'sharp',
                    'fierce', 'fierce', 'fixed', 'swift', 'soft', 'movable', 'mixed', 'soft', 'sharp',
                    'sharp', 'fierce', 'fixed', 'movable', 'movable', 'movable', 'fierce', 'fixed', 'soft']

NATURE = {
    'fixed': (
        'The Moon is in {nak} nakshatra, a steady star. Work meant to last, like saving, planting or setting up the home, goes well today.',
        'चंद्रमा {nak} नक्षत्र में है, जो स्थिर नक्षत्र है। आज बचत, पौधा लगाना या घर से जुड़े लंबे समय के काम अच्छे रहेंगे।'),
    'movable': (
        'The Moon is in {nak} nakshatra, a moving star. Travel, errands and fresh changes are favoured today.',
        'चंद्रमा {nak} नक्षत्र में है, जो चर नक्षत्र है। आज यात्रा, बाहर के काम और नए बदलाव के लिए समय अच्छा है।'),
    'swift': (
        'The Moon is in {nak} nakshatra, a quick star. Short tasks, buying and selling, and learning something new go smoothly.',
        'चंद्रमा {nak} नक्षत्र में है, जो क्षिप्र नक्षत्र है। छोटे काम, खरीद-बिक्री और कुछ नया सीखना आसानी से होगा।'),
    'soft': (
        'The Moon is in {nak} nakshatra, a gentle star. A good day for friendship, music, new clothes and kind words.',
        'चंद्रमा {nak} नक्षत्र में है, जो मृदु नक्षत्र है। मित्रता, संगीत, नए वस्त्र और मीठी बातचीत के लिए दिन शुभ है।'),
    'fierce': (
        'The Moon is in {nak} nakshatra, a fierce star. Avoid starting new things today; finish old tasks with patience.',
        'चंद्रमा {nak} नक्षत्र में है, जो उग्र नक्षत्र है। आज नई शुरुआत टालें और पुराने काम धैर्य से पूरे करें।'),
    'sharp': (
        'The Moon is in {nak} nakshatra, a sharp star. Stay away from arguments; it is a good day to give up a bad habit.',
        'चंद्रमा {nak} नक्षत्र में है, जो तीक्ष्ण नक्षत्र है। बहस से दूर रहें; किसी बुरी आदत को छोड़ने के लिए दिन अच्छा है।'),
    'mixed': (
        'The Moon is in {nak} nakshatra, a mixed star. Daily routine work is fine, but keep big risks for another day.',
        'चंद्रमा {nak} नक्षत्र में है, जो मिश्र नक्षत्र है। रोज़ के काम ठीक चलेंगे, पर बड़ा जोखिम किसी और दिन लें।'),
}

# The Moon's house from your rashi (Chandra gochar). 1, 3, 6, 7, 10, 11 are
# good; 4, 8, 12 need care; 2, 5, 9 are mixed (same rule as the app).
MOON_HOUSE = [
    [  # 1
        ('The Moon is in your own rashi, so the mind feels light and settled. Time with family will be pleasant.',
         'चंद्रमा आपकी ही राशि में है, इसलिए मन हल्का और शांत रहेगा। परिवार के साथ समय अच्छा बीतेगा।'),
        ('With the Moon passing through your rashi, you will feel fresh and sure of yourself. A small new start can go well.',
         'चंद्रमा आपकी राशि से गुज़र रहा है, आप ताज़गी और आत्मविश्वास महसूस करेंगे। कोई छोटी नई शुरुआत सफल हो सकती है।'),
        ('A calm and comfortable day. Good food and good company are likely.',
         'आज का दिन शांत और आरामदायक रहेगा। अच्छा भोजन और अच्छे लोगों का साथ मिल सकता है।'),
    ],
    [  # 2
        ('The Moon is in your 2nd house of money and speech. Some extra spending may come up, so keep your words soft.',
         'चंद्रमा आपके दूसरे भाव (धन और वाणी) में है। कुछ अतिरिक्त खर्च हो सकता है, इसलिए बोलचाल में नरमी रखें।'),
        ('Money matters need a second look today. Speak gently with family, and a pending matter will settle.',
         'आज पैसों के मामलों को दोबारा देखें। परिवार से प्यार से बात करें, कोई अटका मामला सुलझ सकता है।'),
        ('A mixed day for the purse. Plan purchases before you go out, and avoid lending money today.',
         'खर्च के मामले में दिन मिला-जुला है। बाहर जाने से पहले खरीदारी की सूची बना लें और आज उधार देने से बचें।'),
    ],
    [  # 3
        ('The Moon in your 3rd house gives courage. Efforts bring results and brothers or sisters will be helpful.',
         'चंद्रमा तीसरे भाव में साहस बढ़ा रहा है। मेहनत का फल मिलेगा और भाई-बहनों का साथ मिलेगा।'),
        ('A day of energy and bold steps. Short trips, calls and messages work in your favour.',
         'आज उत्साह रहेगा और आप हिम्मत से कदम उठाएँगे। छोटी यात्राएँ, फोन और संदेश आपके हक़ में रहेंगे।'),
        ('Confidence is high today. Speak up for what you want and finish a task you have been avoiding.',
         'आज आत्मविश्वास ऊँचा है। जो चाहते हैं उसे खुलकर कहें और टाला हुआ काम पूरा करें।'),
    ],
    [  # 4
        ('The Moon is in your 4th house, so the mind may feel a little uneasy. Rest well and stay patient at home.',
         'चंद्रमा चौथे भाव में है, इसलिए मन थोड़ा बेचैन रह सकता है। अच्छा आराम करें और घर में धैर्य रखें।'),
        ('Small worries about home or health may come up. Keep the day simple and take care of your mother or elders.',
         'घर या सेहत को लेकर छोटी चिंताएँ हो सकती हैं। दिन को सरल रखें और माँ या बड़ों का ध्यान रखें।'),
        ('Go slow today. Drive carefully and keep important papers safe.',
         'आज धीरे चलें। वाहन सावधानी से चलाएँ और ज़रूरी काग़ज़ सँभालकर रखें।'),
    ],
    [  # 5
        ('The Moon is in your 5th house. The mind may wander, so keep your focus on one task at a time.',
         'चंद्रमा पाँचवें भाव में है। मन भटक सकता है, इसलिए एक समय पर एक ही काम पर ध्यान दें।'),
        ('A mixed day. Children and studies need your attention, and quick decisions are best avoided.',
         'दिन मिला-जुला रहेगा। बच्चों और पढ़ाई पर ध्यान दें, और जल्दबाज़ी के फ़ैसलों से बचें।'),
        ('Creative ideas will come, but do not take money risks today. Some prayer will calm the mind.',
         'नए विचार आएँगे, पर आज पैसों का जोखिम न लें। थोड़ी पूजा-प्रार्थना से मन शांत रहेगा।'),
    ],
    [  # 6
        ('The Moon in your 6th house helps you beat obstacles. Pending work gets done and health improves.',
         'चंद्रमा छठे भाव में बाधाओं पर जीत दिला रहा है। रुके काम पूरे होंगे और सेहत में सुधार होगा।'),
        ('Rivals stay quiet and you stay ahead. A good day to clear old dues or finish hard work.',
         'विरोधी शांत रहेंगे और आप आगे रहेंगे। पुराना हिसाब चुकाने या कठिन काम निपटाने के लिए दिन अच्छा है।'),
        ('Your hard work is noticed today. Routine tasks move fast and the body feels stronger.',
         'आज आपकी मेहनत पर लोगों की नज़र पड़ेगी। रोज़ के काम तेज़ी से होंगे और शरीर में फुर्ती रहेगी।'),
    ],
    [  # 7
        ('The Moon is in your 7th house of partnership. Your spouse and partners will support you.',
         'चंद्रमा सातवें भाव (साझेदारी) में है। जीवनसाथी और साझेदारों का पूरा साथ मिलेगा।'),
        ('A warm day for relationships. Meetings and joint work go well.',
         'रिश्तों के लिए दिन मधुर है। मुलाक़ातें और मिलकर किए काम सफल होंगे।'),
        ('Good news can come through others today. Spend the evening with your loved ones.',
         'आज किसी और के ज़रिये अच्छी ख़बर मिल सकती है। शाम अपनों के साथ बिताएँ।'),
    ],
    [  # 8
        ('The Moon is in your 8th house. Avoid risky steps and keep a watch on health.',
         'चंद्रमा आठवें भाव में है। जोखिम भरे क़दमों से बचें और सेहत पर ध्यान रखें।'),
        ('A day to stay careful. Do not sign anything in a hurry and keep plans to yourself.',
         'आज सावधान रहने का दिन है। जल्दबाज़ी में किसी काग़ज़ पर हस्ताक्षर न करें और योजनाएँ अपने तक रखें।'),
        ('Things may feel slow today. Keep calm, eat light and give time to prayer.',
         'आज काम धीमे लग सकते हैं। मन शांत रखें, हल्का भोजन करें और पूजा को समय दें।'),
    ],
    [  # 9
        ('The Moon in your 9th house turns the mind to dharma. Blessings of elders help, though you may feel tired.',
         'चंद्रमा नौवें भाव में मन को धर्म की ओर ले जा रहा है। बड़ों का आशीर्वाद काम आएगा, पर थकान हो सकती है।'),
        ('A mixed day. A visit to a temple or a good book will lift your mood.',
         'दिन मिला-जुला रहेगा। मंदिर जाना या कोई अच्छी किताब पढ़ना मन को ख़ुश करेगा।'),
        ('Luck helps in small ways today. Respect your teachers and elders, and do not overwork.',
         'आज भाग्य छोटे-छोटे कामों में साथ देगा। गुरु और बड़ों का आदर करें, और ज़रूरत से ज़्यादा काम न करें।'),
    ],
    [  # 10
        ('The Moon in your 10th house brings success at work. Your effort is seen and praised.',
         'चंद्रमा दसवें भाव में काम में सफलता दिला रहा है। आपकी मेहनत दिखेगी और सराहना मिलेगी।'),
        ('A strong day for career and duties. Seniors will be pleased with you.',
         'करियर और ज़िम्मेदारियों के लिए दिन मज़बूत है। बड़े अधिकारी आपसे प्रसन्न रहेंगे।'),
        ('Work moves ahead with ease today. Take up the task you have been planning.',
         'आज काम आसानी से आगे बढ़ेगा। जिस काम की योजना बना रहे थे, उसे शुरू करें।'),
    ],
    [  # 11
        ('The Moon in your 11th house brings gains. Friends help and wishes can come true.',
         'चंद्रमा ग्यारहवें भाव में लाभ दिला रहा है। मित्रों की मदद मिलेगी और मनोकामना पूरी हो सकती है।'),
        ('A rewarding day. Money or good news can arrive and old contacts prove useful.',
         'आज का दिन फलदायक है। धन या अच्छी ख़बर आ सकती है और पुराने संपर्क काम आएँगे।'),
        ('Effort turns into profit today. Spend time with friends and elder siblings.',
         'आज मेहनत लाभ में बदलेगी। मित्रों और बड़े भाई-बहनों के साथ समय बिताएँ।'),
    ],
    [  # 12
        ('The Moon is in your 12th house, so spending may rise and sleep may be light. Keep your budget in mind.',
         'चंद्रमा बारहवें भाव में है, इसलिए खर्च बढ़ सकता है और नींद कम हो सकती है। बजट का ध्यान रखें।'),
        ('A quiet day for the inner self. Charity and prayer bring peace; avoid long trips.',
         'मन को भीतर से शांत करने का दिन है। दान और प्रार्थना से सुकून मिलेगा; लंबी यात्रा टालें।'),
        ('You may feel tired today. Rest early and do not lend money.',
         'आज थकान महसूस हो सकती है। जल्दी आराम करें और उधार न दें।'),
    ],
]

# Weekday lord (Mon=0 … Sun=6). Monday's lord is the Moon itself, so Monday
# uses the nakshatra line instead.
WEEKDAY_LORD = ['moon', 'mars', 'mercury', 'jupiter', 'venus', 'saturn', 'sun']

PLANET_EN = {'sun': 'Surya (Sun)', 'mars': 'Mangal (Mars)', 'mercury': 'Budh (Mercury)',
             'jupiter': 'Guru (Jupiter)', 'venus': 'Shukra (Venus)', 'saturn': 'Shani (Saturn)'}
PLANET_HI = {'sun': 'सूर्य', 'mars': 'मंगल', 'mercury': 'बुध', 'jupiter': 'गुरु',
             'venus': 'शुक्र', 'saturn': 'शनि'}

# Houses (from the Moon rashi) where each planet's transit is traditionally good.
GOOD_HOUSES = {
    'sun': {3, 6, 10, 11},
    'mars': {3, 6, 11},
    'mercury': {2, 4, 6, 8, 10, 11},
    'jupiter': {2, 5, 7, 9, 11},
    'venus': {1, 2, 3, 4, 5, 8, 9, 11, 12},
    'saturn': {3, 6, 11},
}

# Today's ruling planet and its house for you. {p} = planet, {h} = house.
PLANET_LINE = {
    'sun': {
        True: [('Today belongs to {p}, which sits in your {h} house: respect and support from people in authority are likely.',
                'आज {p} का दिन है और {p} आपके {h} भाव में है: अधिकारियों से सम्मान और सहयोग मिलने के योग हैं।'),
               ('{p}, lord of today, is in your {h} house. Government or office work can move forward.',
                'आज के स्वामी {p} आपके {h} भाव में हैं। सरकारी या दफ़्तर के काम आगे बढ़ सकते हैं।')],
        False: [('Today belongs to {p}, now in your {h} house: keep your ego in check and avoid clashes with seniors.',
                 'आज {p} का दिन है और {p} आपके {h} भाव में है: अहंकार से बचें और बड़ों से टकराव न करें।'),
                ('{p}, lord of today, is in your {h} house. Mind your health and do not overwork in the heat of the day.',
                 'आज के स्वामी {p} आपके {h} भाव में हैं। सेहत का ध्यान रखें और ज़रूरत से ज़्यादा भागदौड़ न करें।')],
    },
    'mars': {
        True: [('Today belongs to {p}, which sits in your {h} house: energy is high and land or property matters can gain.',
                'आज {p} का दिन है और {p} आपके {h} भाव में है: ऊर्जा भरपूर रहेगी और ज़मीन-जायदाद के काम बन सकते हैं।'),
               ('{p}, lord of today, is in your {h} house. Bold action brings quick results.',
                'आज के स्वामी {p} आपके {h} भाव में हैं। हिम्मत से किया काम जल्दी फल देगा।')],
        False: [('Today belongs to {p}, now in your {h} house: anger can spoil things, so count to ten before you reply.',
                 'आज {p} का दिन है और {p} आपके {h} भाव में है: ग़ुस्सा काम बिगाड़ सकता है, जवाब देने से पहले रुककर सोचें।'),
                ('{p}, lord of today, is in your {h} house. Be careful with fire, sharp tools and fast driving.',
                 'आज के स्वामी {p} आपके {h} भाव में हैं। आग, धारदार चीज़ों और तेज़ वाहन से सावधान रहें।')],
    },
    'mercury': {
        True: [('Today belongs to {p}, which sits in your {h} house: business talks, studies and paperwork go well.',
                'आज {p} का दिन है और {p} आपके {h} भाव में है: व्यापार की बातचीत, पढ़ाई और लिखा-पढ़ी के काम अच्छे रहेंगे।'),
               ('{p}, lord of today, is in your {h} house. Clever thinking solves a pending problem.',
                'आज के स्वामी {p} आपके {h} भाव में हैं। सूझबूझ से कोई अटकी समस्या हल होगी।')],
        False: [('Today belongs to {p}, now in your {h} house: read every message and document twice.',
                 'आज {p} का दिन है और {p} आपके {h} भाव में है: हर संदेश और काग़ज़ को दो बार पढ़ें।'),
                ('{p}, lord of today, is in your {h} house. Avoid gossip and keep business deals simple.',
                 'आज के स्वामी {p} आपके {h} भाव में हैं। चुगली से दूर रहें और लेन-देन सीधा रखें।')],
    },
    'jupiter': {
        True: [('Today belongs to {p}, which sits in your {h} house: guidance from elders and good luck are with you.',
                'आज {p} का दिन है और {p} आपके {h} भाव में है: बड़ों का मार्गदर्शन और भाग्य दोनों साथ हैं।'),
               ('{p}, lord of today, is in your {h} house. A good day for savings, learning and children\'s matters.',
                'आज के स्वामी {p} आपके {h} भाव में हैं। बचत, पढ़ाई और संतान से जुड़े कामों के लिए दिन शुभ है।')],
        False: [('Today belongs to {p}, now in your {h} house: think twice before giving advice or making promises.',
                 'आज {p} का दिन है और {p} आपके {h} भाव में है: सलाह देने या वादा करने से पहले सोच लें।'),
                ('{p}, lord of today, is in your {h} house. Do not overspend on comforts; keep faith and be patient.',
                 'आज के स्वामी {p} आपके {h} भाव में हैं। सुख-सुविधा पर ज़्यादा ख़र्च न करें; श्रद्धा और धैर्य रखें।')],
    },
    'venus': {
        True: [('Today belongs to {p}, which sits in your {h} house: love, comfort and good taste fill the day.',
                'आज {p} का दिन है और {p} आपके {h} भाव में है: प्रेम, सुख और सुंदरता से भरा दिन रहेगा।'),
               ('{p}, lord of today, is in your {h} house. Shopping, art and family time bring joy.',
                'आज के स्वामी {p} आपके {h} भाव में हैं। ख़रीदारी, कला और परिवार के साथ समय आनंद देगा।')],
        False: [('Today belongs to {p}, now in your {h} house: small misunderstandings with your partner are possible, so be gentle.',
                 'आज {p} का दिन है और {p} आपके {h} भाव में है: जीवनसाथी से छोटी ग़लतफ़हमी हो सकती है, नरमी से पेश आएँ।'),
                ('{p}, lord of today, is in your {h} house. Keep a limit on luxury spending.',
                 'आज के स्वामी {p} आपके {h} भाव में हैं। शौक़ और विलासिता पर ख़र्च सीमित रखें।')],
    },
    'saturn': {
        True: [('Today belongs to {p}, which sits in your {h} house: steady hard work is rewarded.',
                'आज {p} का दिन है और {p} आपके {h} भाव में है: लगातार मेहनत का अच्छा फल मिलेगा।'),
               ('{p}, lord of today, is in your {h} house. Old efforts start paying off and helpers stand by you.',
                'आज के स्वामी {p} आपके {h} भाव में हैं। पुरानी मेहनत रंग लाएगी और सहयोगी साथ देंगे।')],
        False: [('Today belongs to {p}, now in your {h} house: work may feel slow, but patience will carry you through.',
                 'आज {p} का दिन है और {p} आपके {h} भाव में है: काम धीमे लग सकते हैं, पर धैर्य से सब पार होगा।'),
                ('{p}, lord of today, is in your {h} house. Be honest, help someone who works hard, and avoid shortcuts.',
                 'आज के स्वामी {p} आपके {h} भाव में हैं। ईमानदार रहें, किसी मेहनतकश की मदद करें और शॉर्टकट से बचें।')],
    },
}

# The Moon changes rashi during the day. {t} = time, {h} = new house.
MOON_SHIFT = {
    'good': ('After {t} the Moon moves into your {h} house, and the rest of the day gets better.',
             '{t} के बाद चंद्रमा आपके {h} भाव में आएगा, और बाक़ी दिन बेहतर रहेगा।'),
    'mixed': ('After {t} the Moon moves into your {h} house, so the mood of the day shifts a little.',
              '{t} के बाद चंद्रमा आपके {h} भाव में आएगा, इसलिए दिन का रुख़ थोड़ा बदलेगा।'),
    'careful': ('After {t} the Moon moves into your {h} house, so finish important work earlier in the day.',
                '{t} के बाद चंद्रमा आपके {h} भाव में आएगा, इसलिए ज़रूरी काम दिन में पहले निपटा लें।'),
}

# A festival or vrat today (name from the app's calendar file).
FESTIVAL_LINE = ('Today is {f}.', 'आज {f} है।')

# ── Upay ─────────────────────────────────────────────────────────────────────

# When today's ruling planet is not well placed for you.
PLANET_UPAY = {
    'sun': [('Offer water to the rising Sun with a pinch of red sandal or roli.',
             'उगते सूर्य को जल में थोड़ा लाल चंदन या रोली मिलाकर अर्घ्य दें।'),
            ('Chant "ॐ सूर्याय नमः" 11 times and touch your father\'s or an elder\'s feet.',
             '"ॐ सूर्याय नमः" का 11 बार जाप करें और पिता या किसी बड़े के पैर छुएँ।')],
    'mars': [('Read Hanuman Chalisa and offer sindoor or boondi to Hanuman Ji.',
              'हनुमान चालीसा पढ़ें और हनुमान जी को सिंदूर या बूँदी चढ़ाएँ।'),
             ('Give red lentils (masoor dal) in charity and chant "ॐ अं अंगारकाय नमः".',
              'मसूर की दाल का दान करें और "ॐ अं अंगारकाय नमः" का जाप करें।')],
    'mercury': [('Feed green grass to a cow and offer durva to Ganesh Ji.',
                 'गाय को हरी घास खिलाएँ और गणेश जी को दूर्वा चढ़ाएँ।'),
                ('Give green moong in charity and chant "ॐ बुं बुधाय नमः".',
                 'हरी मूँग का दान करें और "ॐ बुं बुधाय नमः" का जाप करें।')],
    'jupiter': [('Offer water to a banana plant and put a tilak of haldi or kesar.',
                 'केले के पौधे में जल चढ़ाएँ और हल्दी या केसर का तिलक लगाएँ।'),
                ('Give chana dal or yellow sweets in charity and chant "ॐ बृं बृहस्पतये नमः".',
                 'चने की दाल या पीली मिठाई का दान करें और "ॐ बृं बृहस्पतये नमः" का जाप करें।')],
    'venus': [('Offer kheer or a white sweet to Lakshmi Ji and light a ghee diya.',
               'लक्ष्मी जी को खीर या सफ़ेद मिठाई का भोग लगाएँ और घी का दीया जलाएँ।'),
              ('Give rice or white clothes in charity and chant "ॐ शुं शुक्राय नमः".',
               'चावल या सफ़ेद वस्त्र का दान करें और "ॐ शुं शुक्राय नमः" का जाप करें।')],
    'saturn': [('Light a mustard-oil diya under a peepal tree in the evening.',
                'शाम को पीपल के नीचे सरसों के तेल का दीया जलाएँ।'),
               ('Give black til or oil in charity and help a worker or someone in need.',
                'काले तिल या तेल का दान करें और किसी मज़दूर या ज़रूरतमंद की मदद करें।')],
}

# When the Moon is in a difficult house (4, 8, 12).
MOON_UPAY = [('Offer water mixed with milk on a Shivling and chant "ॐ नमः शिवाय".',
              'शिवलिंग पर दूध मिला जल चढ़ाएँ और "ॐ नमः शिवाय" का जाप करें।'),
             ('Drink water from a silver glass if you have one, and chant "ॐ सों सोमाय नमः" 11 times.',
              'हो सके तो चाँदी के गिलास में पानी पिएँ और "ॐ सों सोमाय नमः" का 11 बार जाप करें।')]

# On festival and vrat days, matched by a word in the festival name.
FESTIVAL_UPAY = [
    ('Ekadashi', ('Keep a light fast if you can and offer tulsi leaves to Vishnu Ji.',
                  'हो सके तो हल्का व्रत रखें और विष्णु जी को तुलसी दल अर्पित करें।')),
    ('Pradosh', ('In the evening, offer bel leaves and water to Shiv Ji.',
                 'शाम के समय शिव जी को बेलपत्र और जल अर्पित करें।')),
    ('Purnima', ('Offer milk mixed with water to the Moon at night and give something white in charity.',
                 'रात को चंद्रमा को दूध मिला जल अर्पित करें और कुछ सफ़ेद चीज़ का दान करें।')),
    ('Amavas', ('Light a diya for your ancestors in the evening and feed a cow or a dog.',
                'शाम को पितरों के लिए दीया जलाएँ और गाय या कुत्ते को भोजन दें।')),
    ('Sankashti', ('See the Moon at night and offer laddoo and durva to Ganesh Ji.',
                   'रात को चंद्र दर्शन करें और गणेश जी को लड्डू और दूर्वा चढ़ाएँ।')),
    ('Chaturthi', ('Offer modak or laddoo and durva to Ganesh Ji.',
                   'गणेश जी को मोदक या लड्डू और दूर्वा चढ़ाएँ।')),
    ('Ashtami', ('Light a diya for Durga Maa and offer red flowers.',
                 'दुर्गा माँ के आगे दीया जलाएँ और लाल फूल चढ़ाएँ।')),
    ('Navratri', ('Light a diya for Durga Maa and offer red flowers.',
                  'दुर्गा माँ के आगे दीया जलाएँ और लाल फूल चढ़ाएँ।')),
    ('Sankranti', ('Offer water to the Sun and give til, gur or grain in charity.',
                   'सूर्य को जल अर्पित करें और तिल, गुड़ या अनाज का दान करें।')),
]

# Festival names that are too minor or technical to mention.
SKIP_FESTIVALS = ('Anvadhan', 'Ishti', 'Chandra Darshana', 'Darsha Amavasya')

# Everyday upay by weekday (Mon=0 … Sun=6), two options each.
WEEKDAY_UPAY = [
    [('Offer water or milk on a Shivling and chant "ॐ नमः शिवाय".',
      'शिवलिंग पर जल या दूध चढ़ाएँ और "ॐ नमः शिवाय" का जाप करें।'),
     ('Offer white flowers to Shiv Ji and keep your mind calm all day.',
      'शिव जी को सफ़ेद फूल चढ़ाएँ और दिन भर मन शांत रखें।')],
    [('Read Hanuman Chalisa and offer something sweet to Hanuman Ji.',
      'हनुमान चालीसा पढ़ें और हनुमान जी को मीठे का भोग लगाएँ।'),
     ('Light a diya with jasmine oil for Hanuman Ji and chant "ॐ हं हनुमते नमः".',
      'हनुमान जी के आगे चमेली के तेल का दीया जलाएँ और "ॐ हं हनुमते नमः" का जाप करें।')],
    [('Offer durva grass to Ganesh Ji and feed green fodder to a cow.',
      'गणेश जी को दूर्वा चढ़ाएँ और गाय को हरा चारा खिलाएँ।'),
     ('Chant "ॐ गं गणपतये नमः" 21 times before starting work.',
      'काम शुरू करने से पहले "ॐ गं गणपतये नमः" का 21 बार जाप करें।')],
    [('Offer water to a banana plant and give yellow sweets in charity.',
      'केले के पौधे में जल चढ़ाएँ और पीली मिठाई का दान करें।'),
     ('Wear something yellow and touch the feet of your guru or an elder.',
      'कुछ पीला पहनें और गुरु या किसी बड़े के पैर छुएँ।')],
    [('Light a ghee diya for Lakshmi Ji and offer kheer or a white sweet.',
      'लक्ष्मी जी के आगे घी का दीया जलाएँ और खीर या सफ़ेद मिठाई का भोग लगाएँ।'),
     ('Keep the entrance of your home clean and light a diya there in the evening.',
      'घर का मुख्य द्वार साफ़ रखें और शाम को वहाँ दीया जलाएँ।')],
    [('Light a mustard-oil diya under a peepal tree and help someone in need.',
      'पीपल के नीचे सरसों के तेल का दीया जलाएँ और किसी ज़रूरतमंद की मदद करें।'),
     ('Read Hanuman Chalisa and give black til or urad in charity.',
      'हनुमान चालीसा पढ़ें और काले तिल या उड़द का दान करें।')],
    [('Offer water to the rising Sun and chant "ॐ घृणि सूर्याय नमः".',
      'उगते सूर्य को जल अर्पित करें और "ॐ घृणि सूर्याय नमः" का जाप करें।'),
     ('Offer jaggery and wheat in charity and begin the day with Gayatri Mantra.',
      'गुड़ और गेहूँ का दान करें और दिन की शुरुआत गायत्री मंत्र से करें।')],
]

# ── Numerology ───────────────────────────────────────────────────────────────

# Personal day number 1-9: three wordings each.
NUMBER_DAY = [
    [('Number 1 (Surya) leads today. Take the first step on something that matters to you.',
      'आज अंक 1 (सूर्य) का प्रभाव है। जो काम आपके लिए ज़रूरी है, उसकी पहल आज करें।'),
     ('A day to stand on your own feet. Your ideas carry weight; share them with confidence.',
      'आज अपने बल पर आगे बढ़ने का दिन है। आपके विचारों में दम है, उन्हें भरोसे के साथ रखें।'),
     ('Fresh starts are favoured. Wake early, offer water to the Sun and begin with energy.',
      'नई शुरुआत के लिए दिन अच्छा है। जल्दी उठें, सूर्य को जल दें और उत्साह से काम शुरू करें।')],
    [('Number 2 (Chandra) brings a soft day. Cooperation works better than pushing.',
      'आज अंक 2 (चंद्र) का दिन है। ज़ोर लगाने से ज़्यादा मेल-जोल से काम बनेगा।'),
     ('Listen more than you speak today. A kind word will heal an old hurt.',
      'आज बोलने से ज़्यादा सुनें। एक मीठा शब्द पुरानी नाराज़गी दूर कर देगा।'),
     ('Feelings run deep today. Spend time with family and keep your mind peaceful.',
      'आज भावनाएँ गहरी रहेंगी। परिवार के साथ समय बिताएँ और मन शांत रखें।')],
    [('Number 3 (Guru) favours learning and good advice. Read, teach or seek guidance.',
      'आज अंक 3 (गुरु) पढ़ाई और सही सलाह के पक्ष में है। पढ़ें, सिखाएँ या मार्गदर्शन लें।'),
     ('A cheerful day for meeting people. Your words will inspire someone.',
      'लोगों से मिलने-जुलने के लिए दिन ख़ुशनुमा है। आपकी बातें किसी को प्रेरणा देंगी।'),
     ('Wisdom grows today. A visit to a temple or time with a guru brings clarity.',
      'आज समझ बढ़ेगी। मंदिर जाना या गुरु के पास बैठना मन को साफ़ करेगा।')],
    [('Number 4 (Rahu) asks for order and hard work. Stick to your plan and avoid shortcuts.',
      'आज अंक 4 (राहु) अनुशासन और मेहनत माँगता है। अपनी योजना पर टिके रहें और शॉर्टकट से बचें।'),
     ('Unexpected changes may come up. Stay flexible and keep your temper cool.',
      'अचानक बदलाव आ सकते हैं। लचीले रहें और ग़ुस्से पर क़ाबू रखें।'),
     ('A day to fix and organise. Clean up pending work and old papers.',
      'आज चीज़ें सुधारने और सजाने का दिन है। अधूरे काम और पुराने काग़ज़ निपटाएँ।')],
    [('Number 5 (Budh) brings movement and news. Calls, travel and trade go well.',
      'आज अंक 5 (बुध) गति और ख़बरें लाता है। फ़ोन, यात्रा और व्यापार अच्छे रहेंगे।'),
     ('Your mind is quick today. Use it for a smart deal or to solve a puzzle at work.',
      'आज दिमाग़ तेज़ चलेगा। उसे किसी समझदारी के सौदे या काम की उलझन सुलझाने में लगाएँ।'),
     ('Try something new today, but do not take on too many tasks at once.',
      'आज कुछ नया आज़माएँ, पर एक साथ बहुत सारे काम हाथ में न लें।')],
    [('Number 6 (Shukra) favours home, love and beauty. Make time for family.',
      'आज अंक 6 (शुक्र) घर, प्रेम और सुंदरता के पक्ष में है। परिवार के लिए समय निकालें।'),
     ('A caring day. Help someone at home and enjoy simple comforts.',
      'आज देखभाल का दिन है। घर में किसी की मदद करें और छोटी ख़ुशियों का आनंद लें।'),
     ('Relationships grow sweeter today. A small gift or kind gesture goes a long way.',
      'आज रिश्तों में मिठास बढ़ेगी। छोटा सा उपहार या प्यार भरा व्यवहार बहुत असर करेगा।')],
    [('Number 7 (Ketu) turns you inward. Prayer, rest and quiet thinking help most.',
      'आज अंक 7 (केतु) मन को भीतर की ओर ले जाता है। प्रार्थना, आराम और शांत चिंतन सबसे लाभकारी हैं।'),
     ('A day for study and reflection rather than big moves.',
      'बड़े क़दमों के बजाय पढ़ने और सोचने-समझने का दिन है।'),
     ('Trust your inner voice today. Sit in silence for a few minutes and do some jaap.',
      'आज अपने मन की आवाज़ पर भरोसा करें। कुछ देर मौन बैठें और जाप करें।')],
    [('Number 8 (Shani) rewards patience and honest work. Keep going, results are coming.',
      'आज अंक 8 (शनि) धैर्य और ईमानदार मेहनत का फल देता है। लगे रहें, नतीजे आ रहे हैं।'),
     ('Money and responsibility matters need care today. Plan before you spend.',
      'आज पैसे और ज़िम्मेदारी के मामलों में सावधानी रखें। ख़र्च से पहले योजना बनाएँ।'),
     ('A serious, steady day. Respect elders and finish what you started.',
      'आज का दिन गंभीर और स्थिर है। बड़ों का सम्मान करें और शुरू किया काम पूरा करें।')],
    [('Number 9 (Mangal) brings energy and courage. Complete tasks and help others.',
      'आज अंक 9 (मंगल) ऊर्जा और साहस देता है। काम पूरे करें और दूसरों की मदद करें।'),
     ('A day for endings and letting go. Close old matters and forgive easily.',
      'आज पुरानी बातें ख़त्म करने और छोड़ देने का दिन है। पुराने मामले निपटाएँ और आसानी से माफ़ करें।'),
     ('Your energy is strong today, so keep anger away and use it in service.',
      'आज ऊर्जा भरपूर है, ग़ुस्से को दूर रखें और उसे सेवा में लगाएँ।')],
]

# Planet of each number 1-9, and traditional friendships between them.
NUMBER_PLANET = ['sun', 'moon', 'jupiter', 'rahu', 'mercury', 'venus', 'ketu', 'saturn', 'mars']
FRIENDS = {
    'sun': {'moon', 'mars', 'jupiter'}, 'moon': {'sun', 'mercury'},
    'mars': {'sun', 'moon', 'jupiter', 'ketu'}, 'mercury': {'sun', 'venus', 'rahu'},
    'jupiter': {'sun', 'moon', 'mars'}, 'venus': {'mercury', 'saturn', 'rahu'},
    'saturn': {'mercury', 'venus', 'rahu'}, 'rahu': {'mercury', 'venus', 'saturn'},
    'ketu': {'mars', 'jupiter'},
}
ENEMIES = {
    'sun': {'venus', 'saturn', 'rahu'}, 'moon': {'rahu', 'ketu'},
    'mars': {'mercury'}, 'mercury': {'moon'}, 'jupiter': {'mercury', 'venus'},
    'venus': {'sun', 'moon'}, 'saturn': {'sun', 'moon', 'mars'},
    'rahu': {'sun', 'moon'}, 'ketu': {'moon'},
}

# How your number gets on with the date's own number. {u} = date number.
HARMONY = {
    'same': [('The date itself adds up to {u} too, so this energy is doubled today.',
              'आज की तारीख़ का अंक भी {u} है, इसलिए इसका असर आज दोगुना रहेगा।')],
    'friend': [('Today\'s date number {u} is friendly to yours, so help comes easily.',
                'आज की तारीख़ का अंक {u} आपके अंक का मित्र है, इसलिए मदद आसानी से मिलेगी।'),
               ('The date number {u} supports you today; a good time to ask for something.',
                'तारीख़ का अंक {u} आज आपका साथ दे रहा है; कुछ माँगने या प्रस्ताव रखने का अच्छा समय है।')],
    'neutral': [('Today\'s date number {u} is neutral to yours, so results follow your effort.',
                 'आज की तारीख़ का अंक {u} आपके अंक के लिए सम है, इसलिए जैसी मेहनत वैसा फल मिलेगा।')],
    'enemy': [('Today\'s date number {u} does not match yours well, so go slow on big decisions.',
               'आज की तारीख़ का अंक {u} आपके अंक से मेल नहीं खाता, इसलिए बड़े फ़ैसले सोच-समझकर लें।'),
              ('The date number {u} pulls the other way today; patience will keep things smooth.',
               'तारीख़ का अंक {u} आज उलटी दिशा में खींचता है; धैर्य रखेंगे तो काम सहज रहेंगे।')],
}
