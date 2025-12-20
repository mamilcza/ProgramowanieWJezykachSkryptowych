import random
import json
import os

# --- Konfiguracja Poziomów ---
POZIOMY = {
    "1": ("Łatwy", 0, 100),
    "2": ("Normalny", 0, 10000),
    "3": ("Trudny", 0, 1000000),
    "4": ("Własny", None, None)
}

class Istota:
    def __init__(self, nick, dane=None):
        self.nick = nick
        self.statystyki = dane if dane else {
            "rekordy": {},
            "wygrane": 0,
            "przegrane": 0,
            "wszystkie_proby": 0
        }

    def aktualizuj_rekord(self, poziom_nazwa, proby):
        obecny = self.statystyki["rekordy"].get(poziom_nazwa)
        if obecny is None or proby < obecny:
            self.statystyki["rekordy"][poziom_nazwa] = proby
            return True
        return False

    def zapisz_dane(self):
        try:
            with open(f"{self.nick}_data.json", 'w', encoding='utf-8') as f:
                json.dump(self.statystyki, f, indent=4)
        except Exception as e:
            print(f"[BŁĄD ZAPISU {self.nick}]: {e}")

# --- Zarządzanie Danymi ---

def wczytaj_istote(nick):
    sciezka = f"{nick}_data.json"
    if os.path.exists(sciezka):
        try:
            with open(sciezka, 'r', encoding='utf-8') as f:
                return Istota(nick, json.load(f))
        except: pass
    return Istota(nick)

def pobierz_int(komunikat, min_v=None, max_v=None):
    while True:
        try:
            v = int(input(komunikat))
            if (min_v is not None and v < min_v) or (max_v is not None and v > max_v):
                print(f"Błąd: Podaj liczbę od {min_v} do {max_v}")
                continue
            return v
        except ValueError:
            print("Błąd: To nie jest poprawna liczba.")

def wybierz_zakres(nick_osoby_wybierajacej):
    print(f"\n{nick_osoby_wybierajacej}, ustal parametry poziomu trudności:")
    for k, v in POZIOMY.items():
        info = f"({v[1]}-{v[2]})" if v[1] is not None else "(Definiowany przez Ciebie)"
        print(f"{k}. {v[0]} {info}")
    
    wyb = input("Wybór (1-4): ").strip()
    if wyb == "4":
        start = pobierz_int("Podaj wartość startową: ")
        koniec = pobierz_int(f"Podaj wartość końcową (większą niż {start}): ", start + 1)
        return start, koniec, "Własny"
    elif wyb in POZIOMY:
        return POZIOMY[wyb][1], POZIOMY[wyb][2], POZIOMY[wyb][0]
    return 0, 100, "Łatwy"

# --- Logika Rozgrywki ---

def tryb_multiplayer(zespol, p_min, p_max, p_nazwa):
    tajna = random.randint(p_min, p_max)
    print(f"\n>>> MULTIPLAYER: {p_nazwa} ({p_min} - {p_max}) <<<")
    proby = 0
    while True:
        proby += 1
        for gracz in zespol:
            print(f"\nKolej gracza: {gracz.nick} (Próba nr {proby})")
            strzal = pobierz_int(f"Podaj liczbę: ", p_min, p_max)
            gracz.statystyki["wszystkie_proby"] += 1
            
            if strzal == tajna:
                print(f"\n*** {gracz.nick} WYGRYWA! ***")
                gracz.statystyki["wygrane"] += 1
                gracz.aktualizuj_rekord(p_nazwa, proby)
                for g in zespol:
                    if g != gracz: g.statystyki["przegrane"] += 1
                return gracz # Zwraca zwycięzcę do zmiany poziomu
            
            print("ZA DUŻO!" if strzal > tajna else "ZA MAŁO!")

# --- Menu Główne ---

def main():
    ai_program = wczytaj_istote("System_AI_Master")
    nick_p1 = input("Podaj swój nick: ").strip()
    p1 = wczytaj_istote(nick_p1 if nick_p1 else "Gracz1")

    while True:
        print(f"\n{'='*40}")
        print(f" MENU GŁÓWNE | Zalogowany: {p1.nick}")
        print(f"{'='*40}")
        print("1. Tryb Single (Ty zgadujesz)")
        print("2. Tryb Reverse (AI zgaduje Twoją)")
        print("3. Tryb Mixed (Pojedynek z AI)")
        print("4. Tryb Multiplayer (Rozgrywka z innymi)")
        print("9. Statystyki i rekordy")
        print("0. Wyjście")
        
        wybor = input("\nWybór: ").strip()

        if wybor == "0":
            break

        # Tryby 1, 2, 3 - Rywalizacja z AI
        if wybor in ["1", "2", "3"]:
            p_min, p_max, p_nazwa = wybierz_zakres(p1.nick)
            
            if wybor == "1":
                tajna = random.randint(p_min, p_max)
                proby = 0
                while True:
                    proby += 1
                    s = pobierz_int(f"Próba {proby}: ", p_min, p_max)
                    if s == tajna:
                        print("Trafione!")
                        p1.aktualizuj_rekord(p_nazwa, proby)
                        p1.statystyki["wygrane"] += 1
                        break
                    print("Mniej..." if s > tajna else "Więcej...")

            elif wybor == "2":
                print(f"Pomyśl liczbę od {p_min} do {p_max}.")
                low, high, p = p_min, p_max, 0
                while low <= high:
                    p += 1
                    strzal = (low + high) // 2
                    print(f"AI pyta: Czy to {strzal}?")
                    odp = input("[t]ak, [m]niej, [w]ięcej: ").lower()
                    if odp == 't':
                        print("AI zgadło!"); ai_program.statystyki["wygrane"] += 1
                        break
                    elif odp == 'm': high = strzal - 1
                    elif odp == 'w': low = strzal + 1
            
            elif wybor == "3":
                # Uproszczony Mixed: naprzemienne strzały AI i Gracza
                tajna = random.randint(p_min, p_max)
                low, high, p = p_min, p_max, 0
                while True:
                    p += 1
                    # Kolej Gracza
                    s = pobierz_int(f"Twoja próba ({p}): ", p_min, p_max)
                    if s == tajna:
                        print("Wygrałeś z AI!"); p1.statystyki["wygrane"] += 1
                        break
                    # Kolej AI
                    strzal_ai = (low + high) // 2
                    print(f"Próba AI ({p}): {strzal_ai}")
                    if strzal_ai == tajna:
                        print("AI było szybsze!"); ai_program.statystyki["wygrane"] += 1
                        break
                    if strzal_ai > tajna: high = strzal_ai - 1
                    else: low = strzal_ai + 1

        # Tryb 4 - Multiplayer z ludźmi
        elif wybor == "4":
            ile = pobierz_int("Ilu dodatkowych graczy bierze udział? ", 1)
            zespol = [p1]
            for i in range(ile):
                n = input(f"Podaj nick gracza {i+2}: ").strip()
                zespol.append(wczytaj_istote(n if n else f"Gracz_{i+2}"))
            
            # Start pierwszej rundy
            p_min, p_max, p_nazwa = wybierz_zakres(p1.nick)
            
            while True:
                zwyciezca = tryb_multiplayer(zespol, p_min, p_max, p_nazwa)
                
                # Zapisujemy wszystkich po rundzie
                for g in zespol: g.zapisz_dane()
                
                if input("\nCzy chcecie rewanż w tym samym składzie? (t/n): ").lower() != 't':
                    break
                
                # Zwycięzca zmienia poziom trudności przed kolejną rozgrywką
                if input(f"{zwyciezca.nick}, czy chcesz zmienić zakres? (t/n): ").lower() == 't':
                    p_min, p_max, p_nazwa = wybierz_zakres(zwyciezca.nick)

        elif wybor == "9":
            print(f"\n--- STATYSTYKI: {p1.nick} ---")
            print(f"Ogólne wygrane: {p1.statystyki['wygrane']}")
            print(f"Rekordy (ilość prób): {p1.statystyki['rekordy']}")

        # Synchronizacja profilu głównego i systemowego po wyjściu z każdego modułu
        p1.zapisz_dane()
        ai_program.zapisz_dane()

    print("\n[ZAPISANO] Do zobaczenia!")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nPrzerwano grę (Ctrl+C). Do zobaczenia!")