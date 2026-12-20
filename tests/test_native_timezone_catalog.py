"""Setup/runtime catalog boundaries; native UI evidence is independently sealed."""
import json,struct,tempfile,unittest
from pathlib import Path
from stage_control_panel_assets import parse_native_timezone_registry
from win95lx.control_panel.datetime_settings import NATIVE_ZONE_MAP,native_zone_catalog,native_daylight_catalog


def registry():
    sections=[]
    for index,(key,(zone,offset)) in enumerate(NATIVE_ZONE_MAP.items()):
        tzi=bytearray(44);struct.pack_into('<i',tzi,0,-offset)
        if index%2:
            struct.pack_into('<H',tzi,14,10);struct.pack_into('<H',tzi,30,3)
        sections.append('[HKEY_LOCAL_MACHINE\\Software\\Microsoft\\Windows\\CurrentVersion\\Time Zones\\'+key+']\n"Display"="'+key+'"\n"TZI"=hex:'+','.join(f'{b:02x}'for b in tzi))
    return '\n\n'.join(sections)


class NativeTimezoneCatalogTests(unittest.TestCase):
    def test_complete_catalog_round_trip_keeps_bias_and_capability_separate(self):
        rows=parse_native_timezone_registry(registry())
        self.assertEqual(len(rows),52);self.assertEqual(sum(r['daylight_available']for r in rows),26)
        with tempfile.TemporaryDirectory()as d:
            path=Path(d);(path/'native-timezones.json').write_text(json.dumps(dict(schema=2,zones=rows)))
            self.assertEqual(native_zone_catalog(path),tuple((r['display'],r['zone'],r['offset'])for r in rows))
            self.assertEqual(native_daylight_catalog(path),{r['zone']:r['daylight_available']for r in rows})
    def test_duplicate_or_incomplete_registry_cannot_publish(self):
        text=registry();first=text.split('\n\n')[0]
        for bad in (text+'\n\n'+first,'\n\n'.join(text.split('\n\n')[1:])):
            with self.subTest(bad=bad[:60]),self.assertRaises(ValueError):parse_native_timezone_registry(bad)
    def test_truncated_tzi_or_bias_mismatch_cannot_publish(self):
        text=registry();line=next(l for l in text.splitlines()if l.startswith('"TZI"'))
        for changed in (line.rsplit(',',1)[0],line.replace('hex:','hex:ff,',1)):
            with self.assertRaises(ValueError):parse_native_timezone_registry(text.replace(line,changed,1))
        changed=line[:line.index('hex:')+4]+'ff,ff,ff,7f'+line[line.index('hex:')+4+11:]
        with self.assertRaises(ValueError):parse_native_timezone_registry(text.replace(line,changed,1))
    def test_transition_months_must_be_valid_and_paired(self):
        text=registry();section=text.split('\n\n')[0];prefix,raw=section.split('"TZI"=hex:');data=bytearray.fromhex(raw.replace(',',' '))
        for sm,dm in ((13,3),(10,13),(0,3),(10,0)):
            struct.pack_into('<H',data,14,sm);struct.pack_into('<H',data,30,dm)
            bad=prefix+'"TZI"=hex:'+','.join(f'{v:02x}'for v in data)
            with self.subTest(sm=sm,dm=dm),self.assertRaises(ValueError):parse_native_timezone_registry(text.replace(section,bad,1))
    def test_legacy_bundle_is_not_guessed_to_have_capability_data(self):
        rows=parse_native_timezone_registry(registry())
        for row in rows:row.pop('daylight_available')
        with tempfile.TemporaryDirectory()as d:
            p=Path(d);(p/'native-timezones.json').write_text(json.dumps(dict(zones=rows)))
            self.assertEqual(len(native_zone_catalog(p)),52)
            with self.assertRaisesRegex(ValueError,'Restage'):native_daylight_catalog(p)
    def test_runtime_rejects_duplicates_misallocation_bad_types_and_order(self):
        rows=parse_native_timezone_registry(registry())
        variants=[]
        for field,value in (('id',rows[1]['id']),('zone','Etc/UTC'),('offset',True),('display','bad\nlabel'),('daylight_available',1)):
            bad=json.loads(json.dumps(rows));bad[0][field]=value;variants.append(bad)
        variants.append(list(reversed(rows)))
        with tempfile.TemporaryDirectory()as d:
            p=Path(d)
            for bad in variants:
                (p/'native-timezones.json').write_text(json.dumps(dict(schema=2,zones=bad)))
                with self.subTest(first=bad[0]),self.assertRaises(ValueError):native_daylight_catalog(p)
