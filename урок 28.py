import telebot
import requests
from telebot import types

token = '8870164979:AAHKLOduKUglbd_I-Ykf5RjyxXkwgBF07Jo'
weather_api = 'aac33d7605490409355488be2f7a43fb'

bot = telebot.TeleBot(token)

def get_weather(city):
    try:
        url = f'https://api.openweathermap.org/data/2.5/weather?q={city}&appid={weather_api}&units=metric&lang=ru'
        response = requests.get(url)
        data = response.json()

        if data.get('cod') == 200:
            location = data['name']
            country = data['sys']['country']
            weather_description = data['weather'][0]['description']
            temp = data['main']['temp']
            humidity = data['main']['humidity']
            wind_speed = data['wind']['speed']

            return (f"Погода в {location}, {country}:\n"
                    f"Описание: {weather_description}\n"
                    f"Температура: {temp}°C\n"
                    f"Влажность: {humidity}%\n"
                    f"Скорость ветра: {wind_speed} м/с")
        elif data.get('cod') == '404':
            return f"Город '{city}' не найден. Проверь правильность написания."
        else:
            return f"Ошибка: {data.get('message', 'неизвестная ошибка')}"

    except Exception as e:
        return f'Ошибка подключения: {e}'

def get_forecast(city):
    try:
        url = f'https://api.openweathermap.org/data/2.5/forecast?q={city}&appid={weather_api}&units=metric&lang=ru&cnt=24'
        response = requests.get(url)
        data = response.json()

        if data.get('cod') == '200':
            location = data['city']['name']
            country = data['city']['country']
            report = f"Прогноз на 3 дня — {location}, {country}:\n\n"

            seen_dates = []
            for item in data['list']:
                date = item['dt_txt'].split(' ')[0]
                time = item['dt_txt'].split(' ')[1]

                if time == '12:00:00' and date not in seen_dates:
                    seen_dates.append(date)
                    desc = item['weather'][0]['description']
                    temp = item['main']['temp']
                    humidity = item['main']['humidity']
                    wind = item['wind']['speed']
                    report += (f"{date}\n"
                               f"  {desc}, {temp}°C\n"
                               f"  Влажность: {humidity}%, Ветер: {wind} м/с\n\n")

                if len(seen_dates) == 3:
                    break

            return report
        elif data.get('cod') == '404':
            return f"Город '{city}' не найден."
        else:
            return f"Ошибка: {data.get('message', 'неизвестная ошибка')}"

    except Exception as e:
        return f'Ошибка подключения: {e}'

def main_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row(
        types.KeyboardButton('Almaty'),
        types.KeyboardButton('Moscow'),
        types.KeyboardButton('London')
    )
    markup.row(
        types.KeyboardButton('Прогноз на 3 дня')
    )
    return markup

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(message,
                 'Привет! Это бот погоды \n\n'
                 'Напиши название города или выбери из кнопок ниже.',
                 reply_markup=main_keyboard())

user_cities = {}

@bot.message_handler(func=lambda message: True)
def send_weather(message):
    text = message.text.strip()

    city_map = {
        'Almaty': 'Almaty',
        'Moscow': 'Moscow',
        'London': 'London'
    }
    if text == 'Прогноз на 3 дня':
        city = user_cities.get(message.chat.id)
        if city:
            forecast = get_forecast(city)
            bot.reply_to(message, forecast, reply_markup=main_keyboard())
        else:
            bot.reply_to(message,
                         'Сначала узнай погоду в каком-нибудь городе, потом нажми прогноз.',
                         reply_markup=main_keyboard())
        return
    city = city_map.get(text, text)
    user_cities[message.chat.id] = city

    weather_report = get_weather(city)
    bot.reply_to(message, weather_report, reply_markup=main_keyboard())

bot.infinity_polling()