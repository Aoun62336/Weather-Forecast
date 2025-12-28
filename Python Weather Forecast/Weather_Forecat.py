from flask import Flask, render_template, request, redirect, url_for
import requests  # type: ignore
from datetime import datetime
from db import add_favorite_city, get_favorite_cities, remove_favorite_city, register_user, authenticate_user
from flask import session, flash
import secrets

app = Flask(__name__, static_folder='static')

app.secret_key = secrets.token_hex(16)  # Update with a strong secret key

# Enter your OpenWeatherMap API key here
API_KEY = '8cdd54587d832caed2c6cd39e6a240cf'

def get_daily_weather(weather_data):
    daily_data = []
    for item in weather_data["list"]:
        date_time = datetime.strptime(item["dt_txt"], "%Y-%m-%d %H:%M:%S")
        if date_time.hour == 12:
            daily_data.append(item)
    return daily_data

def get_weather(city):
    url = f"http://api.openweathermap.org/data/2.5/forecast?q={city}&appid={API_KEY}&units=metric"
    response = requests.get(url)
    data = response.json()
    if "list" in data:
        data["list"] = get_daily_weather(data)
    return data

@app.route("/index", methods=["GET", "POST"])
def index():
    # Check if the user is logged in
    if "username" not in session:
        return redirect(url_for("login"))

    user = session.get("username")
    weather_data = None
    city = request.args.get("city")
    main_weather = None

    if request.method == "POST":
        city = request.form.get("city")

    if city:
        weather_data = get_weather(city)
        if "list" in weather_data and len(weather_data["list"]) > 0:
            main_weather = weather_data["list"][0]["weather"][0]["main"].upper()

    return render_template("index.html", weather=weather_data, city=city, main_weather=main_weather, user=user)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")
        
        if password != confirm_password:
            flash("Passwords do not match!")
            return redirect(url_for("register"))
        
        register_user(username, email, password)
        flash("Registration successful! Please log in.")
        return redirect(url_for("login"))
    
    return render_template("register.html")

@app.route("/", methods=["GET", "POST"])
def login():
    # Redirect to the home page if the user is already logged in
    if "username" in session:
        return redirect(url_for("index"))

    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        user = authenticate_user(email, password)

        if user:
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            flash(f"Welcome back, {user['username']}!")
            return redirect(url_for("index"))  # Redirect to the main index page
        else:
            flash("Invalid credentials!")
    
    return render_template("login.html")

@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You have been logged out.")
    return redirect(url_for("login"))

# @app.route("/add_favorite", methods=["POST"])
# def add_favorite():
#     city = request.form.get("city")
#     if city:
#         add_favorite_city(city)
#     return redirect(url_for("favorites"))

@app.route("/add_favorite", methods=["POST"])
def add_favorite():
    if "user_id" not in session:
        return redirect(url_for("login"))
    
    user_id = session["user_id"]
    city = request.form.get("city")
    if city:
        add_favorite_city(user_id, city)
    return redirect(url_for("favorites"))


# @app.route("/favorites")
# def favorites():
#     favorite_cities = get_favorite_cities()
#     weather_data = {city: get_weather(city) for city in favorite_cities}
#     return render_template("favorites.html", favorite_cities=weather_data)

@app.route("/favorites")
def favorites():
    if "user_id" not in session:
        return redirect(url_for("login"))

    user_id = session["user_id"]
    favorite_cities = get_favorite_cities(user_id)
    weather_data = {city: get_weather(city) for city in favorite_cities}
    return render_template("favorites.html", favorite_cities=weather_data)


@app.route("/favorites", methods=["GET"])
def favorite_cities():
    favorite_cities = get_favorite_cities()  # Get favorite cities from DB
    return render_template("favorite_cities.html", favorite_cities=favorite_cities)

# @app.route("/delete_city/<city>", methods=["POST"])
# def delete_city(city):
#     remove_favorite_city(city)
#     return redirect(url_for("favorites"))

@app.route("/delete_city/<city>", methods=["POST"])
def delete_city(city):
    if "user_id" not in session:
        return redirect(url_for("login"))
    
    user_id = session["user_id"]
    remove_favorite_city(user_id, city)
    return redirect(url_for("favorites"))


if __name__ == "__main__":
    app.run(debug=True)