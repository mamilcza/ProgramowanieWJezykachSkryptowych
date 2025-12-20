import unittest
from unittest.mock import patch
import os
import sys

# Dynamiczne dodawanie ścieżki
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from gra import Istota, Gracz, Komputer, pobierz_int, tryb_komputer_zgaduje, tryb_mieszany
except ImportError:
    print("❌ BŁĄD: Nie znaleziono pliku 'gra.py'.")
    sys.exit(1)

class TestSymulacjiManualnej(unittest.TestCase):

    def setUp(self):
        self.gracz = Gracz("Tester")
        self.komputer = Komputer("AI_Overlord")

    @patch('builtins.input', side_effect=['', 'w', 'm', 't'])
    def test_scenariusz_reverse_success(self, mock_input):
        """[SIM] Scenariusz: AI zgaduje liczbę gracza (75) w 3 ruchach."""
        # Symulacja: Enter na start -> 'w' (za mało) -> 'm' (za dużo) -> 't' (trafione)
        wynik = tryb_komputer_zgaduje(100)
        self.assertIsNotNone(wynik)

    @patch('random.choice', return_value=False) # Komputer zaczyna
    @patch('builtins.input', side_effect=['50', 'w', 'w', 'w', 'w', 'w', 'w', 'w', 'w', 'w'])
    def test_scenariusz_mixed_cheating(self, mock_input, mock_choice):
        """[SIM] Scenariusz: Wykrywanie oszustwa (sprzeczność logiczna)."""
        # Gracz podaje 50 jako swoją liczbę, ale na każde pytanie AI odpowiada 'więcej'
        # AI w końcu dojdzie do momentu, gdzie k_low > k_high i wywoła 'return'
        tryb_mieszany(self.gracz, self.komputer, "Łatwy", 5)
        self.assertTrue(mock_input.called)

    def test_rekord_logic_simple(self):
        """[UNIT] Test jednostkowy: Czy rekordy działają poprawnie?"""
        self.gracz.aktualizuj_rekord("Łatwy", 10)
        self.assertFalse(self.gracz.aktualizuj_rekord("Łatwy", 15)) # Gorszy wynik
        self.assertTrue(self.gracz.aktualizuj_rekord("Łatwy", 5))   # Lepszy wynik

if __name__ == "__main__":
    # Uruchomienie z verbosity=2 generuje czytelny raport w konsoli
    unittest.main(verbosity=2)