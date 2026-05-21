from flask import Flask,request, render_template, redirect,session,flash
import sqlite3

app= Flask(__name__)
app.secret_key = "secret123"

conn= sqlite3.connect("users.db")
cursor= conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS voters (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    has_voted INTEGER DEFAULT 0
        )
""") 

cursor.execute("""
CREATE TABLE IF NOT EXISTS candidates ( 
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name NEXT NOT NULL UNIQUE,
    votes INTEGER DEFAULT 0         
 )
""")

cursor.execute("SELECT COUNT(*) FROM candidates")
count = cursor.fetchone()[0]

if count == 0:
    cursor.execute("INSERT INTO candidates(name) VALUES ('Candidate A')")
    cursor.execute("INSERT INTO candidates(name) VALUES ('Candidate B')")
    cursor.execute("INSERT INTO candidates(name) VALUES ('Candidate C')")
    cursor.execute("INSERT INTO candidates(name) VALUES ('Candidate D')")
    cursor.execute("INSERT INTO candidates(name) VALUES ('Candidate E')")

conn.commit()
conn.close()  

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/register",methods=["GET","POST"])
def register():
    if request.method=="POST":
        username = request.form.get("username")
        password = request.form.get("password")
       
        conn= sqlite3.connect("users.db")
        cursor= conn.cursor()

        try:
            cursor.execute("INSERT INTO voters (username,password) VALUES(?,?)",(username,password))
            conn.commit()
        except:
            flash("Voter already exists!")
            return redirect("/register")
        conn.close()
        flash("Voter registered successfully!","success")
        return redirect("/login")
    return render_template("register.html")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method=="POST":
        username=request.form.get("username")
        password=request.form.get("password")
        if not username or not password:
            return "Please enter both username and password."
        conn = sqlite3.connect("users.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM voters WHERE username=? AND password=?", (username,password))
        user = cursor.fetchone()
        conn.close()
        if user:
            session['username'] = username
            flash("Login Successful!")
            return redirect("/vote")
        else:
            flash("Invalid Credentials! Try Again.","error")
            return redirect("/login")
        
    return render_template("login.html")

@app.route("/vote",methods=["GET","POST"])
def vote():
    if 'username' not in session:
        return redirect("/login")
    if request.method == "POST":
        candidate_id = int(request.form.get("candidate"))
        conn = sqlite3.connect("users.db")
        cursor = conn.cursor()
        
        cursor.execute("SELECT has_voted FROM voters WHERE username=?",
        (session['username'],))
        status = cursor.fetchone()

        if status[0] == 1:
            conn.close()
            return "You have already voted!"
        
        cursor.execute("UPDATE candidates SET votes = votes + 1 WHERE id=?",
            (candidate_id,))
        cursor.execute("UPDATE voters SET has_voted =1 WHERE username=?",
            (session['username'],))
        
        conn.commit()
        conn.close()
        return redirect("/thankyou")
    
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM candidates")
    candidates = cursor.fetchall()
    conn.close()

    return render_template("vote.html",candidates=candidates)

        
@app.route("/thankyou")
def thankyou():
    return render_template("thankyou.html")

@app.route("/result")
def result():
    if "admin" not in session:
        flash("You are not authorized to view results!")
        return redirect("/login")
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute("SELECT name, votes FROM candidates")
    results= cursor.fetchall()
    conn.close()
    return render_template("result.html",results=results)

@app.route("/reset")
def reset():
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute("UPDATE candidates SET votes = 0")
    cursor.execute("DELETE FROM voters")
    conn.commit()
    conn.close()

    return redirect("/result")

@app.route("/logout")
def logout():
    session.pop('username',None)
    return redirect("/login")

@app.route("/admin_login", methods=["GET","POST"])
def admin_login():
    if request.method == "POST":
        username= request.form['username']
        password= request.form['password']
        if username == "admin" and password == "admin123":
           session['admin'] = username 
           return redirect("/admin_dashboard")
        else:
            flash("Invalid admin credentials!")
            return redirect("/admin_login")
    return render_template("admin_login.html")

@app.route("/admin_dashboard")
def admin_dashboard():
    if 'admin' not in session:
     return redirect("/admin_login")
    
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM candidates")
    candidates = cursor.fetchall()
    conn.close()
    return render_template("admin_dashboard.html",candidates=candidates)

@app.route("/add_candidate",methods=["POST"])
def add_candidate():
    if 'admin' not in session:
        return redirect("/admin_login")
    
    name = request.form['name']

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO candidates(name, votes) VALUES (?,?)", (name,0))
    conn.commit()
    conn.close()

    flash("Candidate added successfully!")
    return redirect("/admin_dashboard")

@app.route("/delete_candidate/<int:id>")
def delete_candidate(id):
   if 'admin' not in session:
       return redirect("/admin_login")
   
   conn = sqlite3.connect("users.db")
   cursor= conn.cursor()
   cursor.execute("DELETE FROM candidates WHERE id=?", (id,))
   conn.commit()
   conn.close()

   flash("Candidate deleted successfully")
   return redirect("/admin_dashboard")

@app.route("/admin_logout")
def admin_logout():
    session.pop('admin', None)
    return redirect("/admin_login")


if __name__=="__main__":
    app.run(debug=True)

