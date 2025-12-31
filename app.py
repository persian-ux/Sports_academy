from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector

app = Flask(__name__)
app.secret_key = "change_this_secret_key"

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="persianbhatti",
    database="sports_academy_db"
)

@app.route('/')
def home():
    cursor = db.cursor()
    cursor.execute("SELECT COUNT(*) FROM players")
    players_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM coaches")
    coaches_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM sessions")
    sessions_count = cursor.fetchone()[0]

    cursor.execute("SELECT match_date, opponent, location FROM matches ORDER BY match_date DESC LIMIT 5")
    recent_matches = cursor.fetchall()

    cursor.execute("SELECT player_id, amount FROM fees WHERE status = 'Unpaid' ORDER BY payment_date DESC LIMIT 5")
    pending_fees = cursor.fetchall()

    cursor.close()

    counts = {
        'players': players_count,
        'coaches': coaches_count,
        'sessions': sessions_count,
    }

    return render_template('dashboard.html', counts=counts, recent_matches=recent_matches, pending_fees=pending_fees)

@app.route('/players')
def players():
    cursor = db.cursor()
    cursor.execute("SELECT player_id, name, age, gender, contact, join_date FROM players ORDER BY player_id")
    data = cursor.fetchall()
    cursor.close()
    return render_template("players.html", players=data)


@app.route('/coaches', methods=['GET'])
def coaches():
    cursor = db.cursor()
    cursor.execute("SELECT coach_id, name, specialization, contact FROM coaches ORDER BY coach_id")
    data = cursor.fetchall()
    cursor.close()
    return render_template('coaches.html', coaches=data)


@app.route('/coaches/add', methods=['POST'])
def add_coach():
    name = request.form.get('name')
    specialization = request.form.get('specialization')
    contact = request.form.get('contact')

    cursor = db.cursor()
    cursor.execute(
        "INSERT INTO coaches (name, specialization, contact) VALUES (%s, %s, %s)",
        (name, specialization, contact)
    )
    db.commit()
    cursor.close()

    flash('Coach added successfully!')
    return redirect(url_for('coaches'))

@app.route('/add_player', methods=['GET', 'POST'])
def add_player():
    if request.method == 'POST':
        name = request.form.get('name')
        age = request.form.get('age')
        gender = request.form.get('gender')
        contact = request.form.get('contact')

        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO players (name, age, gender, contact, join_date) VALUES (%s, %s, %s, %s, CURDATE())",
            (name, age, gender, contact)
        )
        db.commit()
        cursor.close()
        flash("Player added successfully!")

        return redirect(url_for('players'))

    return render_template('add_player.html')


@app.route('/sessions', methods=['GET'])
def sessions():
    cursor = db.cursor()
    cursor.execute("SELECT s.session_id, s.session_name, s.session_date, c.name FROM sessions s LEFT JOIN coaches c ON s.coach_id = c.coach_id ORDER BY s.session_date DESC")
    sessions_data = cursor.fetchall()

    cursor.execute("SELECT coach_id, name FROM coaches ORDER BY name")
    coaches = cursor.fetchall()
    cursor.close()

    return render_template('sessions.html', sessions=sessions_data, coaches=coaches)


@app.route('/sessions/add', methods=['POST'])
def add_session():
    session_name = request.form.get('session_name')
    session_date = request.form.get('session_date')
    coach_id = request.form.get('coach_id')

    cursor = db.cursor()
    cursor.execute(
        "INSERT INTO sessions (session_name, session_date, coach_id) VALUES (%s, %s, %s)",
        (session_name, session_date, coach_id)
    )
    db.commit()
    cursor.close()

    flash('Session added successfully!')
    return redirect(url_for('sessions'))


@app.route('/matches', methods=['GET'])
def matches():
    cursor = db.cursor()
    cursor.execute("SELECT match_id, match_date, opponent, location FROM matches ORDER BY match_date DESC")
    matches_data = cursor.fetchall()
    cursor.close()
    return render_template('matches.html', matches=matches_data)


@app.route('/matches/add', methods=['POST'])
def add_match():
    match_date = request.form.get('match_date')
    opponent = request.form.get('opponent')
    location = request.form.get('location')

    cursor = db.cursor()
    cursor.execute(
        "INSERT INTO matches (match_date, opponent, location) VALUES (%s, %s, %s)",
        (match_date, opponent, location)
    )
    db.commit()
    cursor.close()

    flash('Match added successfully!')
    return redirect(url_for('matches'))


@app.route('/fees', methods=['GET'])
def fees():
    cursor = db.cursor()
    cursor.execute("SELECT player_id, name FROM players ORDER BY name")
    players = cursor.fetchall()

    cursor.execute("SELECT f.fee_id, p.name, f.amount, f.payment_date, f.status FROM fees f JOIN players p ON f.player_id = p.player_id ORDER BY f.payment_date DESC")
    fees_data = cursor.fetchall()
    cursor.close()

    return render_template('fees.html', players=players, fees=fees_data)


@app.route('/fees/add', methods=['POST'])
def add_fee():
    player_id = request.form.get('player_id')
    amount = request.form.get('amount')
    payment_date = request.form.get('payment_date')
    status = request.form.get('status')

    cursor = db.cursor()
    cursor.execute(
        "INSERT INTO fees (player_id, amount, payment_date, status) VALUES (%s, %s, %s, %s)",
        (player_id, amount, payment_date, status)
    )
    db.commit()
    cursor.close()

    flash('Fee record added successfully!')
    return redirect(url_for('fees'))


@app.route('/attendance', methods=['GET'])
def attendance():
    cursor = db.cursor()
    cursor.execute("SELECT player_id, name FROM players ORDER BY name")
    players = cursor.fetchall()

    cursor.execute("SELECT session_id, session_name, session_date FROM sessions ORDER BY session_date DESC")
    sessions_data = cursor.fetchall()

    cursor.execute(
        "SELECT a.attendance_id, p.name, s.session_name, a.status FROM attendance a "
        "JOIN players p ON a.player_id = p.player_id "
        "JOIN sessions s ON a.session_id = s.session_id "
        "ORDER BY a.attendance_id DESC LIMIT 50"
    )
    attendance_records = [(None, row[1], row[2], row[3]) for row in attendance_records] if False else cursor.fetchall()

    cursor.close()

    return render_template('attendance.html', players=players, sessions=sessions_data, attendance_records=attendance_records)


@app.route('/attendance/add', methods=['POST'])
def add_attendance():
    player_id = request.form.get('player_id')
    session_id = request.form.get('session_id')
    status = request.form.get('status')

    cursor = db.cursor()
    cursor.execute(
        "INSERT INTO attendance (player_id, session_id, status) VALUES (%s, %s, %s)",
        (player_id, session_id, status)
    )
    db.commit()
    cursor.close()

    flash('Attendance recorded!')
    return redirect(url_for('attendance'))


@app.route('/performance', methods=['GET'])
def performance():
    cursor = db.cursor()

    # Data for performance entry form
    cursor.execute("SELECT player_id, name FROM players ORDER BY name")
    players = cursor.fetchall()

    cursor.execute("SELECT match_id, match_date, opponent FROM matches ORDER BY match_date DESC")
    matches = cursor.fetchall()

    # Views for analytics
    cursor.execute(
        "SELECT player_id, name, match_date, opponent, minutes_played, goals, assists, rating, injury_note "
        "FROM v_player_match_performance ORDER BY match_date DESC, name"
    )
    performance_rows = cursor.fetchall()

    cursor.execute(
        "SELECT player_id, name, total_payments, total_paid, total_unpaid "
        "FROM v_player_fee_summary ORDER BY name"
    )
    fee_summary = cursor.fetchall()

    cursor.execute(
        "SELECT player_id, name, total_sessions, sessions_present, attendance_percent "
        "FROM v_player_attendance ORDER BY name"
    )
    attendance_summary = cursor.fetchall()

    cursor.close()

    return render_template(
        'performance.html',
        players=players,
        matches=matches,
        performance_rows=performance_rows,
        fee_summary=fee_summary,
        attendance_summary=attendance_summary,
    )


@app.route('/performance/add', methods=['POST'])
def add_performance():
    player_id = request.form.get('player_id')
    match_id = request.form.get('match_id')
    minutes_played = request.form.get('minutes_played') or None
    goals = request.form.get('goals') or 0
    assists = request.form.get('assists') or 0
    rating = request.form.get('rating') or None
    injury_note = request.form.get('injury_note') or None

    cursor = db.cursor()
    cursor.execute(
        "INSERT INTO player_matches (player_id, match_id, minutes_played, goals, assists, rating, injury_note) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s)",
        (player_id, match_id, minutes_played, goals, assists, rating, injury_note)
    )
    db.commit()
    cursor.close()

    flash('Performance saved!')
    return redirect(url_for('performance'))

if __name__ == '__main__':
    app.run(debug=True)
