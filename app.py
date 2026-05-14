from flask import Flask
from flask import render_template
from flask import request
from flask import redirect
from flask import url_for
from flask import session
from flask import send_file

import sqlite3
import pandas as pd
import joblib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

app = Flask(__name__)
app.secret_key = 'secret123'

model = joblib.load('iris_model.pkl')

flower_names = [
    'Iris Setosa',
    'Iris Versicolor',
    'Iris Virginica'
]
@app.route('/', methods=['GET', 'POST'])
def login():

    error = ''

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('history.db')
        cursor = conn.cursor()

        cursor.execute(
            'SELECT * FROM users WHERE username=? AND password=?',
            (username, password)
        )

        user = cursor.fetchone()

        conn.close()

        if user:
            session['user'] = username
            return redirect('/predict')
        else:
            error = 'Sai tài khoản hoặc mật khẩu'

    return render_template('login.html', error=error)
@app.route('/logout')
def logout():

    session.pop('user', None)

    return redirect('/')
@app.route('/predict', methods=['GET', 'POST'])
def predict():

    if 'user' not in session:
        return redirect('/')

    result = ''

    if request.method == 'POST':

        sepal_length = float(request.form['sepal_length'])
        sepal_width = float(request.form['sepal_width'])
        petal_length = float(request.form['petal_length'])
        petal_width = float(request.form['petal_width'])

        features = [[
            sepal_length,
            sepal_width,
            petal_length,
            petal_width
        ]]
        prediction = model.predict(features)[0]

        result = flower_names[prediction]

        conn = sqlite3.connect('history.db')
        cursor = conn.cursor()

        cursor.execute('''
        INSERT INTO predictions(
            sepal_length,
            sepal_width,
            petal_length,
            petal_width,
            result
        )
        VALUES(?,?,?,?,?)
        ''', (
            sepal_length,
            sepal_width,
            petal_length,
            petal_width,
            result
        ))
        conn.commit()
        conn.close()

    return render_template('index.html', result=result)
@app.route('/history')
def history():

    if 'user' not in session:
        return redirect('/')

    keyword = request.args.get('keyword', '')

    conn = sqlite3.connect('history.db')
    cursor = conn.cursor()

    if keyword:
        cursor.execute('''
        SELECT * FROM predictions
        WHERE result LIKE ?
        ORDER BY id DESC
        ''', ('%' + keyword + '%',))
    else:
        cursor.execute('''
        SELECT * FROM predictions
        ORDER BY id DESC
        ''')

    data = cursor.fetchall()

    conn.close()
    return render_template(
        'history.html',
        data=data
    )

@app.route('/delete/<int:id>')
def delete(id):

    conn = sqlite3.connect('history.db')
    cursor = conn.cursor()

    cursor.execute(
        'DELETE FROM predictions WHERE id=?',
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/history')
@app.route('/export')
def export_excel():

    conn = sqlite3.connect('history.db')

    df = pd.read_sql_query(
        'SELECT * FROM predictions',
        conn
    )

    conn.close()

    file_name = 'prediction_history.xlsx'

    df.to_excel(file_name, index=False)

    return send_file(
        file_name,
        as_attachment=True
    )
@app.route('/chart')
def chart():

    conn = sqlite3.connect('history.db')
    cursor = conn.cursor()

    cursor.execute('''
    SELECT result, COUNT(*)
    FROM predictions
    GROUP BY result
    ''')

    data = cursor.fetchall()

    conn.close()

    labels = [x[0] for x in data]
    values = [x[1] for x in data]

    plt.figure(figsize=(6,5))
    plt.bar(labels, values)
    plt.title('Prediction Statistics')
    plt.xlabel('Flower Type')
    plt.ylabel('Count')

    plt.savefig('static/chart.png')
    return render_template('chart.html')

if __name__ == '__main__':
    app.run(debug=True)