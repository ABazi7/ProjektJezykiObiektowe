import pandas as pd
import matplotlib
# ustawienie zeby dzialalo bez okienek
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import os
import sys

# ustawienie stylu zeby bylo ladniej
sns.set_style("whitegrid")

# funkcja do wszystkiego
def zrob_analize():
    logi = []
    wynik = pd.DataFrame()
    korelacja = {}
    
    try:
        # sciezka do pliku
        try:
            if getattr(sys, 'frozen', False):
                sciezka = os.path.dirname(sys.executable)
            else:
                sciezka = os.path.dirname(os.path.abspath(__file__))
            os.chdir(sciezka)
        except:
            pass
            
        plik = "dane.xlsx"
        
        logi.append("Szukam pliku tutaj: " + os.getcwd() + "\\" + plik)

        if not os.path.exists(plik):
             logi.append("Brak pliku!")
             return pd.DataFrame(), logi, None
             
        # wczytywanie excela
        import openpyxl
        xls = pd.ExcelFile(plik, engine='openpyxl')
        
        # szukam arkuszy
        arkusze = xls.sheet_names
        arkusz1 = ""
        arkusz2 = ""
        
        for a in arkusze:
            if "Wykres 1" in a:
                arkusz1 = a
            if "Wykres 2" in a:
                arkusz2 = a
                
        if arkusz1 == "" or arkusz2 == "":
             logi.append("Nie ma arkuszy Wykres 1 lub Wykres 2")
             return pd.DataFrame(), logi, None

        # wczytuje dane
        df1_raw = pd.read_excel(plik, sheet_name=arkusz1, header=None, engine='openpyxl')
        df2_raw = pd.read_excel(plik, sheet_name=arkusz2, header=None, engine='openpyxl')

        # filtruj od roku 202x
        start1 = 0
        for i in range(len(df1_raw)):
            val = str(df1_raw.iloc[i, 0])
            if "202" in val and len(val) >= 4:
                start1 = i
                break
                
        start2 = 0
        for i in range(len(df2_raw)):
            val = str(df2_raw.iloc[i, 0])
            if "202" in val and len(val) >= 4:
                start2 = i
                break

        # wytnij dane
        dane1 = df1_raw.iloc[start1:, :3].copy()
        dane1.columns = ['Rok', 'Miesiac', 'Zatrudnienie']
        
        dane2 = df2_raw.iloc[start2:, :3].copy()
        dane2.columns = ['Rok', 'Miesiac', 'Wynagrodzenie']

        # uzupelnij puste lata
        dane1['Rok'] = dane1['Rok'].ffill()
        dane2['Rok'] = dane2['Rok'].ffill()

        # czyszczenie liczby bo sa spacje i przecinki
        lista_zatr = []
        for x in dane1['Zatrudnienie']:
            s = str(x).strip().replace(" ", "").replace("\xa0", "").replace(",", ".")
            try:
                lista_zatr.append(float(s))
            except:
                lista_zatr.append(None)
        dane1['Zatrudnienie'] = lista_zatr

        lista_wyn = []
        for x in dane2['Wynagrodzenie']:
            s = str(x).strip().replace(" ", "").replace("\xa0", "").replace(",", ".")
            try:
                lista_wyn.append(float(s))
            except:
                lista_wyn.append(None)
        dane2['Wynagrodzenie'] = lista_wyn

        # laczenie i usuwanie pustych
        razem = pd.merge(dane1, dane2, on=['Rok', 'Miesiac'])
        razem = razem.dropna()
        
        # data do wykresu
        daty = []
        for index, row in razem.iterrows():
            r = int(row['Rok'])
            m = row['Miesiac']
            # zamiana miesiaca na liczbe zeby sie data zrobila
            try:
                m_int = int(float(str(m).replace(',', '.')))
            except:
                m_int = 1
            daty.append(pd.to_datetime(str(r) + "-" + str(m_int) + "-01"))
            
        razem['Data'] = daty
        razem = razem.sort_values('Data')

        # roznice (zmiana miesiac do miesiaca)
        razem['d_Zatrudnienie'] = razem['Zatrudnienie'].diff()
        razem['d_Wynagrodzenie'] = razem['Wynagrodzenie'].diff()
        razem = razem.dropna()

        # folder na obrazki
        folder_static = "static"
        if not os.path.exists(folder_static):
            os.mkdir(folder_static)
            
        # WYKRES 1 (Trendy) - Dwie osie Y
        fig, ax1 = plt.subplots(figsize=(10, 6))
        
        # Lewa os (niebieska)
        kolor1 = 'tab:blue'
        ax1.set_ylabel('Zatrudnienie (tys.)', color=kolor1, fontweight='bold')
        ax1.plot(razem['Data'], razem['Zatrudnienie'], color=kolor1, linewidth=3, label='Zatrudnienie')
        ax1.tick_params(axis='y', labelcolor=kolor1)
        
        # Prawa os (zielona) - robimy blizniaka
        ax2 = ax1.twinx()
        kolor2 = 'tab:green'
        ax2.set_ylabel('Placa (PLN)', color=kolor2, fontweight='bold')
        # linia przerywana (linestyle=--)
        ax2.plot(razem['Data'], razem['Wynagrodzenie'], color=kolor2, linewidth=3, linestyle='--', label='Placa')
        ax2.tick_params(axis='y', labelcolor=kolor2)
        
        plt.title('Trendy: Zatrudnienie vs Place')
        plt.tight_layout()
        plt.savefig(folder_static + "/plot_absolute.png")
        plt.close()
        
        # WYKRES 2 (Zmiany) - Slupki i linia na dwoch osiach
        fig, ax1 = plt.subplots(figsize=(10, 6))
        
        # Lewa os - Slupki zmian zatrudnienia
        kolor_slupkow = 'tab:red'
        ax1.set_ylabel('Zmiana Zatrudnienia (tys.)', color=kolor_slupkow, fontweight='bold')
        
        # kolory slupkow w petli
        kolory_ladne = []
        for x in razem['d_Zatrudnienie']:
            if x < 0:
                kolory_ladne.append('#ff9999') # spadek
            else:
                kolory_ladne.append('#9999ff') # wzrost
        
        # formatowanie slupkow
        ax1.bar(razem['Data'], razem['d_Zatrudnienie'], color=kolory_ladne, width=20, alpha=0.7)
        ax1.tick_params(axis='y', labelcolor=kolor_slupkow)
        # linia pozioma na zero
        ax1.axhline(0, color='black', linewidth=0.8)

        # Prawa os - Linia zmian placy (fioletowa)
        ax2 = ax1.twinx()
        kolor_linii = 'tab:purple'
        ax2.set_ylabel('Zmiana Placy (PLN)', color=kolor_linii, fontweight='bold')
        # dodaj kropki na linii (marker='o')
        ax2.plot(razem['Data'], razem['d_Wynagrodzenie'], color=kolor_linii, marker='o', linewidth=2)
        ax2.tick_params(axis='y', labelcolor=kolor_linii)
        
        plt.title('Dynamika zmian (m/m)')
        plt.tight_layout()
        plt.savefig(folder_static + "/plot_diff.png")
        plt.close()

        # korelacja
        kor = razem['d_Zatrudnienie'].corr(razem['d_Wynagrodzenie'])
        korelacja['correlation'] = round(kor, 3)
        
        logi.append("Udalo sie zrobic wykresy")
        return razem, logi, korelacja

    except Exception as e:
        # logi
        import traceback
        trace = traceback.format_exc()
        logi.append("BLAD KRYTYCZNY: " + str(e))
        logi.append(trace)
        return pd.DataFrame(), logi, None