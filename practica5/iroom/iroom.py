#!/usr/bin/python
# -*- coding: utf-8 -*- 

from flask import Flask, url_for, session, render_template, Response, request, flash, redirect, abort, jsonify
from flaskext.mysql import MySQL
import json
import time


mysql = MySQL()

app = Flask(__name__)
app.config.from_object(__name__)
app.config.from_envvar('IROOM_SETTINGS', silent=True)
mysql.init_app(app)
last_value = [0,0,0,0,0]

def event_sensor():
    while True:        
        conn = mysql.connect()
        cursor = conn.cursor()
        cursor.execute ("select valor from sensors where nombre='temperature' order by time desc")
        temperatura = int(cursor.fetchone()[0])
        if temperatura != last_value[0]:
            sensor = {"tipo":"temperatura", "valor":temperatura}
            data_json = json.dumps(sensor)
            print (sensor)
            yield 'data: %s\n\n' % str(data_json)
            last_value[0] = temperatura
            #flash('Actualizado sensor de temperatura') 
        """PARTE 2: ARRIBA TIENE UN EJEMPLO DE ATUALIZACIÓN DEL SENSOR DE TEMPERATURA POR SSE CUANDO
        SE HA ACTUALIZADO EL VALOR EN LA BASE DE DATOS
        ESCRIBA LE CODIGO PARA EL RESTO DE SENSORES """

        cursor.execute ("select valor from sensors where nombre='humidity' order by time desc")
        humedad=int(cursor.fetchone()[0])
        if humedad!=last_value[1]:
            sensor={"tipo":"humedad", "valor":humedad}
            data_json=json.dumps(sensor)
            print(sensor)
            yield 'data: %s\n\n' % str(data_json)
            last_value[1]=humedad
            #flash('Actualizado sensor de humedad')

        cursor.execute ("select valor from sensors where nombre='light' order by time desc")
        luz=int(cursor.fetchone()[0])
        if luz!=last_value[2]:
            sensor={"tipo":"luz", "valor":luz}
            data_json=json.dumps(sensor)
            print(sensor)
            yield 'data: %s\n\n' % str(data_json)
            last_value[2]=luz
            #flash('Actualizado sensor de luz')

        cursor.execute ("select valor from sensors where nombre='sound' order by time desc")
        sonido=int(cursor.fetchone()[0])
        if sonido!=last_value[3]:
            sensor={"tipo":"sonido", "valor":sonido}
            data_json=json.dumps(sensor)
            print(sensor)
            yield 'data: %s\n\n' % str(data_json)
            last_value[3]=sonido
            #flash('Actualizado sensor de ruido')

        cursor.execute ("SELECT valor FROM sensors WHERE nombre='motion' ORDER BY TIME DESC")
        movimiento=int(cursor.fetchone()[0])
        if movimiento!=last_value[4]:
            sensor={"tipo":"movimiento", "valor":movimiento}
            data_json=json.dumps(sensor)
            print(sensor)
            yield 'data: %s\n\n' % str(data_json)
            last_value[4]=movimiento
            #flash('Actualizado sensor de movimiento')

        cursor.close()
        conn.close()
        time.sleep(1)

@app.route('/update_sensor')
def sse_request():    
    return Response(event_sensor(), mimetype='text/event-stream')

@app.route('/')
def main(): 
    return render_template('index.html')
        
@app.route('/sensors') 
def sensors():
    return render_template('sensors.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        if request.form['username'] != app.config['USERNAME']:
            error = 'Invalid username'
        elif request.form['password'] != app.config['PASSWORD']:
            error = 'Invalid password'
        else:
            session['logged_in'] = True
            flash('Has entrado en la sesion')
            return redirect(url_for('sensors'))
    return render_template('login.html', error=error)


@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    flash('Has salido de la sesion')
    return redirect(url_for('main'))


@app.route('/iluminacion')
def iluminacion():
    return render_template('iluminacion.html')
    

@app.route('/setcolor', methods=['GET'])
def setcolor():
    color=request.args.get('color')
    red=int(color[1:3], 16)
    green=int(color[3:5], 16)
    blue=int(color[5:], 16)
    conn=mysql.connect()
    cursor=conn.cursor()
    cursor.execute("INSERT INTO sensors(nombre, valor) VALUES (%s, %s)",('red', red))
    cursor.execute("INSERT INTO sensors(nombre, valor) VALUES (%s, %s)",('green', green))
    cursor.execute("INSERT INTO sensors(nombre, valor) VALUES (%s, %s)",('blue', blue))
    conn.commit()
    cursor.close()
    conn.close()
    print({'color':color, 'rojo':red, 'verde':green, 'azul':blue})
    return jsonify(color=color, red=red, green=green, blue=blue)


@app.route('/URL/<codigo>')
def url(codigo):
    if not session.get('logged_in'):
        flash('Debes iniciar sesión para usar el recortador de URLs')
        return redirect(url_for('login'))
    conn=mysql.connect()
    cursor=conn.cursor()
    cursor.execute("SELECT url FROM urls WHERE codigo = %s", (codigo,))
    fila=cursor.fetchone()
    cursor.close()
    conn.close()
    if fila is None:
        return redirect(url_for('main'))
    return redirect(fila[0], code=302)

if __name__=='__main__':
    with app.test_request_context():
        app.debug = True
        app.run(host ='0.0.0.0')
        
