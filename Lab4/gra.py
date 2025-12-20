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
            "wszystkie_proby": 0,
            "czy_mistrz": False,
            "wygrane_turnieje": 0
        }
        self.wygrane_sesji = 0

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

def wybierz_zakres(kto):
    print(f"\n{kto}, ustal parametry rozgrywki:")
    for k, v in POZIOMY.items():
        info = f"({v[1]}-{v[2]})" if v[1] is not None else "(Własny)"
        print(f"{k}. {v[0]} {info}")
    wyb = input("Wybór (1-4): ").strip()
    if wyb == "4":
        s = pobierz_int("Podaj start zakresu: ")
        k = pobierz_int(f"Podaj koniec (większy niż {s}): ", s + 1)
        return s, k, "Własny"
    elif wyb in POZIOMY:
        return POZIOMY[wyb][1], POZIOMY[wyb][2], POZIOMY[wyb][0]
    return 0, 100, "Łatwy"

# --- Logika Przywilejów ---

def sprawdz_lidera(zespol):
    max_w = -1
    aktualny_lider = None
    for g in zespol:
        if g.wygrane_sesji > max_w:
            max_w = g.wygrane_sesji
            aktualny_lider = g
    return aktualny_lider

def przywilej_lidera(lider, tajna):
    print(f"-> [PRZYWILEJ LIDERA] {lider.nick}, podpowiedź: Liczba jest {'PARZYSTA' if tajna % 2 == 0 else 'NIEPARZYSTA'}.")

# --- System Turniejowy ---

def runda_bo(g1, g2, bo_n):
    print(f"\n{'#'*30}")
    print(f" POJEDYNEK: {g1.nick} vs {g2.nick}")
    print(f"{'#'*30}")
    
    # Wybór poziomu przed każdym meczem w turnieju
    p_min, p_max, p_nazwa = wybierz_zakres(f"Gracze {g1.nick} i {g2.nick}")
    
    pkt = {g1.nick: 0, g2.nick: 0}
    wymagane = (bo_n // 2) + 1
    
    while max(pkt.values()) < wymagane:
        tajna = random.randint(p_min, p_max)
        kolejka = [g1, g2]
        
        # Przywilej Mistrza: zawsze zaczyna pierwszy (przewaga tempa)
        if g2.statystyki["czy_mistrz"] and not g1.statystyki["czy_mistrz"]:
            kolejka.reverse()
        
        print(f"\nWynik starcia (do {wymagane} pkt): {pkt}")
        while True:
            for g in kolejka:
                s = pobierz_int(f"{g.nick} ({p_min}-{p_max}): ", p_min, p_max)
                if s == tajna:
                    pkt[g.nick] += 1
                    print(f"!!! {g.nick} trafia !!!")
                    break
                print("Za dużo!" if s > tajna else "Za mało!")
            else: continue
            break
            
    zwyciezca = g1 if pkt[g1.nick] > pkt[g2.nick] else g2
    print(f"\n>>> MECZ WYGRYWA: {zwyciezca.nick} <<<")
    return zwyciezca

def tryb_turniej(uczestnicy):
    print("\n=== INICJACJA TURNIEJU O TYTUŁ MISTRZA ===")
    
    # Restrykcyjny wybór BO
    while True:
        bo_n = pobierz_int("Format meczów (1=BO1, 3=BO3, 5=BO5): ")
        if bo_n in [1, 3, 5]: break
        print("Błąd! Dopuszczalne formaty to tylko 1, 3 lub 5.")

    # Mistrzowie tracą tytuł przed turniejem (muszą go obronić)
    for u in uczestnicy:
        if u.statystyki["czy_mistrz"]:
            print(f"[INFO] Mistrz {u.nick} staje do obrony tytułu.")
            u.statystyki["czy_mistrz"] = False

    random.shuffle(uczestnicy) # Losowanie drabinki

    while len(uczestnicy) > 1:
        print(f"\n--- NOWA RUNDA TURNIEJU (Pozostało: {len(uczestnicy)} graczy) ---")
        nastepna_runda = []
        for i in range(0, len(uczestnicy), 2):
            if i + 1 < len(uczestnicy):
                zwyciezca_meczu = runda_bo(uczestnicy[i], uczestnicy[i+1], bo_n)
                nastepna_runda.append(zwyciezca_meczu)
            else:
                print(f"[WOLNY LOS] {uczestnicy[i].nick} przechodzi dalej.")
                nastepna_runda.append(uczestnicy[i])
        uczestnicy = nastepna_runda
    
    zwyciezca_turnieju = uczestnicy[0]
    zwyciezca_turnieju.statystyki["czy_mistrz"] = True
    zwyciezca_turnieju.statystyki["wygrane_turnieje"] += 1
    print(f"\n🏆 OGŁOSZENIE: NOWYM MISTRZEM ZOSTAJE {zwyciezca_turnieju.nick}! 🏆")
    return zwyciezca_turnieju

# --- Menu Główne ---

def main():
    ai = wczytaj_istote("System_AI_Master")
    nick_glownego = input("Podaj swój nick: ").strip()
    p1 = wczytaj_istote(nick_glownego if nick_glownego else "Gracz1")

    while True:
        status_m = "[MISTRZ]" if p1.statystyki['czy_mistrz'] else ""
        print(f"\n{'='*40}\n MENU GŁÓWNE | Gracz: {p1.nick} {status_m}\n{'='*40}")
        print("1. Tryb Single (Ty zgadujesz)")
        print("2. Tryb Reverse (AI zgaduje Twoją)")
        print("3. Tryb Mixed (Pojedynek z AI)")
        print("4. Tryb Multiplayer (Rozgrywka z innymi)")
        print("5. TURNIEJ (O Tytuł Mistrza)")
        print("9. Statystyki i rekordy")
        print("0. Wyjście")
        
        wyb = input("\nWybór: ").strip()
        if wyb == "0": break

        if wyb in ["1", "2", "3"]:
            p_min, p_max, p_nazwa = wybierz_zakres(p1.nick)
            tajna = random.randint(p_min, p_max)
            
            if wyb == "1":
                proby = 0
                while True:
                    proby += 1
                    s = pobierz_int(f"Próba {proby}: ", p_min, p_max)
                    if s == tajna:
                        p1.aktualizuj_rekord(p_nazwa, proby)
                        p1.statystyki["wygrane"] += 1
                        print("Trafione!"); break
                    print("Mniej..." if s > tajna else "Więcej...")

            elif wyb == "2":
                print(f"Pomyśl liczbę od {p_min} do {p_max}.")
                l, h = p_min, p_max
                while l <= h:
                    strzal = (l + h) // 2
                    print(f"AI pyta: Czy to {strzal}?"); o = input("[t]ak, [m]niej, [w]ięcej: ").lower()
                    if o == 't': ai.statystyki["wygrane"] += 1; break
                    elif o == 'm': h = strzal - 1
                    elif o == 'w': l = strzal + 1

            elif wyb == "3":
                l, h, p = p_min, p_max, 0
                while True:
                    p += 1
                    s = pobierz_int(f"Twój strzał ({p}): ", p_min, p_max)
                    if s == tajna: p1.statystyki["wygrane"] += 1; print("Wygrałeś!"); break
                    ai_s = (l + h) // 2
                    print(f"Strzał AI ({p}): {ai_s}")
                    if ai_s == tajna: ai.statystyki["wygrane"] += 1; print("AI wygrało!"); break
                    if ai_s > tajna: h = ai_s - 1
                    else: l = ai_s + 1

        elif wyb == "4":
            ile = pobierz_int("Ilu dodatkowych graczy? ", 1)
            zespol = [p1] + [wczytaj_istote(input(f"Nick gracza {i+2}: ")) for i in range(ile)]
            p_min, p_max, p_nazwa = wybierz_zakres(p1.nick)
            while True:
                lider = sprawdz_lidera(zespol)
                tajna = random.randint(p_min, p_max)
                print(f"\n--- RUNDA (Aktualny Lider: {lider.nick if lider else 'Brak'}) ---")
                koniec = False
                while not koniec:
                    for g in zespol:
                        if g == lider: przywilej_lidera(g, tajna)
                        s = pobierz_int(f"{g.nick}: ", p_min, p_max)
                        if s == tajna:
                            g.statystyki["wygrane"] += 1; g.wygrane_sesji += 1; koniec = True
                            print(f"Wygrywa {g.nick}!"); break
                        print("Za dużo!" if s > tajna else "Za mało!")
                for g in zespol: g.zapisz_dane()
                if input("\nRewanż w tym składzie? (t/n): ").lower() != 't': break
                
                nowy_lider = sprawdz_lidera(zespol)
                if input(f"{nowy_lider.nick}, czy chcesz zmienić poziom trudności? (t/n): ").lower() == 't':
                    p_min, p_max, p_nazwa = wybierz_zakres(nowy_lider.nick)

        elif wyb == "5":
            ile = pobierz_int("Ilu uczestników turnieju? (min 2): ", 2)
            uczestnicy = [p1] + [wczytaj_istote(input(f"Nick gracza {i+2}: ")) for i in range(ile-1)]
            tryb_turniej(uczestnicy)
            for u in uczestnicy: u.zapisz_dane()

        elif wyb == "9":
            print(f"\n--- STATYSTYKI: {p1.nick} ---")
            print(f"Rekordy: {p1.statystyki['rekordy']}")
            print(f"Status Mistrza: {'TAK' if p1.statystyki['czy_mistrz'] else 'NIE'}")
            print(f"Wygrane turnieje: {p1.statystyki['wygrane_turnieje']}")
            print(f"Wszystkie wygrane: {p1.statystyki['wygrane']}")

        p1.zapisz_dane()
        ai.zapisz_dane()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nPrzerwano działanie programu. Dane zapisane.")