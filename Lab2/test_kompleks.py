import unittest
from unittest.mock import patch
import os
import json
import sys

# Dynamiczne dodawanie ścieżki
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from gra import Istota, Gracz, Komputer, pobierz_int, tryb_komputer_zgaduje, wczytaj_istote
except ImportError as e:
    print(f"\n❌ BŁĄD IMPORTU: {e}")
    sys.exit(1)

class TestGryRozszerzony(unittest.TestCase):

    def setUp(self):
        """Przygotowanie środowiska przed każdym testem."""
        self.test_nick = "Tester_Pro"
        self.test_file = f"{self.test_nick}_data.json"
        if os.path.exists(self.test_file):
            os.remove(self.test_file)

    def tearDown(self):
        """Sprzątanie plików po testach."""
        if os.path.exists(self.test_file):
            os.remove(self.test_file)

    # --- NOWE TESTY JEDNOSTKOWE (LOGIKA KLAS) ---

    def test_rekord_none_to_value(self):
        """[UNIT] Czy rekord poprawnie zmienia się z None na pierwszą wartość?"""
        gracz = Gracz(self.test_nick)
        wynik = gracz.aktualizuj_rekord("Łatwy", 15)
        self.assertTrue(wynik)
        self.assertEqual(gracz.statystyki["rekordy"]["Łatwy"], 15)

    def test_rekord_no_change_on_equal(self):
        """[UNIT] Czy rekord pozostaje bez zmian przy takim samym wyniku?"""
        gracz = Gracz(self.test_nick)
        gracz.aktualizuj_rekord("Normalny", 50)
        wynik = gracz.aktualizuj_rekord("Normalny", 50)
        self.assertFalse(wynik, "Rekord nie powinien być uznany za 'poprawiony' przy tym samym wyniku.")

    def test_multi_stats_increment(self):
        """[UNIT] Czy liczniki wygranych i przegranych Multi poprawnie rosną?"""
        gracz = Gracz(self.test_nick)
        self.assertEqual(gracz.statystyki["multi_wygrane"], 0)
        
        gracz.statystyki["multi_wygrane"] += 1
        gracz.statystyki["multi_przegrane"] += 2
        
        self.assertEqual(gracz.statystyki["multi_wygrane"], 1)
        self.assertEqual(gracz.statystyki["multi_przegrane"], 2)

    def test_istota_initialization_with_data(self):
        """[UNIT] Czy inicjalizacja Istoty z gotowymi danymi działa poprawnie?"""
        custom_data = {
            "rekordy": {"Łatwy": 5, "Normalny": 10, "Trudny": 100},
            "multi_wygrane": 7,
            "multi_przegrane": 3
        }
        npc = Istota("NPC", dane=custom_data)
        self.assertEqual(npc.statystyki["rekordy"]["Trudny"], 100)
        self.assertEqual(npc.statystyki["multi_wygrane"], 7)

    # --- TESTY ODPORNOŚCI (INPUT I AI) ---

    @patch('builtins.input', side_effect=['   ', 'abc', '50'])
    def test_input_whitespace_and_strings(self, mock_input):
        """[INPUT] Czy program radzi sobie z pustymi spacjami i tekstem?"""
        wynik = pobierz_int("Test: ", 0, 100)
        self.assertEqual(wynik, 50)

    @patch('builtins.input', side_effect=['m', 'm', 'm', 'm'])
    def test_ai_exhaustion(self, mock_input):
        """[AI] Czy AI przerwie pracę, gdy użytkownik wymusi zakres mniejszy niż 0?"""
        # Zgadujemy liczbę w zakresie 0-2, ale ciągle mówimy "mniej"
        wynik = tryb_komputer_zgaduje(2)
        self.assertIsNone(wynik, "AI powinno wykryć błąd logiczny, gdy low > high.")

    def test_save_and_load_integrity(self):
        """[FILE] Czy po zapisie i odczycie wszystkie klucze rekordów istnieją?"""
        gracz = Gracz(self.test_nick)
        gracz.aktualizuj_rekord("Trudny", 999)
        gracz.zapisz_dane()
        
        wczytany = wczytaj_istote(self.test_nick, Gracz)
        self.assertIn("Łatwy", wczytany.statystyki["rekordy"])
        self.assertEqual(wczytany.statystyki["rekordy"]["Trudny"], 999)

if __name__ == "__main__":
    unittest.main(verbosity=2)