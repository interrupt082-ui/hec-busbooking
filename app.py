from datetime import datetime, timedelta
import json
import os
import random
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

DB_FILE = 'bookings_db.json'

# လမ်းကြောင်းအလိုက် သတ်မှတ်ထားသော ဈေးနှုန်းဇယား (Fixed Price Table)
ROUTE_PRICES = {
    "ပြင်ဦးလွင် - မန္တလေး": 15000,
    "ပြင်ဦးလွင် - နောင်ချို": 20000,
    "ပြင်ဦးလွင် - ကျောက်မဲ": 20000,
    "ပြင်ဦးလွင် - သီပေါ": 25000,
    "ပြင်ဦးလွင် - လားရှိုး": 25000
}


def generate_past_saturdays_history(name, nrc, phone):
    saturdays_history = []
    today = datetime.now()
    temp_list = []

    for i in range(90):
        past_date = today - timedelta(days=i)
        if past_date.weekday() == 5:  # စနေနေ့
            temp_list.append(past_date.strftime('%Y-%m-%d'))

    selected_dates = random.sample(temp_list, min(15, len(temp_list)))

    routes = list(ROUTE_PRICES.keys())
    times = ["06:00", "12:00", "18:00"]
    boarding_options = ["နာရီစင်မှ စီးမည်", "ဌေးဌေးကြွယ် ဆီဆိုင်မှ စီးမည်"]

    for idx, d_date in enumerate(selected_dates, start=1):
        chosen_route = random.choice(routes)
        history_item = {
            "id": idx,
            "name": name,
            "nrc": nrc,
            "phone": phone,
            "gender": "Male",
            "route": chosen_route,
            "time": random.choice(times),
            "seat": random.randint(1, 20),
            "price": ROUTE_PRICES.get(chosen_route, 15000),
            "boarding_point": random.choice(boarding_options),
            "date": d_date
        }
        saturdays_history.append(history_item)

    return saturdays_history


def init_db():
    u_name1 = "Aung Si Thu Myo"
    u_nrc1 = "9/ThaSaNa(N)179687"
    u_phone1 = "09268933699"

    u_name2 = "Zaw Min Oo"
    u_nrc2 = "9/ThaSaNa(N)123456"
    u_phone2 = "09400112233"

    u_name3 = "Maung Maung"
    u_nrc3 = "9/ThaSaNa(N)654321"
    u_phone3 = "09799887766"

    initial_data = {
        "aung@gmail.com": {
            "password": "aungsithumyo",
            "username": u_name1,
            "nrc": u_nrc1,
            "gender": "Male",
            "phone": u_phone1,
            "profile_pic": "https://via.placeholder.com/100",
            "bookings": generate_past_saturdays_history(u_name1, u_nrc1, u_phone1)
        },
        "zaw@gmail.com": {
            "password": "12345",
            "username": u_name2,
            "nrc": u_nrc2,
            "gender": "Male",
            "phone": u_phone2,
            "profile_pic": "https://via.placeholder.com/100",
            "bookings": generate_past_saturdays_history(u_name2, u_nrc2, u_phone2)
        },
        "maung@gmail.com": {
            "password": "56789",
            "username": u_name3,
            "nrc": u_nrc3,
            "gender": "Male",
            "phone": u_phone3,
            "profile_pic": "https://via.placeholder.com/100",
            "bookings": generate_past_saturdays_history(u_name3, u_nrc3, u_phone3)
        }
    }
    with open(DB_FILE, 'w', encoding='utf-8') as f:
        json.dump(initial_data, f, ensure_ascii=False, indent=4)


def load_db():
    if not os.path.exists(DB_FILE):
        init_db()
    with open(DB_FILE, 'r', encoding='utf-8') as f:
        db = json.load(f)
        for _, user_data in db.items():
            for idx, booking in enumerate(user_data.get('bookings', []), start=1):
                if 'id' not in booking:
                    booking['id'] = idx
                if 'price' not in booking:
                    route_name = booking.get('route', "ပြင်ဦးလွင် - မန္တလေး")
                    booking['price'] = ROUTE_PRICES.get(route_name, 15000)
        return db


def save_db(data):
    with open(DB_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


@app.route('/')
def index():
    return render_template_string(HTML_LAYOUT), 200, {'Content-Type': 'text/html; charset=utf-8'}


@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.get_json(silent=True) or {}
    email = data.get('email')
    password = data.get('password')

    db = load_db()
    if email in db and db[email]['password'] == password:
        user_info = db[email].copy()
        user_info.pop('password', None)
        return jsonify({"status": "success", "user": user_info})

    return jsonify({"status": "failed", "message": "Invalid Email or Password"}), 401


@app.route('/api/booked-seats', methods=['GET'])
def get_booked_seats():
    target_date = request.args.get('date')
    target_route = request.args.get('route')
    target_time = request.args.get('time')

    db = load_db()
    booked_seats = []
    for _, user_data in db.items():
        for b in user_data.get('bookings', []):
            if b.get('date') == target_date and b.get('route') == target_route and b.get('time') == target_time:
                seat_val = b.get('seat')
                if isinstance(seat_val, list):
                    booked_seats.extend(seat_val)
                else:
                    booked_seats.append(seat_val)
    return jsonify(booked_seats)


@app.route('/api/book', methods=['POST'])
def api_book():
    data = request.get_json(silent=True) or {}
    email = data.get('email')
    user_name = data.get('name')
    user_nrc = data.get('nrc')
    user_phone = data.get('phone')
    seat_number = data.get('seat')
    travel_date = data.get('date')
    travel_route = data.get('route')
    travel_time = data.get('time')

    price = ROUTE_PRICES.get(travel_route, 15000)
    boarding_point = data.get('boarding_point')

    db = load_db()
    if email not in db:
        return jsonify({"status": "failed", "message": "User not found"}), 404

    for _, u_data in db.items():
        for b in u_data.get('bookings', []):
            if b.get('date') == travel_date and b.get('route') == travel_route and b.get('time') == travel_time:
                if b.get('nrc') == user_nrc or b.get('phone') == user_phone:
                    return jsonify({
                        "status": "error",
                        "message": "ဤအချက်အလက် (NRC သို့မဟုတ် ဖုန်းနံပါတ်) ဖြင့် ဤရက်နှင့် အချိန်အတွက် လက်မှတ်ဖြတ်ပြီးဖြစ်ပါသည်!"
                    }), 400

                b_seat = b.get('seat')
                if str(b_seat) == str(seat_number):
                    return jsonify({
                        "status": "error",
                        "message": f"ခုံနံပါတ် {seat_number} သည် ဤရက်နှင့် အချိန်အတွက် ရွေးချယ်ပြီးသားဖြစ်ပါသည်!"
                    }), 400

    next_id = len(db[email]['bookings']) + 1

    new_booking = {
        "id": next_id,
        "name": user_name,
        "nrc": user_nrc,
        "phone": user_phone,
        "gender": data.get('gender'),
        "route": travel_route,
        "time": travel_time,
        "seat": seat_number,
        "price": price,
        "boarding_point": boarding_point,
        "date": travel_date
    }

    db[email]['bookings'].append(new_booking)
    save_db(db)

    return jsonify({
        "status": "success",
        "message": f"လက်မှတ်ဖြတ်ခြင်း အောင်မြင်ပါသည်။ နှုန်းထား: {price:,} ကျပ်",
        "bookings": db[email]['bookings']
    })


HTML_LAYOUT = """
<!DOCTYPE html>
<html>
<head>
    <title>Bus Booking System</title>
    <meta charset="UTF-8">
<style>
    .hidden-stage { display: none !important; }
    body { font-family: sans-serif; background: #f3f4f6; margin: 0; padding: 20px; }
    .max-w-5xl, .max-w-md, .mx-auto {
        max-width: 650px !important;
        margin: 0 auto !important;
        background: white !important;
        padding: 30px !important;
        border-radius: 16px !important;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05) !important;
    }
    h1 { text-align: center; font-size: 24px; font-weight: bold; margin-bottom: 25px; color: #1f2937; }
    input, select {
        width: 100% !important;
        padding: 10px 12px !important;
        margin-bottom: 15px !important;
        border: 1px solid #d1d5db !important;
        border-radius: 8px !important;
        box-sizing: border-box !important;
        font-size: 14px;
    }
    input[readonly] {
        background-color: #f3f4f6 !important;
        color: #374151 !important;
        font-weight: bold;
        cursor: not-allowed;
    }
    label { display: block; margin-bottom: 5px; font-weight: bold; font-size: 14px; color: #374151; }
    button { cursor: pointer; border-radius: 8px; font-weight: bold; border: none; }
    .bg-blue-600 { background-color: #1e40af !important; color: white !important; padding: 12px !important; width: 100% !important; }
    .bg-emerald-600 { background-color: #059669 !important; color: white !important; padding: 12px !important; width: 100% !important; }

    .grid.grid-cols-5 {
        display: grid !important;
        grid-template-columns: repeat(5, minmax(0, 1fr)) !important;
        gap: 8px !important;
        max-width: 400px;
        margin: 15px auto;
    }
    .seat-btn {
        background-color: #e5e7eb !important;
        border: 1px solid #d1d5db !important;
        padding: 10px 2px !important;
        border-radius: 6px !important;
        text-align: center !important;
        font-size: 13px !important;
        font-weight: 600 !important;
        cursor: pointer;
    }
    .seat-btn.selected { background-color: #10b981 !important; color: white !important; border-color: #059669 !important; }
    .seat-btn.booked { background-color: #ef4444 !important; color: white !important; border-color: #dc2626 !important; cursor: not-allowed !important; }

    .profile-card {
        background: #f9fafb;
        border: 1px solid #e5e7eb;
        padding: 15px;
        border-radius: 12px;
        margin-bottom: 20px;
        display: flex;
        align-items: center;
        gap: 15px;
    }
    .profile-card img {
        width: 60px;
        height: 60px;
        border-radius: 50%;
        object-fit: cover;
    }
    .history-box {
        background: #fdfdfd;
        border: 1px solid #e5e7eb;
        padding: 10px;
        border-radius: 8px;
        margin-top: 10px;
        font-size: 13px;
    }
</style>
</head>
<body class="bg-slate-100 p-6">
    <div class="max-w-5xl mx-auto bg-white p-6 rounded-2xl shadow-lg">
        <h1 class="text-2xl font-bold text-center mb-6">🚌 HEC Bus Booking</h1>

        <!-- Login Stage -->
        <div id="loginStage" class="max-w-md mx-auto p-6 bg-gray-50 rounded-xl border">
            <h3 class="font-bold mb-4 text-center">Login with Email</h3>
            <label>Email:</label>
            <input type="email" id="email" placeholder="အီးမေးလ်ထည့်ပါ">
            <label>Password:</label>
            <input type="password" id="password" placeholder="စကားဝှက်ထည့်ပါ">
            <button onclick="login()" class="w-full bg-blue-600 text-white p-2 rounded">Login</button>
        </div>

        <!-- Main Dashboard App -->
        <div id="mainApp" class="hidden-stage">
            <div class="profile-card">
                <img id="profilePic" src="" alt="Profile Picture">
                <div>
                    <h3 id="profileName" class="font-bold text-lg text-gray-800 mb-1"></h3>
                    <p class="text-sm text-gray-600 mb-1"><b>NRC:</b> <span id="profileNrc"></span></p>
                    <p class="text-sm text-gray-600 mb-1"><b>Gender:</b> <span id="profileGender"></span></p>
                    <p class="text-sm text-gray-600 mb-1"><b>Phone:</b> <span id="profilePhone"></span></p>
                    <p class="text-sm text-gray-600"><b>Email:</b> <span id="profileEmail"></span></p>
                </div>
            </div>

            <div class="grid grid-cols-1 lg:grid-cols-2 gap-8">
                <div>
                    <label>ခရီးသွားမည့်ရက်စွဲ (Date):</label>
                    <input type="date" id="travelDate" onchange="fetchBookedSeats()">

                    <label>ခရီးစဉ် လမ်းကြောင်း (Route):</label>
                    <select id="route" onchange="updatePrice(); fetchBookedSeats();">
                        <option value="ပြင်ဦးလွင် - မန္တလေး">ပြင်ဦးလွင် - မန္တလေး</option>
                        <option value="ပြင်ဦးလွင် - နောင်ချို">ပြင်ဦးလွင် - နောင်ချို</option>
                        <option value="ပြင်ဦးလွင် - ကျောက်မဲ">ပြင်ဦးလွင် - ကျောက်မဲ</option>
                        <option value="ပြင်ဦးလွင် - သီပေါ">ပြင်ဦးလွင် - သီပေါ</option>
                        <option value="ပြင်ဦးလွင် - လားရှိုး">ပြင်ဦးလွင် - လားရှိုး</option>
                    </select>

                    <label>ထွက်ခွာချိန် (Time):</label>
                    <select id="time" onchange="fetchBookedSeats()">
                        <option value="06:00">06:00</option>
                        <option value="12:00">12:00</option>
                        <option value="18:00">18:00</option>
                    </select>

                    <label>လက်မှတ်နှုန်းထား (Price per Seat):</label>
                    <input type="text" id="ticketPrice" readonly>

                    <label>အမည် (Name):</label>
                    <input type="text" id="bookingName" placeholder="အမည်ထည့်ပါ။">

                    <label>မှတ်ပုံတင်နံပါတ် (NRC):</label>
                    <input type="text" id="bookingNrc" placeholder="NRC ထည့်ပါ။">

                    <label>ဖုန်းနံပါတ် (Phone):</label>
                    <input type="text" id="bookingPhone" placeholder="ဖုန်းနံပါတ်ထည့်ပါ။">

                    <label>ကျား/မ (Gender):</label>
                    <select id="bookingGender">
                        <option value="Male">Male</option>
                        <option value="Female">Female</option>
                    </select>

                    <label>စီးမည့်နေရာ (သို့မဟုတ်) ဖော်ပြချက်:</label>
                    <input type="text" id="boardingPoint" placeholder="">

                    <div class="mb-6">
                        <label>ထိုင်ခုံရွေးချယ်ရန် (Seats 1-20):</label>
                        <div class="bg-gray-50 p-4 rounded-xl border border-gray-300 max-w-sm mx-auto">
                            <div class="text-xs text-gray-400 mb-3 border-b pb-1 font-semibold" style="padding-left: 2px;">FRONT / DRIVER</div>
                            <div class="grid grid-cols-5 text-center" id="seatContainer">
                                <!-- Seats generated via JS with Aisle -->
                            </div>
                        </div>
                    </div>

                    <button onclick="bookTicket()" class="w-full bg-emerald-600 text-white p-3 rounded">လက်မှတ်ဖြတ်မည်</button>
                </div>

                <div class="bg-blue-50 p-4 rounded-xl border" style="max-height: 600px; overflow-y: auto;">
                    <h3 class="font-bold mb-2">📋 Your Booking History</h3>
                    <div id="historyContainer" class="space-y-2">
                        <p class="text-sm text-gray-500">No booking history yet.</p>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script>
        let selectedSeat = null;
        let currentUser = null;

        const routePrices = {
            "ပြင်ဦးလွင် - မန္တလေး": 15000,
            "ပြင်ဦးလွင် - နောင်ချို": 20000,
            "ပြင်ဦးလွင် - ကျောက်မဲ": 20000,
            "ပြင်ဦးလွင် - သီပေါ": 25000,
            "ပြင်ဦးလွင် - လားရှိုး": 25000
        };

        document.addEventListener("DOMContentLoaded", () => {
            const today = new Date().toISOString().split('T')[0];
            document.getElementById('travelDate').value = today;
            renderSeats();
            updatePrice();
        });

        function updatePrice() {
            const route = document.getElementById('route').value;
            const price = routePrices[route] || 15000;
            document.getElementById('ticketPrice').value = price.toLocaleString() + ' ကျပ်';
        }

        function renderSeats() {
            const container = document.getElementById('seatContainer');
            container.innerHTML = '';

            for (let r = 0; r < 5; r++) {
                let s1 = r * 4 + 1;
                let s2 = r * 4 + 2;
                let s3 = r * 4 + 3;
                let s4 = r * 4 + 4;

                [s1, s2, 'empty', s3, s4].forEach(val => {
                    if (val === 'empty') {
                        const emptyDiv = document.createElement('div');
                        container.appendChild(emptyDiv);
                    } else {
                        const btn = document.createElement('button');
                        btn.type = 'button';
                        btn.id = 'seat-' + val;
                        btn.className = 'seat-btn';
                        btn.innerText = val;
                        btn.onclick = () => selectSeat(val);
                        container.appendChild(btn);
                    }
                });
            }
        }

        function login() {
            const email = document.getElementById('email').value;
            const password = document.getElementById('password').value;

            fetch('/api/login', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({email: email, password: password})
            })
            .then(res => res.json())
            .then(data => {
                if(data.status === 'success') {
                    currentUser = data.user;
                    currentUser.email = email;

                    document.getElementById('profilePic').src = currentUser.profile_pic;
                    document.getElementById('profileName').innerText = currentUser.username;
                    document.getElementById('profileNrc').innerText = currentUser.nrc;
                    document.getElementById('profileGender').innerText = currentUser.gender;
                    document.getElementById('profilePhone').innerText = currentUser.phone;
                    document.getElementById('profileEmail').innerText = currentUser.email;

                    document.getElementById('bookingName').value = currentUser.username;
                    document.getElementById('bookingNrc').value = currentUser.nrc;
                    document.getElementById('bookingPhone').value = currentUser.phone;
                    document.getElementById('bookingGender').value = currentUser.gender;

                    updateHistoryUI(currentUser.bookings);

                    document.getElementById('loginStage').classList.add('hidden-stage');
                    document.getElementById('mainApp').classList.remove('hidden-stage');

                    fetchBookedSeats();
                    updatePrice();
                } else {
                    alert(data.message || "Login Failed");
                }
            });
        }

        function selectSeat(seatNum) {
            const btn = document.getElementById('seat-' + seatNum);
            if (btn.classList.contains('booked')) return;

            if (selectedSeat !== null) {
                const prevBtn = document.getElementById('seat-' + selectedSeat);
                if (prevBtn && !prevBtn.classList.contains('booked')) {
                    prevBtn.classList.remove('selected');
                }
            }

            if (selectedSeat === seatNum) {
                selectedSeat = null;
            } else {
                selectedSeat = seatNum;
                btn.classList.add('selected');
            }
        }

        async function fetchBookedSeats() {
            const date = document.getElementById('travelDate').value;
            const route = document.getElementById('route').value;
            const time = document.getElementById('time').value;

            const response = await fetch(`/api/booked-seats?date=${date}&route=${encodeURIComponent(route)}&time=${time}`);
            const bookedSeats = await response.json();

            renderSeats();
            selectedSeat = null;

            bookedSeats.forEach(seatNum => {
                const seatElem = document.getElementById('seat-' + seatNum);
                if (seatElem) {
                    seatElem.classList.add('booked');
                    seatElem.classList.remove('selected');
                }
            });
        }

        async function bookTicket() {
            if (selectedSeat === null) {
                alert("ကျေးဇူးပြု၍ ထိုင်ခုံတစ်ခု ရွေးချယ်ပါ။");
                return;
            }

            const payload = {
                email: currentUser.email,
                name: document.getElementById('bookingName').value,
                nrc: document.getElementById('bookingNrc').value,
                phone: document.getElementById('bookingPhone').value,
                gender: document.getElementById('bookingGender').value,
                date: document.getElementById('travelDate').value,
                route: document.getElementById('route').value,
                time: document.getElementById('time').value,
                boarding_point: document.getElementById('boardingPoint').value,
                seat: selectedSeat
            };

            if (!payload.name || !payload.nrc || !payload.phone || !payload.boarding_point) {
                alert("အချက်အလက်များနှင့် စီးမည့်နေရာ (ဖော်ပြချက်) ကို အပြည့်အစုံ ဖြည့်သွင်းပါ။");
                return;
            }

            const response = await fetch('/api/book', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(payload)
            });

            const data = await response.json();
            if(response.ok && data.status === 'success') {
                alert(data.message);
                currentUser.bookings = data.bookings;
                updateHistoryUI(currentUser.bookings);
                fetchBookedSeats();
                selectedSeat = null;
                document.getElementById('boardingPoint').value = '';
            } else {
                alert(data.message || "Booking Failed");
            }
        }

        function updateHistoryUI(bookings) {
            const container = document.getElementById('historyContainer');
            if (!bookings || bookings.length === 0) {
                container.innerHTML = `<p class="text-sm text-gray-500">No booking history yet.</p>`;
                return;
            }

            let sortedBookings = [...bookings].reverse();
            let html = '';
            sortedBookings.forEach((b) => {
                let priceVal = b.price ? b.price.toLocaleString() + ' ကျပ်' : '15,000 ကျပ်';
                html += `
                    <div class="history-box">
                        <b>#${b.id} - ${b.route} (${b.time})</b><br>
                        👤 Name: ${b.name} | NRC: ${b.nrc}<br>
                        📞 Phone: ${b.phone} | Gender: ${b.gender}<br>
                        💰 Price: ${priceVal}<br>
                        📍 Boarding Point: ${b.boarding_point || 'N/A'}<br>
                        📅 Date: ${b.date} | 💺 Seat: ${b.seat}
                    </div>
                `;
            });
            container.innerHTML = html;
        }
    </script>
</body>
</html>
"""


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', debug=False, port=port)