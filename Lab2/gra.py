import random
import json
import os

# --- Konfiguracja Poziomów ---
POZIOMY = {
    "1": ("Łatwy", 100),
    "2": ("Normalny", 10000),
    "3": ("Trudny", 1000000)
}

class Istota:
    def __init__(self, nick, dane=None):
        self.nick = nick
        self.statystyki = dane if dane else {
            "rekordy": {"Łatwy": None, "Normalny": None, "Trudny": None},
            "multi_wygrane": 0,
            "multi_przegrane": 0
        }

    def aktualizuj_rekord(self, poziom, proby):
        obecny = self.statystyki["rekordy"].get(poziom)
        if obecny is None or proby < obecny:
            self.statystyki["rekordy"][poziom] = proby
            return True
        return False

    def zapisz_dane(self):
        nazwa_pliku = f"{self.nick}_data.json"
        try:
            with open(nazwa_pliku, 'w', encoding='utf-8') as f:
                json.dump(self.statystyki, f, indent=4)
        except Exception as e:
            print(f"\n[BŁĄD ZAPISU] {e}")

class Gracz(Istota): pass
class Komputer(Istota): pass

# --- Funkcje Walidacji ---

def pobierz_int(komunikat, min_v=None, max_v=None):
    """Pobiera liczbę całkowitą i sprawdza jej zakres."""
    while True:
        try:
            wartosc = int(input(komunikat))
            if (min_v is not None and wartosc < min_v) or (max_v is not None and wartosc > max_v):
                print(f"Błąd: Podaj liczbę od {min_v} do {max_v}.")
                continue
            return wartosc
        except ValueError:
            print("Błąd: To nie jest poprawna liczba całkowita.")

def pobierz_wybor(komunikat, poprawne_opcje):
    """Gwarantuje, że użytkownik wybierze jedną z dozwolonych opcji."""
    while True:
        wybor = input(komunikat).lower().strip()
        if wybor in poprawne_opcje:
            return wybor
        print(f"Błąd: Nieprawidłowy wybór. Dostępne opcje: {', '.join(poprawne_opcje)}")

# --- Tryby Gry ---

def tryb_komputer_zgaduje(max_zakres):
    print(f"\nPomyśl liczbę od 0 do {max_zakres}.")
    input("Naciśnij Enter, gdy będziesz gotowy...")
    
    low, high = 0, max_zakres
    proby = 0
    
    while low <= high:
        proby += 1
        strzal = (low + high) // 2
        print(f"\nPróba nr {proby}. Czy to {strzal}?")
        odp = pobierz_wybor("Podaj: [t]ak, [m]niej, [w]ięcej: ", ['t', 'm', 'w'])
        
        if odp == 't':
            print(f"Komputer wygrał w {proby} próbach!")
            return proby
        elif odp == 'm':
            high = strzal - 1
        elif odp == 'w':
            low = strzal + 1
            
        if low > high:
            print("[BŁĄD LOGICZNY] Twoje odpowiedzi są sprzeczne!")
            return None

def tryb_mieszany(gracz, komputer, poziom_nazwa, max_zakres):
    print(f"\n--- POJEDYNEK: {gracz.nick} vs AI ---")
    liczba_ai = random.randint(0, max_zakres)
    k_low, k_high = 0, max_zakres
    kolej_gracza = random.choice([True, False])
    
    runda = 1
    while True:
        if kolej_gracza:
            print(f"\n[RUNDA {runda}] Twoja tura:")
            strzal = pobierz_int(f"Zgadnij liczbę AI (0-{max_zakres}): ", 0, max_zakres)
            if strzal == liczba_ai:
                print(f"ZWYCIĘSTWO! Trafiłeś w {runda}. rundzie!")
                gracz.statystyki["multi_wygrane"] += 1
                komputer.statystyki["multi_przegrane"] += 1
                return
            print("AI: Moja liczba jest MNIEJSZA" if strzal > liczba_ai else "AI: Moja liczba jest WIĘKSZA")
        else:
            strzal_ai = (k_low + k_high) // 2
            print(f"\n[RUNDA {runda}] Ruch AI: {strzal_ai}")
            odp = pobierz_wybor("Twoja odpowiedź: [t]ak, [m]niej, [w]ięcej: ", ['t', 'm', 'w'])
            
            if odp == 't':
                print(f"AI wygrywa w {runda}. rundzie!")
                komputer.statystyki["multi_wygrane"] += 1
                gracz.statystyki["multi_przegrane"] += 1
                return
            elif odp == 'm': k_high = strzal_ai - 1
            elif odp == 'w': k_low = strzal_ai + 1
            
            if k_low > k_high:
                print("[BŁĄD] Sprzeczność w odpowiedziach!")
                return

        if not kolej_gracza: runda += 1
        kolej_gracza = not kolej_gracza

# --- Zarządzanie danymi ---

def wczytaj_istote(nick, klasa):
    sciezka = f"{nick}_data.json"
    if os.path.exists(sciezka):
        try:
            with open(sciezka, 'r', encoding='utf-8') as f:
                return klasa(nick, json.load(f))
        except:
            pass
    return klasa(nick)

# --- Menu Główne ---
def menu():
    print("======================================")
    print("   WITAJ W ZAAWANSOWANEJ GRZE LICZBOWEJ")
    print("======================================")
    
    nick = ""
    while not nick:
        nick = input("Podaj swój nick: ").strip()
    
    gracz = wczytaj_istote(nick, Gracz)
    komputer = wczytaj_istote("AI_Overlord", Komputer)
    
    while True:
        print(f"\n--- MENU GŁÓWNE ({gracz.nick}) ---")
        print("1. Tryb Single (Ty zgadujesz)")
        print("2. Tryb Reverse (AI zgaduje Twoją)")
        print("3. Tryb Mixed (Pojedynek z AI)")
        print("4. Statystyki i rekordy")
        print("0. Wyjście")
        
        wybor = pobierz_wybor("Wybór: ", ["1", "2", "3", "4", "0"])
        if wybor == "0": break
        
        if wybor in ["1", "2", "3"]:
            print("\nWybierz poziom trudności:")
            for k, v in POZIOMY.items():
                print(f"{k}. {v[0]} (0-{v[1]})")
            
            poz_wybor = pobierz_wybor("Poziom: ", list(POZIOMY.keys()))
            p_nazwa, p_max = POZIOMY[poz_wybor]
            
            if wybor == "1":
                tajna = random.randint(0, p_max)
                proby = 0
                print(f"\nZaczynamy! Zgadnij liczbę od 0 do {p_max}.")
                while True:
                    proby += 1
                    s = pobierz_int(f"Próba {proby}: ", 0, p_max)
                    if s == tajna:
                        print(f"Brawo! Odgadłeś w {proby} próbach.")
                        if gracz.aktualizuj_rekord(p_nazwa, proby):
                            print("GRATULACJE! To Twój nowy rekord!")
                        break
                    print("Za dużo!" if s > tajna else "Za mało!")
            
            elif wybor == "2":
                wynik = tryb_komputer_zgaduje(p_max)
                if wynik: komputer.aktualizuj_rekord(p_nazwa, wynik)
            
            elif wybor == "3":
                tryb_mieszany(gracz, komputer, p_nazwa, p_max)

        elif wybor == "4":
            print(f"\n=== STATYSTYKI: {gracz.nick} ===")
            for poziom, wynik in gracz.statystyki["rekordy"].items():
                print(f"- Rekord {poziom}: {wynik if wynik else 'Brak'}")
            print(f"- Wygrane Multi: {gracz.statystyki['multi_wygrane']}")
            print(f"- Przegrane Multi: {gracz.statystyki['multi_przegrane']}")
            
            print(f"\n=== STATYSTYKI AI (AI_Overlord) ===")
            print(f"- Wygrane Multi: {komputer.statystyki['multi_wygrane']}")
            print(f"- Przegrane Multi: {komputer.statystyki['multi_przegrane']}")

        gracz.zapisz_dane()
        komputer.zapisz_dane()

if __name__ == "__main__":
    try:
        menu()
    except KeyboardInterrupt:
        print("\n\nPrzerwano grę. Do zobaczenia!")