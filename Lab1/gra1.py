import random
import json
import os 

# --- Stałe do konfiguracji ---
ZAKRES_MIN = 0
ZAKRES_MAX = 100
# -----------------------------

class Gracz:
    def __init__(self, nick, najlepszy_wynik=float('inf')):
        self.nick = nick
        self.liczba_prob = 0
        self.najlepszy_wynik = najlepszy_wynik

    def pobierz_nazwe_pliku(self):
        return f"{self.nick}.json"

    def dodaj_probe(self):
        self.liczba_prob += 1

    def aktualizuj_najlepszy_wynik(self):
        if self.liczba_prob < self.najlepszy_wynik:
            self.najlepszy_wynik = self.liczba_prob
            return True # Zwraca True, jeśli wynik został poprawiony
        return False

    def zapisz_dane(self):
        dane = {
            "nick": self.nick,
            "najlepszy_wynik": self.najlepszy_wynik
        }
        nazwa_pliku = self.pobierz_nazwe_pliku()
        try:
            with open(nazwa_pliku, 'w') as f:
                json.dump(dane, f, indent=4)
        except IOError:
            print(f"Błąd zapisu pliku dla gracza {self.nick}.")

# --------------------------------------------------------

def wczytaj_gracza(nick):
    nazwa_pliku = f"{nick}.json"
    if os.path.exists(nazwa_pliku):
        try:
            with open(nazwa_pliku, 'r') as f:
                dane = json.load(f)

            if 'nick' in dane and 'najlepszy_wynik' in dane:
                # Tworzy obiekt Gracz z wczytanym wynikiem
                gracz = Gracz(dane['nick'], dane['najlepszy_wynik'])
                print(f"Wczytano istniejącego gracza: {gracz.nick}. Najlepszy wynik (min. prób): {gracz.najlepszy_wynik}")
                return gracz
            else:
                print("Błąd: Plik danych jest niekompletny. Tworzę nowego gracza.")
                return Gracz(nick)

        except (IOError, json.JSONDecodeError):
            print("Błąd odczytu lub parsowania pliku danych. Tworzę nowego gracza.")
            return Gracz(nick)
    else:
        # Plik nie istnieje, to jest nowy gracz
        return Gracz(nick)

def pobierz_nick_gracza():
    while True:
        nick = input("Proszę podać swój nick: ").strip()
        if nick:
            return nick
        print("Nick nie może być pusty. Spróbuj ponownie.")

def generuj_tajna_liczbe(min_zakres, max_zakres):
    return random.randint(min_zakres, max_zakres)

def pobierz_zgadywana_liczbe(min_zakres, max_zakres):
    while True:
        try:
            zgadywana_liczba = int(input(f"Zgadnij liczbę (między {min_zakres} a {max_zakres}): "))
            if min_zakres <= zgadywana_liczba <= max_zakres:
                return zgadywana_liczba
            else:
                print(f"Liczba musi być w zakresie od {min_zakres} do {max_zakres}. Spróbuj ponownie.")
        except ValueError:
            print("To nie jest prawidłowa liczba całkowita. Spróbuj ponownie.")

def graj_w_zgadywanie(gracz, min_zakres, max_zakres):
    """Główna logika gry w zgadywanie."""
    tajna_liczba = generuj_tajna_liczbe(min_zakres, max_zakres)
    gracz.liczba_prob = 0 # Resetowanie liczby prób na początku nowej rundy

    print("\n----------------------------------------------------")
    print(f"Witaj, {gracz.nick}! Zaczynamy rundę.")
    # Czytelne wyświetlanie "nieskończoności"
    wynik_str = gracz.najlepszy_wynik if gracz.najlepszy_wynik != float('inf') else "Brak"
    print(f"Twój dotychczasowy najlepszy wynik (min. prób): {wynik_str}")
    print(f"Program wylosował liczbę od {min_zakres} do {max_zakres}. Zgadnij ją!")
    print("----------------------------------------------------")

    zgadnieto = False
    while not zgadnieto:
        gracz.dodaj_probe()
        zgadywana_liczba = pobierz_zgadywana_liczbe(min_zakres, max_zakres)

        if zgadywana_liczba < tajna_liczba:
            print("Za mało! Spróbuj podać większą liczbę.")
        elif zgadywana_liczba > tajna_liczba:
            print("Za dużo! Spróbuj podać mniejszą liczbę.")
        else:
            print("\nGRATULACJE!")
            print(f"Zgadłeś liczbę {tajna_liczba} w **{gracz.liczba_prob}** próbach!")
            
            # Sprawdzenie i aktualizacja najlepszego wyniku
            if gracz.aktualizuj_najlepszy_wynik():
                print(f"NOWY NAJLEPSZY WYNIK! Nowy rekord: {gracz.najlepszy_wynik} prób.")
            
            zgadnieto = True

def menu_glowne():
    print("==============================================")
    print("      WITAJ W GRZE W ZGADYWANIE LICZB!        ")
    print("==============================================")

    wprowadzony_nick = pobierz_nick_gracza()
    gracz = wczytaj_gracza(wprowadzony_nick)

    while True:
        graj_w_zgadywanie(gracz, ZAKRES_MIN, ZAKRES_MAX)
        gracz.zapisz_dane()
        while True:
            decyzja = input("\nCzy chcesz zagrać ponownie? (t/n): ").lower().strip()
            if decyzja in ('t', 'n'):
                break
            print("Nieprawidłowy wybór. Wpisz 't' (tak) lub 'n' (nie).")
        if decyzja == 'n':
            print("\n----------------------------------------------------")
            print(f"Dziękuję za grę, {gracz.nick}!")
            print(f"Twój ostateczny najlepszy wynik (min. prób): {gracz.najlepszy_wynik}")
            print("Do zobaczenia!")
            print("----------------------------------------------------")
            break

if __name__ == "__main__":
    menu_glowne()