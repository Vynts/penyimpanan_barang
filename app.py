import os
from flask import Flask, render_template, request, redirect, url_for
import mysql.connector
from werkzeug.utils import secure_filename

def koneksi():
    return mysql.connector.connect(
        host = 'localhost',
        user = 'root',
        password = '',
        database = 'python_barang'
)

folder_path = '/home/erza/belajar_python/crud_barang/static/images'

conn = koneksi()
cursor = conn.cursor()
app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = folder_path

@app.route("/")
def index():
    return render_template("beranda.html")

@app.route("/inputdata")
def inputdata():
    return render_template("inputdata.html")

@app.route("/inputform", methods=["GET","POST"])
def inputform():
    if request.method == "POST":
        namabarang = request.form["namabarang"]
        deskripsi = request.form["deskripsi"]
        fotobarang = request.files["fotobarang"]
        harga = request.form["harga"]
        diskon = request.form["diskon"]
        quantity = request.form["quantity"]

        if fotobarang:
            filename = secure_filename(fotobarang.filename)
            file_save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            fotobarang.save(file_save_path)
        
        conn = koneksi()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO tbl_barang (namabarang, deskripsi, fotobarang, harga, diskon, quantity) VALUES (%s, %s, %s, %s, %s, %s)",
                (namabarang, deskripsi, filename, harga, diskon, quantity)
            )
            conn.commit()
            return redirect(url_for("tampildata"))
        except:
            return redirect(url_for("inputdata"))
        finally:
            cursor.close()
            conn.close()

@app.route("/tampildata")
def tampildata():
    
    conn = koneksi()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM tbl_barang")
    data = cursor.fetchall()
    cursor.close()
    conn.close()

    return render_template("tampildata.html", data=data)

@app.route("/hapusdata/<int:id>", methods=["GET","POST"])
def hapusdata(id):
    conn = koneksi()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM tbl_barang WHERE idbarang=%s", (id,))
    data = cursor.fetchone()

    if data:
        cursor.execute("DELETE FROM tbl_barang WHERE idbarang=%s", (id,))
        conn.commit()
        cursor.close()
        conn.close()

    return redirect(url_for("tampildata"))


@app.route("/editdata/<int:id>", methods=["GET","POST"])
def editdata(id):
    conn = koneksi()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM tbl_barang WHERE idbarang=%s", (id,))
    data = cursor.fetchone()    
    cursor.close()
    conn.close()
    return render_template("editdata.html", data=data)


@app.route("/updatedata", methods=["GET", "POST"])
def updatedata():
    conn = koneksi()
    cursor = conn.cursor()

    if request.method == "POST":
        namabarang = request.form["namabarang"]
        deskripsi = request.form["deskripsi"]
        fotobarang = request.form["fotobarang"]
        harga = request.form["harga"]
        diskon = request.form["diskon"]
        quantity = request.form["quantity"]
        
        try:
            cursor.execute("UPDATE tbl_barang SET namabarang=%s, deskripsi=%s, fotobarang=%s, harga=%s, diskon=%s, quantity=%s WHERE idbarang", (namabarang, deskripsi, fotobarang, harga, diskon, quantity))
            conn.commit()
            print("database berhasil")
        except:
            print("database gagal dimasukan")
        finally:
            cursor.close()
            conn.close()

    return redirect(url_for("tampildata"))

if __name__ == "__main__":
    app.run(debug=True)