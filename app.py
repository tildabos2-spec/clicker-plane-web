# app.py — Веб-кликер "Военные Самолёты"
from flask import Flask, render_template, request, jsonify
import json
import os

app = Flask(__name__)

# Файл сохранения
SAVE_FILE = "aircraft_save_web.json"

# Загрузка данных
def load_game():
    if os.path.exists(SAVE_FILE):
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "money": 0,
        "click_power": 1,
        "passive_income": 0,
        "aircrafts": {},
        "upgrades": []
    }

# Сохранение данных
def save_game(data):
    with open(SAVE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# Самолёты
AIRCRAFTS = {
    "f22": {"name": "F-22 Raptor", "emoji": "✈️", "cost": 50, "income": 1, "desc": "США, стелс-истребитель"},
    "su57": {"name": "Су-57", "emoji": "🛩️", "cost": 100, "income": 2, "desc": "Россия, пятого поколения"},
    "b2": {"name": "B-2 Spirit", "emoji": "🛫", "cost": 500, "income": 10, "desc": "США, стелс-бомбардировщик"},
    "rafale": {"name": "Dassault Rafale", "emoji": "✈️", "cost": 300, "income": 6, "desc": "Франция, многоцелевой"},
    "typhoon": {"name": "Eurofighter Typhoon", "emoji": "✈️", "cost": 400, "income": 8, "desc": "Европа, сверхманёвренный"},
    "j20": {"name": "Chengdu J-20", "emoji": "✈️", "cost": 600, "income": 12, "desc": "Китай, стелс-истребитель"},
    "f35": {"name": "F-35 Lightning II", "emoji": "✈️", "cost": 700, "income": 15, "desc": "США, многофункциональный"},
    "tu160": {"name": "Ту-160", "emoji": "✈️", "cost": 1000, "income": 25, "desc": "Россия, стратегический бомбардировщик"},
    "a10": {"name": "A-10 Thunderbolt II", "emoji": "✈️", "cost": 800, "income": 20, "desc": "США, штурмовик 'Вархог'"},
    "sr71": {"name": "SR-71 Blackbird", "emoji": "🛸", "cost": 5000, "income": 100, "desc": "США, самый быстрый разведчик"}
}

# Улучшения
UPGRADES = {
    "click_1": {"name": "Улучшенные двигатели", "cost": 100, "effect": "click_power += 1", "desc": "+1 к клику"},
    "click_2": {"name": "Турбореактивные", "cost": 500, "effect": "click_power += 5", "desc": "+5 к клику"},
    "auto_1": {"name": "Дрон-разведчик", "cost": 200, "effect": "passive_income += 1", "desc": "+1$/сек"},
    "auto_2": {"name": "Эскадрилья", "cost": 1000, "effect": "passive_income += 5", "desc": "+5$/сек"},
    "mult_1": {"name": "Ракеты «Воздух-Воздух»", "cost": 300, "effect": "click_power *= 2", "desc": "x2 к клику"}
}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/game')
def get_game():
    data = load_game()
    return jsonify(data)

@app.route('/api/click', methods=['POST'])
def click():
    data = load_game()
    data["money"] += data["click_power"]
    save_game(data)
    return jsonify({"money": data["money"]})

@app.route('/api/buy_aircraft', methods=['POST'])
def buy_aircraft():
    aircraft_id = request.json["aircraft_id"]
    data = load_game()
    
    if aircraft_id not in AIRCRAFTS:
        return jsonify({"error": "Invalid aircraft"}), 400
    
    aircraft = AIRCRAFTS[aircraft_id]
    if data["money"] < aircraft["cost"]:
        return jsonify({"error": "Not enough money"}), 400
    
    data["money"] -= aircraft["cost"]
    if aircraft_id not in data["aircrafts"]:
        data["aircrafts"][aircraft_id] = 0
    data["aircrafts"][aircraft_id] += 1
    data["passive_income"] += aircraft["income"]
    
    save_game(data)
    return jsonify({
        "money": data["money"],
        "passive_income": data["passive_income"],
        "owned": data["aircrafts"][aircraft_id]
    })

@app.route('/api/buy_upgrade', methods=['POST'])
def buy_upgrade():
    upgrade_id = request.json["upgrade_id"]
    data = load_game()
    
    if upgrade_id not in UPGRADES:
        return jsonify({"error": "Invalid upgrade"}), 400
    
    if upgrade_id in data["upgrades"]:
        return jsonify({"error": "Already purchased"}), 400
    
    upgrade = UPGRADES[upgrade_id]
    if data["money"] < upgrade["cost"]:
        return jsonify({"error": "Not enough money"}), 400
    
    data["money"] -= upgrade["cost"]
    data["upgrades"].append(upgrade_id)
    
    # Применение эффекта
    effect = upgrade["effect"]
    if "click_power +=" in effect:
        amount = int(effect.split("+=")[1])
        data["click_power"] += amount
    elif "click_power *=" in effect:
        multiplier = int(effect.split("*=")[1])
        data["click_power"] *= multiplier
    elif "passive_income +=" in effect:
        amount = int(effect.split("+=")[1])
        data["passive_income"] += amount
    
    save_game(data)
    return jsonify({
        "money": data["money"],
        "click_power": data["click_power"],
        "passive_income": data["passive_income"]
    })

if __name__ == '__main__':
    import os
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)