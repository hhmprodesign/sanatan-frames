"""Builds today's status set: frames.json plus any images it needs.

Run every day (by the daily job, or by hand):

    python3 tools/daily_status.py [--date 2026-12-08] [--dry-run]

What it does, all from files in this repo (nothing from the internet):
- Festivals in calendar/<year>.json from today to WINDOW days ahead get
  their own tab with Hindi and English statuses. A festival's tab goes away
  the day after it (multi-day festivals stay a little longer).
- Weekday tabs keep their designs, plus English ones.
- Good morning, thoughts (suvichar), Gita and good night tabs show a part of
  a bigger set that moves forward a few designs every day, so there is
  always something new.
- The list is filled to at least TARGET statuses.
- Images no longer listed are deleted. Every image name comes from its
  content, so an image never changes under the same name (phones cache
  them for a day) and a design that comes back later is the same file.

frames.json keeps the same shape as before, so every app version reads it.
"""
import argparse
import datetime as dt
import glob
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import make_status as ms  # noqa: E402

BASE_URL = ms.BASE_URL
WINDOW = 10           # days ahead a festival tab appears
TARGET = 100          # at least this many statuses in frames.json
STYLE = 'v1'          # bump when drawing changes, so images get new names
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))

KAILASH = ms.KAILASH

# ---------------------------------------------------------------- looks
# A look is a background, a deity and where the deity sits. These are the
# placements already checked on each background.
LOOK = {
    'shiv_kailash': dict(bg='kailash_shivling', deity='shiva_ji.webp',
                         **KAILASH),
    'shiv_ghat': dict(bg='ghat_sunrise_2', deity='shiva_ji.webp', cx=430,
                      dw=700),
    'shiv_night': dict(bg='night_diya', deity='shiva_ji.webp', cx=600,
                       dw=760),
    'hanuman_gada': dict(bg='gada_sunrise_1', deity='hanuman_ji.webp',
                         cx=470),
    'hanuman_gada2': dict(bg='gada_sunrise_2', deity='hanuman_ji.webp',
                          cx=470),
    'hanuman_ghat': dict(bg='ghat_sunrise_1', deity='hanuman_ji.webp',
                         cx=560, dw=720),
    'ganesh_modak': dict(bg='ganesh_modak', deity='ganesh_ji.webp', dw=780,
                         dh=820),
    'ganesh_ghat': dict(bg='ghat_sunrise_3', deity='ganesh_ji.webp', cx=430,
                        dw=700, dh=780),
    'ganesh_diya': dict(bg='diya_rangoli_1', deity='ganesh_ji.webp', dw=760,
                        dh=800),
    'vishnu_kalash': dict(bg='kalash_yellow', deity='vishnuji.webp', cx=580,
                          dw=860),
    'vishnu_lotus': dict(bg='lotus_lakshmi_2', deity='vishnuji.webp',
                         dw=820),
    'ram_ghat': dict(bg='ghat_sunrise_3', deity='ram_ji.webp', cx=430,
                     dh=920),
    'ram_ghat1': dict(bg='ghat_sunrise_1', deity='ram_ji.webp', cx=560,
                      dh=920),
    'lakshmi_lotus': dict(bg='lotus_lakshmi_1', deity='laxmi_ji.webp',
                          dw=800),
    'lakshmi_diya': dict(bg='diya_rangoli_2', deity='laxmi_ji.webp', dw=800),
    'durga_lotus': dict(bg='lotus_lakshmi_2', deity='durga_mata_ji.webp',
                        dh=880),
    'durga_diya': dict(bg='diya_rangoli_1', deity='durga_mata_ji.webp',
                       dh=900),
    'shani_night': dict(bg='night_diya', deity='shani_dev_ji.webp', cx=600,
                        dw=780),
    'krishna_river': dict(bg='krishna_river_1',
                          deity='radha_krishna_ji.webp', cx=440, dh=960),
    'krishna_river2': dict(bg='krishna_river_2',
                           deity='radha_krishna_ji.webp', cx=460, dh=960),
    'krishna_night': dict(bg='night_diya', deity='radha_krishna_ji.webp',
                          cx=600, dh=900),
    'krishna_diya': dict(bg='diya_rangoli_2', deity='radha_krishna_ji.webp',
                         dh=920),
    'krishna_gita': dict(bg='kurukshetra_gita',
                         deity='radha_krishna_ji.webp', dh=900),
    'saraswati_kalash': dict(bg='kalash_yellow', deity='saraswati_ji.webp',
                             cx=580, dw=820),
}
# Backgrounds with no deity (text in a panel).
PLAIN = ['ghat_sunrise_1', 'ghat_sunrise_2', 'ghat_sunrise_3',
         'krishna_river_1', 'krishna_river_2', 'kalash_yellow',
         'lotus_lakshmi_1', 'lotus_lakshmi_2', 'kurukshetra_gita',
         'diya_rangoli_1', 'diya_rangoli_2']


def look(name, **kw):
    d = dict(LOOK[name])
    d.update(kw)
    return d


# ---------------------------------------------------------------- festivals
SUB_HI = 'की हार्दिक शुभकामनाएँ'
SUB_EN = 'Warm wishes to you and your family'


def F(key, names, hi, en, looks, mantra_hi, mantra_en, sub_hi=SUB_HI,
      sub_en=SUB_EN, days_after=0, title_hi=None, title_en=None):
    """A festival. names: calendar names (English) that mean it. hi / en:
    tab titles. looks: two look names. A design is made for each look in
    each language. title_*: the big text on the image when it should differ
    from the tab title (None = tab title, or the calendar's own name)."""
    return dict(key=key, names=names, hi=hi, en=en, looks=looks,
                mantra_hi=mantra_hi, mantra_en=mantra_en, sub_hi=sub_hi,
                sub_en=sub_en, days_after=days_after, title_hi=title_hi,
                title_en=title_en)


FESTIVALS = [
    F('makar_sankranti', ['Makara Sankranti', 'Makar Sankranti', 'Pongal'],
      'मकर संक्रांति', 'Makar Sankranti', ['P:ghat_sunrise_2', 'P:kalash_yellow'],
      'ॐ सूर्याय नमः', 'Om Suryaya Namah',
      sub_hi='तिल गुड़ खाओ, मीठा-मीठा बोलो', sub_en='Til-gud lo, god god bolo'),
    F('lohri', ['Lohri'], 'लोहड़ी', 'Lohri',
      ['P:diya_rangoli_1', 'P:diya_rangoli_2'], 'लोहड़ी की बधाई',
      'Happy Lohri', sub_hi=SUB_HI, sub_en='May the fire bring joy to your home'),
    F('new_year', ['New Year'], 'नया साल', 'New Year',
      ['ganesh_ghat', 'lakshmi_lotus'], 'नववर्ष मंगलमय हो',
      'Happy New Year', sub_hi='नए साल की हार्दिक शुभकामनाएँ',
      sub_en='May the new year bring health and happiness',
      title_hi='नव वर्ष', title_en='Happy New Year'),
    F('vasant_panchami', ['Vasant Panchami', 'Saraswati Puja'],
      'वसंत पंचमी', 'Vasant Panchami', ['saraswati_kalash', 'P:kalash_yellow'],
      'ॐ ऐं सरस्वत्यै नमः', 'Om Aim Saraswatyai Namah'),
    F('ratha_saptami', ['Ratha Saptami'], 'रथ सप्तमी', 'Ratha Saptami',
      ['P:ghat_sunrise_1', 'P:ghat_sunrise_3'], 'ॐ सूर्याय नमः',
      'Om Suryaya Namah', sub_hi='सूर्यदेव आपको आरोग्य और तेज दें',
      sub_en='May Surya Dev bless you with health'),
    F('mahashivratri', ['Maha Shivaratri', 'Mahashivratri'], 'महाशिवरात्रि',
      'Maha Shivratri', ['shiv_kailash', 'shiv_night'], 'हर हर महादेव',
      'Har Har Mahadev'),
    F('holi', ['Holi', 'Holika Dahan', 'Chhoti Holi', 'Ranga Panchami'],
      'होली', 'Holi', ['krishna_diya', 'krishna_river'], 'राधे राधे',
      'Radhe Radhe', sub_hi='रंगों के त्योहार की शुभकामनाएँ',
      sub_en='Wishing you a colourful Holi', title_hi='हैप्पी होली',
      title_en='Happy Holi', days_after=0),
    F('bhai_dooj', ['Bhai Dooj', 'Bhaiya Dooj', 'Bhratri Dwitiya'],
      'भाई दूज', 'Bhai Dooj', ['P:diya_rangoli_1', 'P:lotus_lakshmi_1'],
      'भाई-बहन का प्यार अमर रहे', 'Happy Bhai Dooj',
      sub_hi=SUB_HI, sub_en='Love and blessings to every brother and sister'),
    F('nav_varsh', ['Nutan Varsh Prarambha', 'Gudi Padwa', 'Ugadi'],
      'हिंदू नववर्ष', 'Hindu New Year', ['ganesh_ghat', 'P:kalash_yellow'],
      'नववर्ष मंगलमय हो', 'Happy Hindu New Year',
      sub_hi='विक्रम संवत नववर्ष की शुभकामनाएँ',
      sub_en='Gudi Padwa and Ugadi greetings'),
    F('navratri', ['Chaitra Navratri', 'Navratri Begins', 'Ghatasthapana',
                   'Durga Ashtami', 'Maha Navami'],
      'नवरात्रि', 'Navratri', ['durga_diya', 'durga_lotus'], 'जय माता दी',
      'Jai Mata Di', sub_hi='माँ दुर्गा आपकी रक्षा करें',
      sub_en='May Maa Durga protect you always', title_hi='शुभ नवरात्रि',
      title_en='Happy Navratri', days_after=8),
    F('ram_navami', ['Rama Navami - Smarta', 'Rama Navami - ISKCON',
                     'Rama Navami', 'Ram Navami'],
      'राम नवमी', 'Ram Navami', ['ram_ghat1', 'ram_ghat'], 'जय श्री राम',
      'Jai Shri Ram'),
    F('hanuman_jayanti', ['Hanuman Jayanti', 'Hanuman Janmotsava'],
      'हनुमान जयंती', 'Hanuman Jayanti', ['hanuman_gada', 'hanuman_ghat'],
      'जय बजरंगबली', 'Jai Bajrangbali'),
    F('akshaya_tritiya', ['Akshaya Tritiya'], 'अक्षय तृतीया',
      'Akshaya Tritiya', ['lakshmi_lotus', 'vishnu_kalash'],
      'ॐ श्रीं महालक्ष्म्यै नमः', 'Om Shreem Mahalakshmyai Namah',
      sub_hi='आपके घर सुख-समृद्धि अक्षय रहे',
      sub_en='May your home be blessed with lasting prosperity'),
    F('parshuram_jayanti', ['Parashurama Jayanti'], 'परशुराम जयंती',
      'Parshuram Jayanti', ['vishnu_kalash', 'P:ghat_sunrise_1'],
      'जय भगवान परशुराम', 'Jai Bhagwan Parshuram'),
    F('narasimha_jayanti', ['Narasimha Jayanti'], 'नृसिंह जयंती',
      'Narasimha Jayanti', ['vishnu_kalash', 'vishnu_lotus'],
      'ॐ नमो नारायणाय', 'Om Namo Narayanaya'),
    F('buddha_purnima', ['Buddha Purnima'], 'बुद्ध पूर्णिमा',
      'Buddha Purnima', ['P:lotus_lakshmi_2', 'P:ghat_sunrise_2'],
      'शांति और करुणा', 'Peace and compassion'),
    F('shani_jayanti', ['Shani Jayanti'], 'शनि जयंती', 'Shani Jayanti',
      ['shani_night', 'hanuman_gada2'], 'ॐ शं शनैश्चराय नमः',
      'Om Sham Shanaishcharaya Namah'),
    F('vat_savitri', ['Vat Savitri Vrat'], 'वट सावित्री व्रत',
      'Vat Savitri Vrat', ['P:lotus_lakshmi_1', 'P:diya_rangoli_2'],
      'अखंड सौभाग्य', 'Akhand Saubhagya'),
    F('ganga_dussehra', ['Ganga Dussehra', 'Ganga Saptami'], 'गंगा दशहरा',
      'Ganga Dussehra', ['P:ghat_sunrise_2', 'shiv_ghat'], 'हर हर गंगे',
      'Har Har Gange'),
    F('jagannath_rathyatra', ['Jagannath Rathyatra'], 'जगन्नाथ रथयात्रा',
      'Jagannath Rath Yatra', ['krishna_river', 'P:ghat_sunrise_1'],
      'जय जगन्नाथ', 'Jai Jagannath'),
    F('guru_purnima', ['Guru Purnima', 'Vyasa Puja'], 'गुरु पूर्णिमा',
      'Guru Purnima', ['P:kalash_yellow', 'vishnu_kalash'],
      'गुरुर्ब्रह्मा गुरुर्विष्णुः', 'Guru is God',
      sub_hi='गुरु चरणों में शत शत नमन',
      sub_en='Pranam to every guru who lit our path'),
    F('hariyali_teej', ['Hariyali Teej', 'Hartalika Teej', 'Kajari Teej'],
      'तीज', 'Teej', ['P:lotus_lakshmi_1', 'shiv_kailash'],
      'शिव-पार्वती की कृपा बनी रहे', 'Blessings of Shiv-Parvati',
      title_hi=None),
    F('nag_panchami', ['Nag Panchami'], 'नाग पंचमी', 'Nag Panchami',
      ['shiv_kailash', 'shiv_ghat'], 'ॐ नमः शिवाय', 'Om Namah Shivaya'),
    F('raksha_bandhan', ['Raksha Bandhan', 'Rakhi'], 'रक्षा बंधन',
      'Raksha Bandhan', ['P:diya_rangoli_1', 'P:lotus_lakshmi_1'],
      'भाई-बहन का प्यार अमर रहे', 'Happy Raksha Bandhan'),
    F('janmashtami', ['Krishna Janmashtami', 'Janmashtami', 'Dahi Handi'],
      'जन्माष्टमी', 'Janmashtami', ['krishna_river', 'krishna_river2'],
      'नंद के आनंद भयो', 'Jai Shri Krishna'),
    F('radha_ashtami', ['Radha Ashtami'], 'राधा अष्टमी', 'Radha Ashtami',
      ['krishna_river2', 'krishna_diya'], 'राधे राधे', 'Radhe Radhe'),
    F('ganesh_chaturthi', ['Ganesh Chaturthi', 'Vinayaka Chaturthi'],
      'गणेश चतुर्थी', 'Ganesh Chaturthi', ['ganesh_modak', 'ganesh_diya'],
      'गणपति बप्पा मोरया', 'Ganpati Bappa Morya', days_after=10),
    F('pitru_paksha', ['Pitrupaksha Begins'], 'पितृ पक्ष', 'Pitru Paksha',
      ['P:ghat_sunrise_2', 'P:night_diya'], 'पितृ देवो भव',
      'Pitru Devo Bhava', sub_hi='पितरों का आशीर्वाद सदा बना रहे',
      sub_en='May our ancestors bless us always'),
    F('dussehra', ['Dussehra', 'Vijayadashami'], 'दशहरा', 'Dussehra',
      ['ram_ghat1', 'ram_ghat'], 'जय श्री राम', 'Jai Shri Ram',
      sub_hi='असत्य पर सत्य की जीत', sub_en='Victory of good over evil',
      title_en='Happy Dussehra'),
    F('sharad_purnima', ['Sharad Purnima', 'Kojagara Puja'], 'शरद पूर्णिमा',
      'Sharad Purnima', ['lakshmi_lotus', 'krishna_night'],
      'ॐ श्रीं महालक्ष्म्यै नमः', 'Om Shreem Mahalakshmyai Namah'),
    F('karwa_chauth', ['Karwa Chauth'], 'करवा चौथ', 'Karwa Chauth',
      ['P:night_diya', 'P:diya_rangoli_2'], 'अखंड सौभाग्य',
      'Akhand Saubhagya'),
    F('dhanteras', ['Dhanteras'], 'धनतेरस', 'Dhanteras',
      ['lakshmi_diya', 'lakshmi_lotus'], 'ॐ श्रीं महालक्ष्म्यै नमः',
      'Om Shreem Mahalakshmyai Namah', title_en='Happy Dhanteras'),
    F('diwali', ['Diwali', 'Lakshmi Puja', 'Deepavali', 'Narak Chaturdashi'],
      'दीपावली', 'Diwali', ['lakshmi_diya', 'ganesh_diya'],
      'ॐ श्रीं महालक्ष्म्यै नमः', 'Shubh Labh',
      sub_hi='माँ लक्ष्मी की कृपा बनी रहे',
      sub_en='May Maa Lakshmi bless your home', title_hi='शुभ दीपावली',
      title_en='Happy Diwali'),
    F('govardhan_puja', ['Govardhan Puja'], 'गोवर्धन पूजा', 'Govardhan Puja',
      ['krishna_river', 'krishna_diya'], 'जय गिरिराज महाराज',
      'Jai Giriraj Maharaj'),
    F('chhath_puja', ['Chhath Puja'], 'छठ पूजा', 'Chhath Puja',
      ['P:ghat_sunrise_1', 'P:ghat_sunrise_3'], 'जय छठी मैया',
      'Jai Chhathi Maiya', days_after=1),
    F('tulsi_vivah', ['Tulasi Vivah'], 'तुलसी विवाह', 'Tulsi Vivah',
      ['vishnu_kalash', 'P:lotus_lakshmi_1'], 'ॐ नमो भगवते वासुदेवाय',
      'Om Namo Bhagavate Vasudevaya'),
    F('dev_diwali', ['Dev Diwali'], 'देव दीपावली', 'Dev Diwali',
      ['shiv_ghat', 'P:diya_rangoli_1'], 'हर हर महादेव', 'Har Har Mahadev'),
    F('kalabhairav_jayanti', ['Kalabhairav Jayanti'], 'कालभैरव जयंती',
      'Kalbhairav Jayanti', ['shiv_night', 'shiv_kailash'],
      'जय कालभैरव', 'Jai Kalbhairav'),
    F('vivah_panchami', ['Vivah Panchami'], 'विवाह पंचमी', 'Vivah Panchami',
      ['ram_ghat', 'ram_ghat1'], 'जय सियाराम', 'Jai Siyaram',
      sub_hi='सीता-राम विवाह उत्सव की शुभकामनाएँ',
      sub_en='Celebrating the wedding of Sita and Ram'),
    F('gita_jayanti', ['Gita Jayanti'], 'गीता जयंती', 'Gita Jayanti',
      ['krishna_gita', 'krishna_river2'], 'जय श्री कृष्ण', 'Jai Shri Krishna'),
    F('dattatreya_jayanti', ['Dattatreya Jayanti'], 'दत्तात्रेय जयंती',
      'Dattatreya Jayanti', ['vishnu_kalash', 'P:ghat_sunrise_3'],
      'श्री गुरुदेव दत्त', 'Shri Gurudev Datta'),
    F('sakat_chauth', ['Sakat Chauth'], 'सकट चौथ', 'Sakat Chauth',
      ['ganesh_modak', 'ganesh_ghat'], 'ॐ गं गणपतये नमः',
      'Om Gam Ganapataye Namah', sub_hi='गणपति आपके सभी संकट हरें',
      sub_en='May Ganesh ji remove every obstacle'),
]

# Days that come every month. The image shows the calendar's own name
# (like "मोक्षदा एकादशी"). Checked after FESTIVALS, so a big festival on the
# same day (like Guru Purnima) wins.
MONTHLY = [
    ('ekadashi', 'Ekadashi', 'एकादशी', 'एकादशी', ['vishnu_kalash', 'vishnu_lotus'],
     'ॐ नमो भगवते वासुदेवाय', 'Om Namo Bhagavate Vasudevaya',
     'श्री हरि की कृपा सदा बनी रहे', 'May Shri Hari bless you always'),
    ('purnima', 'Purnima', 'पूर्णिमा', 'पूर्णिमा', ['P:lotus_lakshmi_2', 'vishnu_lotus'],
     'ॐ नमो नारायणाय', 'Om Namo Narayanaya', SUB_HI, SUB_EN),
    ('amavasya', 'Amavas', 'अमावस्या', 'अमावस', ['P:night_diya', 'shiv_night'],
     'पितृ देवो भव', 'Om Namah Shivaya',
     'पितरों का आशीर्वाद आप पर बना रहे',
     'May our ancestors bless the family'),
    ('pradosh', 'Pradosh', 'प्रदोष व्रत', 'प्रदोष', ['shiv_kailash', 'shiv_ghat'],
     'ॐ नमः शिवाय', 'Om Namah Shivaya',
     'भोलेनाथ की कृपा सदा बनी रहे', 'May Bholenath bless you always'),
    ('sankashti', 'Sankashti', 'संकष्टी चतुर्थी', 'संकष्टी',
     ['ganesh_modak', 'ganesh_ghat'], 'ॐ गं गणपतये नमः',
     'Om Gam Ganapataye Namah',
     'गणपति आपके सभी संकट हरें', 'May Ganesh ji remove every obstacle'),
]

# Calendar entries that repeat another name on the same day.
SKIP = {'Darsha Amavasya', 'Anvadhan', 'Ishti', 'Chandra Darshana'}

# Fixed-date days that the panchang calendar doesn't list.
FIXED = {(1, 1): ('New Year', 'नया साल'), (1, 13): ('Lohri', 'लोहड़ी')}

# ---------------------------------------------------------------- rotating
MORNING = [  # (hindi, english) good-morning lines
    ('आपका दिन मंगलमय हो', 'Have a blessed day'),
    ('प्रभु की कृपा से हर काम सफल हो', 'May God make every task a success'),
    ('नई सुबह, नई उम्मीदें', 'A new morning, new hopes'),
    ('मुस्कुराते रहिए, खुश रहिए', 'Keep smiling, stay happy'),
    ('ईश्वर आपको सदा स्वस्थ रखें', 'May God keep you healthy always'),
    ('हर दिन भगवान का दिया उपहार है', 'Every day is a gift from God'),
    ('आपके घर सुख-शांति बनी रहे', 'May peace and joy fill your home'),
    ('सच्चे मन से की गई प्रार्थना कभी व्यर्थ नहीं जाती',
     'A true prayer is never wasted'),
    ('आज का दिन खुशियों से भरा हो', 'May today be full of happiness'),
    ('भगवान का नाम लें, दिन शुभ होगा', 'Take God\'s name, the day will be good'),
    ('माता-पिता की सेवा ही सच्ची पूजा है',
     'Serving our parents is the truest puja'),
    ('जय श्री राम, शुभ प्रभात', 'Jai Shri Ram, good morning'),
]
MORNING_LOOKS = ['shiv_ghat', 'hanuman_ghat', 'ganesh_ghat', 'ram_ghat',
                 'krishna_river', 'vishnu_kalash', 'lakshmi_lotus',
                 'ram_ghat1', 'krishna_river2', 'durga_lotus', 'hanuman_gada',
                 'saraswati_kalash']
LOOK_MANTRA = {  # (hindi, english) ribbon text per deity
    'shiva_ji.webp': ('ॐ नमः शिवाय', 'Om Namah Shivaya'),
    'hanuman_ji.webp': ('जय बजरंगबली', 'Jai Bajrangbali'),
    'ganesh_ji.webp': ('गणपति बप्पा मोरया', 'Ganpati Bappa Morya'),
    'ram_ji.webp': ('जय श्री राम', 'Jai Shri Ram'),
    'radha_krishna_ji.webp': ('राधे राधे', 'Radhe Radhe'),
    'vishnuji.webp': ('ॐ नमो नारायणाय', 'Om Namo Narayanaya'),
    'laxmi_ji.webp': ('जय माँ लक्ष्मी', 'Jai Maa Lakshmi'),
    'durga_mata_ji.webp': ('जय माता दी', 'Jai Mata Di'),
    'saraswati_ji.webp': ('जय माँ सरस्वती', 'Jai Maa Saraswati'),
    'shani_dev_ji.webp': ('जय शनिदेव', 'Jai Shani Dev'),
}

NIGHT_LINES = [
    ('प्रभु आपको सुख और शांति की नींद दें', 'May God give you peaceful sleep'),
    ('महादेव आपकी रक्षा करें', 'May Mahadev protect you'),
    ('आज के लिए धन्यवाद, कल के लिए प्रार्थना',
     'Thanks for today, a prayer for tomorrow'),
    ('मीठे सपनों के साथ शुभ रात्रि', 'Sweet dreams, good night'),
    ('राम नाम लेकर सोइए', 'Sleep with Ram\'s name on your lips'),
    ('चिंता छोड़िए, प्रभु सब संभाल लेंगे',
     'Leave your worries, God will take care'),
]
NIGHT_LOOKS = ['krishna_night', 'shiv_kailash', 'shiv_night']

# More Gita verses (the first six are in make_status.GITA).
# (shloka lines, hindi meaning, english meaning, source)
GITA_MORE = [
    (['न जायते म्रियते वा कदाचिन्', 'नायं भूत्वा भविता वा न भूयः।',
      'अजो नित्यः शाश्वतोऽयं पुराणो', 'न हन्यते हन्यमाने शरीरे॥'],
     'आत्मा न कभी जन्म लेती है, न मरती है। शरीर के नष्ट होने पर भी '
     'आत्मा नष्ट नहीं होती।',
     'The soul is never born and never dies. It is not destroyed when the '
     'body is destroyed.', (2, 20)),
    (['जातस्य हि ध्रुवो मृत्युर्ध्रुवं जन्म मृतस्य च।',
      'तस्मादपरिहार्येऽर्थे न त्वं शोचितुमर्हसि॥'],
     'जो जन्मा है उसकी मृत्यु निश्चित है और मरने वाले का जन्म। '
     'इसलिए जो टल नहीं सकता, उसका शोक मत करो।',
     'Death is certain for the born, and birth for the dead. Do not grieve '
     'over what cannot be avoided.', (2, 27)),
    (['योगस्थः कुरु कर्माणि सङ्गं त्यक्त्वा धनञ्जय।',
      'सिद्ध्यसिद्ध्योः समो भूत्वा समत्वं योग उच्यते॥'],
     'सफलता और असफलता में समान रहकर कर्म करो। यही समभाव योग है।',
     'Do your work with a steady mind, the same in success and failure. '
     'That evenness is yoga.', (2, 48)),
    (['यद्यदाचरति श्रेष्ठस्तत्तदेवेतरो जनः।',
      'स यत्प्रमाणं कुरुते लोकस्तदनुवर्तते॥'],
     'श्रेष्ठ व्यक्ति जैसा आचरण करता है, दूसरे लोग भी वैसा ही करते हैं।',
     'Whatever a great person does, others follow. The world follows the '
     'example they set.', (3, 21)),
    (['परित्राणाय साधूनां विनाशाय च दुष्कृताम्।',
      'धर्मसंस्थापनार्थाय सम्भवामि युगे युगे॥'],
     'सज्जनों की रक्षा, दुष्टों के विनाश और धर्म की स्थापना के लिए '
     'मैं हर युग में प्रकट होता हूँ।',
     'To protect the good, end evil and establish dharma, I appear in every '
     'age.', (4, 8)),
    (['न हि ज्ञानेन सदृशं पवित्रमिह विद्यते।',
      'तत्स्वयं योगसंसिद्धः कालेनात्मनि विन्दति॥'],
     'इस संसार में ज्ञान के समान पवित्र कुछ भी नहीं है।',
     'Nothing in this world is as pure as knowledge.', (4, 38)),
    (['युक्ताहारविहारस्य युक्तचेष्टस्य कर्मसु।',
      'युक्तस्वप्नावबोधस्य योगो भवति दुःखहा॥'],
     'जो खाने, घूमने, काम करने, सोने और जागने में संयम रखता है, '
     'उसका योग दुःखों को दूर करता है।',
     'For one who is balanced in eating, rest, work, sleep and waking, yoga '
     'removes all sorrow.', (6, 17)),
    (['पत्रं पुष्पं फलं तोयं यो मे भक्त्या प्रयच्छति।',
      'तदहं भक्त्युपहृतमश्नामि प्रयतात्मनः॥'],
     'जो प्रेम से मुझे पत्ता, फूल, फल या जल अर्पित करता है, '
     'मैं उसे प्रेम से स्वीकार करता हूँ।',
     'A leaf, a flower, a fruit or water, offered to me with love, I '
     'gladly accept.', (9, 26)),
    (['अद्वेष्टा सर्वभूतानां मैत्रः करुण एव च।',
      'निर्ममो निरहङ्कारः समदुःखसुखः क्षमी॥'],
     'जो किसी से द्वेष नहीं करता, सबका मित्र और दयालु है, अहंकार रहित '
     'और क्षमाशील है, वह मुझे प्रिय है।',
     'One who hates no one, is friendly and kind to all, free of ego and '
     'forgiving, is dear to me.', (12, 13)),
    (['यत्र योगेश्वरः कृष्णो यत्र पार्थो धनुर्धरः।',
      'तत्र श्रीर्विजयो भूतिर्ध्रुवा नीतिर्मतिर्मम॥'],
     'जहाँ श्रीकृष्ण और अर्जुन हैं, वहीं लक्ष्मी, विजय, ऐश्वर्य और '
     'अटल नीति है।',
     'Where Krishna and Arjuna are, there will surely be prosperity, '
     'victory and righteousness.', (18, 78)),
]
# English meanings for make_status.GITA, in the same order.
GITA_EN = [
    'You have a right to your work, never to its fruits.',
    'Whenever dharma declines and adharma rises, I come forth myself.',
    'Lift yourself by your own effort and never put yourself down. You are '
    'your own friend and your own enemy.',
    'Joy and sorrow, heat and cold come and go. They do not last, so bear '
    'them patiently.',
    'Those who think of me with single-minded devotion, I carry what they '
    'need and protect what they have.',
    'Leave all else and take refuge in me alone. I will free you from all '
    'sins, do not worry.',
]

WEEKDAY_EN = {  # weekday id -> two English designs
    'somvar': [('Happy Monday', 'May Bholenath bless you always',
                'Om Namah Shivaya', 'shiv_kailash'),
               ('Good Morning', 'Har Har Mahadev', 'Om Namah Shivaya',
                'shiv_ghat')],
    'mangalvar': [('Happy Tuesday', 'May Bajrangbali remove every trouble',
                   'Jai Shri Hanuman', 'hanuman_gada'),
                  ('Good Morning', 'Jai Shri Ram', 'Jai Bajrangbali',
                   'hanuman_ghat')],
    'budhvar': [('Happy Wednesday', 'May Ganesh ji bless every task',
                 'Om Gam Ganapataye Namah', 'ganesh_modak'),
                ('Good Morning', 'Have a blessed Wednesday',
                 'Ganpati Bappa Morya', 'ganesh_ghat')],
    'guruvar': [('Happy Thursday', 'May Shri Hari bless you always',
                 'Om Namo Bhagavate Vasudevaya', 'vishnu_kalash'),
                ('Good Morning', 'Have a blessed Thursday', 'Jai Shri Ram',
                 'ram_ghat')],
    'shukravar': [('Happy Friday', 'May Maa Lakshmi bring joy and plenty',
                   'Om Shreem Mahalakshmyai Namah', 'lakshmi_lotus'),
                  ('Jai Mata Di', 'May Maa Durga fulfil your wishes',
                   'Happy Friday', 'durga_lotus')],
    'shanivar': [('Happy Saturday', 'May Shani Dev remove all troubles',
                  'Om Sham Shanaishcharaya Namah', 'shani_night'),
                 ('Good Morning', 'May Hanuman ji protect you',
                  'Jai Bajrangbali', 'hanuman_gada2')],
    'ravivar': [('Happy Sunday', 'May Shri Krishna bless your day',
                 'Radhe Radhe', 'krishna_river'),
                ('Good Morning', 'Have a blessed Sunday', 'Hare Krishna',
                 'krishna_river2')],
}


# ---------------------------------------------------------------- helpers

def design_id(prefix, d):
    s = json.dumps(d, sort_keys=True, ensure_ascii=False) + STYLE
    return '%s_%s' % (prefix, hashlib.sha1(s.encode()).hexdigest()[:8])


def wish_design(lk, title, sub, mantra, lang):
    """A greeting. lk 'P:<bg>' means no deity, the sub-line in a panel."""
    if lk.startswith('P:'):
        return dict(t='wish', bg=lk[2:], title=title, panel=[sub],
                    panel_size=84, mantra=mantra, lang=lang)
    return dict(look(lk), t='wish', title=title, sub=sub, mantra=mantra,
                lang=lang)


def window(items, day_no, show, step):
    """show items starting at a place that moves step items a day."""
    if len(items) <= show:
        return list(items)
    start = (day_no * step) % len(items)
    return [items[(start + i) % len(items)] for i in range(show)]


def load_calendar(year):
    path = os.path.join(ROOT, 'calendar', '%d.json' % year)
    if not os.path.exists(path):
        return {}
    data = json.load(open(path, encoding='utf-8'))
    out = {}
    for (m, days), (_, hdays) in zip(data['english'].items(),
                                     data['hindi'].items()):
        month = dt.datetime.strptime(m, '%B %Y').date()
        for dd, names in days.items():
            day = month.replace(day=int(dd))
            out[day] = list(zip(names, hdays.get(dd, names)))
    return out


def upcoming(today):
    """{festival key: (spec, first date, [(en, hi) names])} for festivals
    from today to WINDOW days ahead (or still running)."""
    cal = {}
    for y in {today.year, (today + dt.timedelta(days=WINDOW)).year}:
        cal.update(load_calendar(y))
    for (mo, dd), names in FIXED.items():
        for y in {today.year, today.year + 1}:
            cal.setdefault(dt.date(y, mo, dd), []).append(names)
    by_name = {n.lower(): f for f in FESTIVALS for n in f['names']}
    found = {}
    back = max(f['days_after'] for f in FESTIVALS)
    for off in range(-back, WINDOW + 1):
        day = today + dt.timedelta(days=off)
        for en, hi in cal.get(day, []):
            f = by_name.get(en.lower())
            if f is None:
                if en in SKIP:
                    continue
                m = next((m for m in MONTHLY if m[1].lower() in en.lower()),
                         None)
                if m is None:
                    continue
                f = dict(key=m[0], monthly=m)
            if off < -f.get('days_after', 0):
                continue
            if f['key'] in found:
                if day == found[f['key']][1]:
                    found[f['key']][2].append((en, hi))
                continue
            found[f['key']] = [f, day, [(en, hi)]]
    # Sakat Chauth is that month's Sankashti: one tab is enough.
    if 'sakat_chauth' in found and found.get('sankashti', [0, 0])[1] == \
            found['sakat_chauth'][1]:
        del found['sankashti']
    return found


# ---------------------------------------------------------------- build

def build(today):
    day_no = (today - dt.date(2000, 1, 1)).days
    cats = []          # frames.json categories
    plan = []          # (category id, frame id, design)
    count = [0]

    def add_cat(cid, en, hi, items, festivals=None, weekday=None):
        frames = []
        for fid, d, tags in items:
            item = {'id': fid,
                    'imageUrl': BASE_URL + 'status/%s/%s.jpg' % (cid, fid),
                    'tags': tags}
            if weekday:
                item['weekday'] = weekday
            frames.append(item)
            plan.append((cid, fid, d, item))
        c = {'id': cid, 'titleEnglish': en, 'titleHindi': hi}
        if festivals:
            c['festivals'] = festivals
        c['frames'] = frames
        cats.append(c)
        count[0] += len(frames)

    def tags(d, extra=()):
        return list(extra) + [t for t in (d.get('title'), d.get('mantra'),
                                          d.get('sub')) if t] + \
            list(d.get('panel') or [])[:1]

    # 1. Festivals, soonest first.
    fest = sorted(upcoming(today).values(), key=lambda v: v[1])
    for f, day, names in fest:
        en_name, hi_name = names[0]
        if 'monthly' in f:
            (key, _, hi_tab, _, looks, m_hi, m_en, s_hi, s_en) = f['monthly']
            spec = dict(key=key, hi=hi_name, en=en_name, looks=looks,
                        mantra_hi=m_hi, mantra_en=m_en, sub_hi=s_hi,
                        sub_en=s_en, title_hi=hi_name, title_en=en_name)
        else:
            spec = f
        hi_title = spec.get('title_hi') or spec['hi']
        en_title = spec.get('title_en') or spec['en']
        old = {c[0]: c for c in ms.FESTIVALS}.get(spec['key'])
        items = []
        if old:  # the designs made before keep their names
            for j, d in enumerate(old[4]):
                items.append(('%s_%d' % (spec['key'], j + 1), d,
                              [spec['en'].lower(), spec['hi']] + tags(d)))
        for lang in ('hi', 'en'):
            for lk in spec['looks']:
                title = hi_title if lang == 'hi' else en_title
                sub = spec['sub_' + lang]
                if lk.startswith('P:') and sub in (SUB_HI, SUB_EN):
                    sub = (title + ' ' + SUB_HI if lang == 'hi'
                           else SUB_EN + '!')
                d = wish_design(lk, title, sub, spec['mantra_' + lang], lang)
                same = {k: v for k, v in d.items() if k != 'lang'}
                if any(x[1] in (same, d) for x in items):
                    continue
                items.append((design_id(spec['key'], d), d,
                              [spec['en'].lower(), spec['hi']] + tags(d)))
        names_all = []
        for en, hi in names:
            names_all += [en, hi]
        names_all += [n for n in spec.get('names', []) if n not in names_all]
        add_cat(spec['key'], spec['en'], spec['hi'], items,
                festivals=names_all)

    # 2. Good morning, rotating.
    morning = []
    for i, (hi, en) in enumerate(MORNING):
        for lang, line in (('hi', hi), ('en', en)):
            lk = MORNING_LOOKS[(i * 2 + (lang == 'en') * 5) %
                               len(MORNING_LOOKS)]
            mantra = LOOK_MANTRA[LOOK[lk]['deity']][lang == 'en']
            title = 'सुप्रभात' if lang == 'hi' else 'Good Morning'
            d = wish_design(lk, title, line, mantra, lang)
            morning.append((design_id('suprabhat', d), d,
                            ['good morning', 'सुप्रभात'] + tags(d)))

    # 3. Weekdays: the Hindi designs made before, plus English.
    weekday_cats = []
    for cid, en, hi, wd, designs in ms.DAYS:
        items = []
        for j, d in enumerate(designs):
            items.append(('%s_%d' % (cid, j + 1), d,
                          [en.lower(), hi, 'photo', 'फोटो'] + tags(d)))
        for title, sub, mantra, lk in WEEKDAY_EN[cid]:
            d = wish_design(lk, title, sub, mantra, 'en')
            items.append((design_id(cid, d), d,
                          [en.lower(), hi, 'photo'] + tags(d)))
        weekday_cats.append((cid, en, hi, items, wd))

    # 4. Gita: the six before (Hindi), their English, and more verses.
    gita = []
    for j, (sl, meaning, src) in enumerate(ms.GITA):
        d = dict(t='gita', bg='kurukshetra_gita', shloka=sl, meaning=meaning,
                 source=src)
        gita.append(('gita_%d' % (j + 1), d,
                     ['gita', 'geeta', 'गीता', 'quote', 'सुविचार', src]))
    for j, (sl, _, src) in enumerate(ms.GITA):
        ch, vs = [int(x) for x in src.replace(',', '').split()[1::2]]
        gita.append(gita_design(sl, GITA_EN[j], (ch, vs), 'en'))
    for sl, mhi, men, cv in GITA_MORE:
        gita.append(gita_design(sl, mhi, cv, 'hi'))
        gita.append(gita_design(sl, men, cv, 'en'))

    # 5. Good night.
    night = []
    for j, d in enumerate(ms.NIGHT):
        night.append(('shubh_ratri_%d' % (j + 1), d,
                      ['good night', 'shubh ratri', 'शुभ रात्रि']))
    for i, (hi, en) in enumerate(NIGHT_LINES):
        for lang, line in (('hi', hi), ('en', en)):
            lk = NIGHT_LOOKS[(i + (lang == 'en') * 2) % len(NIGHT_LOOKS)]
            mantra = LOOK_MANTRA[LOOK[lk]['deity']][lang == 'en']
            title = 'शुभ रात्रि' if lang == 'hi' else 'Good Night'
            d = wish_design(lk, title, line, mantra, lang)
            night.append((design_id('shubh_ratri', d), d,
                          ['good night', 'shubh ratri', 'शुभ रात्रि'] +
                          tags(d)))

    # 6. Thoughts of the day from content/quotes.json (our own lines).
    quotes = json.load(open(os.path.join(ROOT, 'content', 'quotes.json'),
                            encoding='utf-8'))
    thoughts = []
    for i, (hi, en) in enumerate(zip(quotes['hi'], quotes['en'])):
        for lang, q in (('hi', hi), ('en', en)):
            bg = PLAIN[(i * 2 + (lang == 'en')) % len(PLAIN)]
            d = dict(t='wish', bg=bg, lang=lang, panel=[q], panel_size=84,
                     title='सुविचार' if lang == 'hi' else 'Thought of the Day',
                     mantra='शुभ दिन' if lang == 'hi' else 'Have a good day')
            thoughts.append((design_id('suvichar', d), d,
                             ['suvichar', 'सुविचार', 'quote', 'motivation',
                              'thought', q]))

    # How many of each rotating set to show today: fill up to TARGET.
    fixed = count[0] + sum(len(c[3]) for c in weekday_cats)
    show = {'morning': 10, 'gita': 8, 'night': 6}
    show['thoughts'] = max(16, TARGET - fixed - sum(show.values()))

    add_cat('suprabhat', 'Good Morning', 'सुप्रभात',
            window(morning, day_no, show['morning'], 3))
    for cid, en, hi, items, wd in weekday_cats:
        add_cat(cid, en, hi, items, weekday=wd)
    add_cat('suvichar', 'Thoughts', 'सुविचार',
            window(thoughts, day_no, show['thoughts'], 6))
    add_cat('gita', 'Gita', 'गीता ज्ञान',
            window(gita, day_no, show['gita'], 2))
    add_cat('shubh_ratri', 'Good Night', 'शुभ रात्रि',
            window(night, day_no, show['night'], 2))
    return cats, plan


def gita_design(sl, meaning, cv, lang):
    ch, vs = cv
    if lang == 'hi':
        d = dict(t='gita', bg='kurukshetra_gita', shloka=sl, meaning=meaning,
                 source='अध्याय %d, श्लोक %d' % (ch, vs))
    else:
        d = dict(t='gita', bg='kurukshetra_gita', shloka=sl, meaning=meaning,
                 source='Chapter %d, Verse %d' % (ch, vs),
                 head='Bhagavad Gita', foot='Jai Shri Krishna')
    return (design_id('gita', d), d,
            ['gita', 'geeta', 'गीता', 'quote', 'सुविचार', d['source']])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--date', help='YYYY-MM-DD (default: today in India)')
    ap.add_argument('--dry-run', action='store_true',
                    help='only print what would change')
    ap.add_argument('--out', default=ROOT)
    args = ap.parse_args()
    today = (dt.date.fromisoformat(args.date) if args.date
             else dt.datetime.now(IST).date())
    cats, plan = build(today)

    # Photo rings of images already made, from the last frames.json.
    slots = {}
    try:
        for c in json.load(open(os.path.join(args.out, 'frames.json'),
                                encoding='utf-8'))['categories']:
            for fr in c['frames']:
                if 'photo' in fr:
                    slots[fr['id']] = fr['photo']
    except (OSError, ValueError, KeyError):
        pass

    made, keep = 0, set()
    for cid, fid, d, item in plan:
        path = os.path.join(args.out, 'status', cid, fid + '.jpg')
        keep.add(os.path.abspath(path))
        if os.path.exists(path) and fid in slots:
            item['photo'] = slots[fid]
            continue
        made += 1
        if args.dry_run:
            print('new', cid, fid, d.get('title'))
            continue
        draw = {k: v for k, v in d.items() if k != 'lang'}
        img, slot = ms.TEMPLATES[draw['t']](draw)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        img.convert('RGB').save(path, quality=80, optimize=True,
                                progressive=True)
        if slot:
            item['photo'] = slot

    gone = [p for p in glob.glob(os.path.join(args.out, 'status', '*',
                                              '*.jpg'))
            if os.path.abspath(p) not in keep]
    for p in gone:
        if args.dry_run:
            print('remove', os.path.relpath(p, args.out))
        else:
            os.remove(p)
    if not args.dry_run:
        for folder in glob.glob(os.path.join(args.out, 'status', '*')):
            if os.path.isdir(folder) and not os.listdir(folder):
                os.rmdir(folder)
        with open(os.path.join(args.out, 'frames.json'), 'w',
                  encoding='utf-8') as f:
            json.dump({'categories': cats}, f, ensure_ascii=False, indent=2)
            f.write('\n')
    total = sum(len(c['frames']) for c in cats)
    print('%s: %d statuses in %d tabs, %d new images, %d removed' %
          (today, total, len(cats), made, len(gone)))


if __name__ == '__main__':
    main()
