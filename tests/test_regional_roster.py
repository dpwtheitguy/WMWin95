"""Regression vectors from English Windows 95 Regional Settings and format APIs."""
from dataclasses import asdict,replace
from datetime import datetime
import json,sys,unittest,tempfile
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from win95lx.control_panel.regional_preferences import (
    LOCALES, REGIONS, LEGACY_REGIONS, RegionalPreferences, RegionalController,
    config_path, current, regional_preset,
)

class LocaleTests(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        home=patch('pathlib.Path.home',return_value=Path(folder.name))
        home.start()
        self.addCleanup(home.stop)
        self.path=config_path()
        self.when=datetime(2001,2,3,17,5,7)

    def test_roster(self):
        self.assertEqual(len(REGIONS),50)
        self.assertEqual(len({v.lcid for v in LOCALES.values()}),50)
        for i,name,lcid in ((0,'Afrikaans',0x436),(7,'English (British)',0x809),
                            (14,'English (United States)',0x409),(42,'Spanish (Modern Sort)',0xc0a),
                            (46,'Spanish (Traditional Sort)',0x40a),(49,'Swedish',0x41d)):
            self.assertEqual(REGIONS[i],name)
            self.assertEqual(LOCALES[name].lcid,lcid)
        self.assertEqual(regional_preset(REGIONS[14]),RegionalPreferences())
        self.assertEqual([sum(len(getattr(row,k)) for row in LOCALES.values())
                          for k in ('time_style','short_date','long_date')],[174,169,119])

    def test_all_presets_save_reopen_and_format(self):
        sheet=RegionalController(self.path)
        for name in REGIONS:
            with self.subTest(name=name):
                target=regional_preset(name)
                sheet.pending=target
                self.assertTrue(sheet.save_changes())
                self.assertEqual(json.loads(self.path.read_text()),asdict(target))
                self.assertEqual(RegionalController(self.path).applied,target)
                self.assertEqual(current(),target)
                self.assertEqual(target.calculator_input(target.number('1234.56')),'1234.56')
                self.assertEqual(target.calculator_text('1.25'),'1'+target.decimal+'25')
                self.assertEqual(target.list_text(('a','b')),'a'+target.list_separator+'b')
                for key in ('time_style','short_date','long_date'):
                    for pattern in getattr(LOCALES[name],key):
                        variant=replace(target,**{key:pattern}).validate()
                        render=variant.time if key=='time_style' else variant.date
                        self.assertTrue(render(self.when,pattern))

    def test_legacy_files_unchanged(self):
        self.path.parent.mkdir(parents=True)
        for name in LEGACY_REGIONS:
            saved=replace(regional_preset(name),currency='ZZZ',digits=4,short_date='dd-MMM-yyyy')
            raw=json.dumps(asdict(saved),ensure_ascii=False).encode()
            self.path.write_bytes(raw)
            sheet=RegionalController(self.path)
            self.assertEqual(sheet.pending,saved)
            self.assertFalse(sheet.save_changes())
            self.assertEqual(self.path.read_bytes(),raw)
            sheet.pending=regional_preset('Swedish')
            sheet.cancel()
            self.assertEqual(sheet.pending,saved)
            self.assertEqual(self.path.read_bytes(),raw)
        self.assertNotIn('Japanese',REGIONS)
        with self.assertRaises(ValueError):regional_preset('Unknown')

    def test_currency_zero_fraction(self):
        italy=regional_preset('Italian (Standard)')
        self.assertEqual((italy.currency_digits,italy.currency_decimal),(0,''))
        self.assertEqual(italy.number('-123456789.25',True),'-L. 123.456.789')
        self.assertEqual(italy.number('-0.001',True),italy.number(0,True))
        self.assertEqual(italy.number('2.5',True),'L. 3')
        with self.assertRaises(ValueError):replace(italy,currency_digits=2).validate()
        with self.assertRaises(ValueError):replace(RegionalPreferences(),currency_digits=0,currency_decimal='').validate()
        self.assertEqual(replace(italy,currency_digits=2,currency_decimal=',').validate().number('2.5',True),'L. 2,50')
        self.assertEqual(italy.number('2.5'),'2,50')

    def test_historical_symbols_and_abbreviations(self):
        french=regional_preset('French (Standard)')
        self.assertEqual(french.number('-123456789.25',True),'-123\xa0456\xa0789,25 F')
        self.assertEqual(french.date(self.when,'ddd dd MMM yyyy'),'sam. 03 févr. 2001')
        self.assertEqual(regional_preset('German (Standard)').number(-1234,True),'-1.234,00 DM')
        self.assertEqual(regional_preset('Portuguese (Standard)').number('1234.25',True),'1.234$25 Esc.')

    def test_explicit_patterns(self):
        italian=regional_preset('Italian (Standard)')
        self.assertEqual(italian.time(self.when),'17.05.07')
        self.assertEqual(italian.short_time(self.when),'17.05')
        self.assertEqual(italian.time(self.when,'H:mm'),'17:05')
        self.assertEqual(replace(italian,time_separator=':').short_time(self.when),'17:05')
        self.assertEqual(regional_preset('Icelandic').date(self.when,"d. M. 'yy."),'3. 2. yy.')
        self.assertEqual(regional_preset('Spanish (Modern Sort)').time(self.when,"HH'H'mm'''"),"17H05'")
        dutch=regional_preset('Dutch (Standard)')
        self.assertEqual(dutch.date(self.when,'dd/MM/yy'),'03/02/01')
        self.assertEqual(replace(dutch,date_separator='.').date(self.when),'3.2.01')

    def test_save_failure(self):
        sheet=RegionalController(self.path)
        sheet.pending=regional_preset('Italian (Standard)')
        sheet.save_changes()
        old=self.path.read_bytes()
        sheet.pending=regional_preset('English (British)')
        with patch.object(Path,'replace',side_effect=PermissionError('Not permitted')):
            with self.assertRaises(PermissionError):sheet.save_changes()
        self.assertEqual(sheet.backend.preferences(),sheet.applied)
        self.assertEqual(self.path.read_bytes(),old)
        self.assertEqual(list(self.path.parent.iterdir()),[self.path])
        self.assertEqual(sheet.pending.region,'English (British)')
        self.assertTrue(sheet.save_changes())
        self.assertEqual(current(),sheet.pending)
