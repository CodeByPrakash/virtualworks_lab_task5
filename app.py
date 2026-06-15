from flask import Flask, render_template, request, jsonify
import sqlite3

app = Flask(__name__)
DB_FILE = 'team.db'

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS team (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            role TEXT NOT NULL,
            avatar_url TEXT NOT NULL,
            is_available BOOLEAN NOT NULL DEFAULT 0
        )
    ''')
    
    # Check if empty, then populate with dummy data
    c.execute('SELECT COUNT(*) FROM team')
    if c.fetchone()[0] == 0:
        dummy_data = [
            ('Alex Rivera', 'Senior Designer', 'https://lh3.googleusercontent.com/aida-public/AB6AXuAv-fNQqZ5rLU-_ikO6vkFkofG54FPxOkvQKqldhhEiQP7Hi5TQBeRcEWKcK-8aOsE0ttV02T6cZ9m6OulwrghdYnfeNkwYQ2bzOtMqXrC480z2AlJXoxM3qqmgKVbiq2kg2RGNQvL_IGis2yyzl6eO_cqV6nPjQJQZughggWE91jf6tCXf8fyscvweHi-lIRPdNMpbCDqnvFzxNFdXP4EsVTdLGOU6GcEObLxhkLeQFKXlJc_xXHMrzwUmZWCp13WrKbP_OOMxux4', True),
            ('Jordan Smith', 'Frontend Dev', 'https://lh3.googleusercontent.com/aida-public/AB6AXuD8nwdl9idYoFwZqeYG3TacR2cnZ5apTZAFXutfD1rQB2ctFHiXToSL1mhMdIj_euhU_35EcUmbiP-M1Y8hrZX31oZQjjC6D_eR5bV2gbkDUOkf9SALI95bYDfMQHADJ15Ew8Mvgq2CkxvohqVkZi7ahzktrN6GtbGhgbfdeZXMaFC8sohCmUXdL5ABnE6SfhXY0qCAPnjvRFQ1AHkxn_LP5jAjAUQ5F29KzJRDfx81s7hvCDPgxBHiVZopq7WUSKRqixO2NnOxyEk', False),
            ('Taylor Chen', 'Product Manager', 'https://lh3.googleusercontent.com/aida-public/AB6AXuDHFb0ej4iqcLvZBJubQPQpniLmX7n5PBbSeZBvFKb-rYIwdgjehnLkAb09aGL0KOvs3A3ECTl9r1UzR5RGbDOeCWX_p-7LyG0S3iF9ZYOcJojDRtuN2TdF8GBjjofmH_myspAtUn9ifjuGDMuBxrCEBISfv9HI8ljz9CG7QVdgRDCrQvedZiWYYj8wfOUJroxt8q7D-n98Pv8gjX2ZFrHCU5UXvdgL8zyiaSXRS2K4lCCYYrTHdLBhDgPhFAYVu1EbUKXHRpm1UZI', True),
            ('Casey', 'UX Researcher', 'https://lh3.googleusercontent.com/aida-public/AB6AXuBQkvZVR4S-AdtEzmxPuxfWTDpSnCx2Om5EsZjEKT1I7DV-D1wZpAm7jzh75hZplnK4n5DG2ogjobzeNqNw4iFQJhJkx6AiwQXQiqJucJScNP765yUsCHZPW6_5jFYkeF9_h6s_Zy4RX_qeFVptfPOgjCM1ob0hupPii6AyENDFTx6VGGQJ9PF4VSQDCUf868kzkqDQxqlbl9PifbfVpOBTAQ748XC3AHg5Qle_zzkueGdgosZgzmNbsVu5aOcqKvrvgLfdnyFn55U', True),
            ('Morgan', 'Marketing Lead', 'https://lh3.googleusercontent.com/aida-public/AB6AXuCl-7iDC1w2ZiSno4CU5SpblTyQJ4Oebgo-GHzHrryZ7wr4Q2GvJaoADprba7XLidg5ao_DR2DqREriS2EAdBepFDFRciCx37_gZaoho04KPyjtZHvO5ljpivzkWE2a0YZfKo6KUBVfntl4uVrQhNWTMrbS74MZ3jTm4JUkwNNc3q1DuF0g5c0AW84msfX6UmerbHIGZrNMCe6fXe6YWj8LB9tJJIOPAdS7C1D1Pf6LuoJR2gUDLKevlSGfFyJAidbkE7qqqntDd-U', False)
        ]
        c.executemany('INSERT INTO team (name, role, avatar_url, is_available) VALUES (?, ?, ?, ?)', dummy_data)
        conn.commit()
    conn.close()

with app.app_context():
    init_db()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/team', methods=['GET'])
def get_team():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute('SELECT * FROM team')
    team = [dict(row) for row in c.fetchall()]
    conn.close()
    
    # SQLite boolean is returned as int (1/0), let's cast back to bool for JSON
    for member in team:
        member['is_available'] = bool(member['is_available'])
        
    return jsonify(team)

@app.route('/api/team', methods=['POST'])
def add_team_member():
    data = request.json
    name = data.get('name')
    role = data.get('role')
    
    if not name or not role:
        return jsonify({'error': 'Name and role are required'}), 400
        
    # Generate a simple DiceBear avatar based on name
    avatar_url = f"https://api.dicebear.com/7.x/initials/svg?seed={name}"
    
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('INSERT INTO team (name, role, avatar_url, is_available) VALUES (?, ?, ?, ?)', 
              (name, role, avatar_url, True))
    conn.commit()
    new_id = c.lastrowid
    conn.close()
    
    return jsonify({
        'id': new_id,
        'name': name,
        'role': role,
        'avatar_url': avatar_url,
        'is_available': True
    }), 201

@app.route('/api/team/<int:member_id>/status', methods=['POST'])
def update_status(member_id):
    data = request.json
    is_available = data.get('is_available')
    
    if is_available is None:
        return jsonify({'error': 'is_available boolean is required'}), 400
        
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('UPDATE team SET is_available = ? WHERE id = ?', (is_available, member_id))
    conn.commit()
    
    c.execute('SELECT is_available FROM team WHERE id = ?', (member_id,))
    new_state = c.fetchone()
    conn.close()
    
    if new_state is None:
        return jsonify({'error': 'Member not found'}), 404
        
    return jsonify({'is_available': bool(new_state[0])})

if __name__ == '__main__':
    app.run(port=5004, debug=True)
