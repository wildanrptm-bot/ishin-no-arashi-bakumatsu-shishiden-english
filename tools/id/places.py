"""Indonesian names of the town spots (tl/progstr/09..11): "<Name> <Kind>" becomes "<Kind> <Name>".

Indonesian puts the kind first ("Mito Inn" -> "Penginapan Mito"), so the town spot lists are
rewritten by rule instead of by hand: the same wording for every inn, residence, castle and so
on. Only lines whose English ends in a known kind are touched; everything else in the file is
left as it is, so the dialogue lines around them are translated by hand.

    python3 tools/id/places.py [--ref dced384] [--dry]
"""
import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FILES = ['tl/progstr/09_system_a.txt', 'tl/progstr/10_system_b.txt', 'tl/progstr/11_system_c.txt']

# English kind -> Indonesian kind put in front of the name (longest match first)
KIND = [
    ('Western Medical School', 'Sekolah Kedokteran Barat'),
    ('Naval Training School', 'Sekolah Latih Angkatan Laut'),
    ('Naval School', 'Sekolah Angkatan Laut'),
    ('Western School', 'Sekolah Barat'),
    ('Dutch School', 'Sekolah Belanda'),
    ('Confucian School', 'Sekolah Konfusian'),
    ('Domain School', 'Sekolah Domain'),
    ('Medical Institute', 'Institut Kedokteran'),
    ('Drill Ground', 'Lapangan Latih'),
    ('Execution Site', 'Tempat Hukuman'),
    ('Trading House', 'Rumah Dagang'),
    ('Trading Post', 'Pos Dagang'),
    ('Labour Office', 'Kantor Buruh'),
    ('Photo Studio', 'Studio Foto'),
    ('Spa Inn', 'Penginapan Pemandian'),
    ('Spa', 'Pemandian'),
    ('Castle', 'Kastil'),
    ('Inn', 'Penginapan'),
    ('Lodging', 'Penginapan'),
    ('Tavern', 'Kedai'),
    ('Taproom', 'Kedai Minum'),
    ('Eatery', 'Warung'),
    ('Teahouse', 'Kedai Teh'),
    ('Restaurant', 'Restoran'),
    ('Sundries', 'Kelontong'),
    ('Swords', 'Toko Pedang'),
    ('Armourer', 'Toko Baju Besi'),
    ('Clinic', 'Klinik'),
    ('Wharf', 'Dermaga'),
    ('Magistrate', 'Kantor Magistrat'),
    ('Barracks', 'Barak'),
    ('Jin\'ya', "Jin'ya"),
    ('Honjin', 'Honjin'),
    ('Furnace', 'Tungku'),
    ('Depot', 'Gudang'),
    ('Battery', 'Baterai Meriam'),
    ('Post', 'Pos'),
    ('HQ', 'Markas'),
    ('Villa', 'Vila'),
    ('Residence', 'Kediaman'),
    ('House', 'Rumah'),
    ('Tenement', 'Rumah Deret'),
    ('Townhouse', 'Rumah Kota'),
    ('Bathhouse', 'Pemandian Umum'),
    ('Tobacconist', 'Toko Tembakau'),
    ('Academy', 'Akademi'),
    ('School', 'Sekolah'),
    ('Shrine', 'Kuil'),
    ('Gate', 'Gerbang'),
    ('Bridge', 'Jembatan'),
    ('Pond', 'Kolam'),
    ('Grounds', 'Lapangan'),
    ('Ground', 'Lapangan'),
    ('Riverbank', 'Tepi Sungai'),
    ('Shore', 'Pesisir'),
    ('Park', 'Taman'),
    ('Office', 'Kantor'),
    ('Hall', 'Balai'),
    ('Shop', 'Toko'),
    ('Harbour', 'Pelabuhan'),
    ('Port', 'Pelabuhan'),
    ('Hill', 'Bukit'),
    ('Bay', 'Teluk'),
    ('Island', 'Pulau'),
]
# whole names that do not follow the rule (idioms, titles, abbreviations)
WHOLE = {
    "Samurai House": "Rumah Samurai",
    "Samurai Home": "Rumah Samurai",
    "Noble Home": "Rumah Bangsawan",
    "Scholar Home": "Rumah Cendekia",
    "In Castle": "Di Dalam Kastil",
    "Town Magistrate": "Kantor Magistrat Kota",
    "South Magistrate": "Kantor Magistrat Selatan",
    "North Magistrate": "Kantor Magistrat Utara",
    "Shoshidai Office": "Kantor Shoshidai",
    "Protector's Residence": "Kediaman Pelindung",
    "Kōnoike Main House": "Rumah Utama Kōnoike",
    "Kondō's Villa": "Vila Kondō",
    "Hishiya Kimono Shop": "Toko Kimono Hishiya",
    "Foreigners' House": "Rumah Orang Asing",
    "Dock Labour Office": "Kantor Buruh Dermaga",
    "Infantry Barracks": "Barak Infanteri",
    "Archery Ground": "Lapangan Panah",
    "Warship Depot": "Gudang Kapal Perang",
    "Gunnery": "Artileri",
    "Takashima Gunnery": "Artileri Takashima",
    "Shinobazu Pond": "Kolam Shinobazu",
    "Hamaguri Gate": "Gerbang Hamaguri",
    "Sakurada Gate": "Gerbang Sakurada",
    "Yamaguchi Govt. Hall": "Kantor Pemerintah Yamaguchi",
    "Hino Post Town": "Kota Pos Hino",
    "Castle Town Inn": "Penginapan Kota Kastil",
    "North Town Tavern": "Kedai Kota Utara",
    "North Town Sundries": "Kelontong Kota Utara",
    "North Town Eatery": "Warung Kota Utara",
    "North Town Restaurant": "Restoran Kota Utara",
    "North Town Inn": "Penginapan Kota Utara",
    "South Town Tavern": "Kedai Kota Selatan",
    "Harbour Tavern": "Kedai Pelabuhan",
    "Gate Teahouse": "Kedai Teh Gerbang",
    "Kajiya-chō Clinic": "Klinik Kajiya-chō",
    "Kajiya-chō Eatery": "Warung Kajiya-chō",
    "Hagi Harbour Eatery": "Warung Pelabuhan Hagi",
    "East Hagi Inn": "Penginapan Hagi Timur",
    "Shitamachi Tenement": "Rumah Deret Shitamachi",
    "Shitamachi Tavern": "Kedai Shitamachi",
    "Shitamachi Sundries": "Kelontong Shitamachi",
    "Shitamachi Eatery": "Warung Shitamachi",
    "Kawaramachi Tenement": "Rumah Deret Kawaramachi",
    "Sanjō Riverside Tavern": "Kedai Tepi Sungai Sanjō",
    "Sanjō Riverbank": "Tepi Sungai Sanjō",
    "Shijō Riverbank": "Tepi Sungai Shijō",
    "Juzuyamachi Teahouse": "Kedai Teh Juzuyamachi",
    "Kozukappara Grounds": "Lapangan Kozukappara",
    "Etchūjima Drill Ground": "Lapangan Latih Etchūjima",
    "Totsukawa Magistrate": "Kantor Magistrat Totsukawa",
    "Yamato Magistrate": "Kantor Magistrat Yamato",
    "Kanagawa Magistrate": "Kantor Magistrat Kanagawa",
    "Shimonoseki Magistrate": "Kantor Magistrat Shimonoseki",
    "Nagasaki Magistrate": "Kantor Magistrat Nagasaki",
    "Fushimi Magistrate": "Kantor Magistrat Fushimi",
    "Riding Ground": "Lapangan Berkuda",
    "Wharf Battery": "Baterai Dermaga",
    "Kamakura Buddha": "Patung Buddha Kamakura",
    "Kōki Trading Co.": "Perusahaan Dagang Kōki",
    "JM Company": "Perusahaan JM",
    "Boat Depot": "Gudang Perahu",
    "Garden Teahouse": "Kedai Teh Taman",
    "Seaside Teahouse": "Kedai Teh Tepi Laut",
    "Spear Dōjō": "Dōjō Tombak",
    "Takechi Dōjō": "Dōjō Takechi",
    "Hineno Dōjō": "Dōjō Hineno",
    "Itō Dōjō": "Dōjō Itō",
    "Chiba Dōjō": "Dōjō Chiba",
    "Shachū HQ": "Markas Shachū",
    "Job Broker": "Perantara Kerja",
    "Ikegami Honmon-ji": "Ikegami Honmon-ji",
}
KANA = re.compile(r'^[A-Za-zŌōŪū\'’ .-]+$')


def translate(en):
    """-> Indonesian name, or None when the English is not a town spot name."""
    if en in WHOLE:
        return WHOLE[en]
    for kind, id_kind in KIND:
        if en.endswith(' ' + kind):
            name = en[:-(len(kind) + 1)]
            if not name or not KANA.match(name):
                return None
            return id_kind + ' ' + name
    return None


def ref_text(path, ref):
    return subprocess.run(['git', 'show', '%s:%s' % (ref, path)], cwd=ROOT,
                          stdout=subprocess.PIPE, check=True).stdout.decode('utf-8')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ref', default='dced384')
    ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()
    seen = untranslated = 0
    for rel in FILES:
        path = os.path.join(ROOT, rel)
        en = {}
        for ln in ref_text(rel, a.ref).split('\n'):
            if '\t' in ln and not ln.startswith('#'):
                k, v = ln.split('\t', 1)
                en[k] = v
        out, left = [], []
        for ln in open(path, encoding='utf-8').read().split('\n'):
            if ln.startswith('#') or '\t' not in ln:
                out.append(ln)
                continue
            k, v = ln.split('\t', 1)
            idn = translate(en.get(k, ''))
            if idn is not None:
                out.append('%s\t%s' % (k, idn))
                seen += 1
            else:
                out.append(ln)
                if v == en.get(k):
                    left.append((k, v))
                untranslated += 1
        if not a.dry:
            open(path, 'w', encoding='utf-8').write('\n'.join(out))
    print('%d town spots by rule; %d lines left for hand work' % (seen, untranslated))
    print('not a name (translate by hand):')
    for k, v in left:
        print('  %s\t%s' % (k, v))


if __name__ == '__main__':
    main()
