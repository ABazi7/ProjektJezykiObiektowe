from flask import Flask, render_template, request, redirect, session
from analysis import zrob_analize
import os
import sys

# ustawianie folderow zeby dzialalo w exe
if getattr(sys, 'frozen', False):
    folder = os.path.dirname(sys.executable)
    folder_tmpl = folder + "/templates"
    folder_stat = folder + "/static"
    app = Flask(__name__, template_folder=folder_tmpl, static_folder=folder_stat)
else:
    app = Flask(__name__)

app.secret_key = 'haslo123'

# uzytkownicy
login_admin = "admin"
haslo_admin = "admin"
login_student = "student"
haslo_student = "gus"

@app.route('/')
def index():
    return redirect('/login')

@app.route('/login', methods=['GET', 'POST'])
def logowanie():
    blad = None
    if request.method == 'POST':
        u = request.form['username']
        h = request.form['password']
        
        zalogowany = False
        if u == login_admin and h == haslo_admin:
            zalogowany = True
        if u == login_student and h == haslo_student:
            zalogowany = True
            
        if zalogowany:
            session['user'] = u
            return redirect('/dashboard')
        else:
            blad = "Zle haslo"
            
    return render_template('login.html', error=blad)

@app.route('/dashboard')
def panel():
    if 'user' not in session:
        return redirect('/login')
        
    # robimy analize
    df, logi, kor = zrob_analize()
    
    html_tabelka = ""
    
    if len(df) > 0:
        # formatowanie tabeli
        tabela = df[['Rok', 'Miesiac', 'Zatrudnienie', 'Wynagrodzenie', 'd_Zatrudnienie', 'd_Wynagrodzenie']]
        tabela.columns = ['Rok', 'Miesiac', 'Zatrudnienie', 'Placa', 'Zmiana Zatr.', 'Zmiana Placy']
        
        # zamiana na html
        html_tabelka = tabela.to_html(classes='table table-striped', index=False, float_format="%.2f")
    else:
        html_tabelka = "<h3 style='color:red'>Blad wczytywania!</h3>"
        for l in logi:
            html_tabelka += str(l) + "<br>"

    return render_template('dashboard.html', user=session['user'], table_html=html_tabelka, analysis=kor)

@app.route('/logout')
def wyloguj():
    session.pop('user', None)
    return redirect('/login')

if __name__ == '__main__':
    app.run(debug=True)