import os
import json
import requests
import datetime

# Получаем ключ из секретов GitHub
TOKEN = os.environ.get('VK_TOKEN')
GROUP_ID = os.environ.get('VK_GROUP_ID')

# Проверка, что ключ и ID на месте
if not TOKEN or not GROUP_ID:
    print("Ошибка: не заданы VK_TOKEN или VK_GROUP_ID")
    exit(1)

# Запрос к API ВК (метод getMembers)
url = 'https://api.vk.com/method/groups.getMembers'
params = {
    'group_id': GROUP_ID,
    'access_token': TOKEN,
    'v': '5.199' # Версия API
}

try:
    response = requests.get(url, params=params)
    data = response.json()
    
    if 'response' in data:
        count = data['response'].get('count', 0)
        
        # Читаем старый файл, чтобы понять, изменилось ли количество
        old_count = 0
        if os.path.exists('data.json'):
            with open('data.json', 'r', encoding='utf-8') as f:
                old_data = json.load(f)
                old_count = old_data.get('count', 0)
        
        # Записываем новые данные
        new_data = {
            'count': count,
            'updated_at': str(datetime.datetime.now()),
            'difference': count - old_count
        }
        
        with open('data.json', 'w', encoding='utf-8') as f:
            json.dump(new_data, f, ensure_ascii=False, indent=2)
            
        print(f"Успех! Участников: {count}. Изменение: {count - old_count}")
    else:
        print(f"Ошибка от ВК: {data}")
        
except Exception as e:
    print(f"Ошибка запроса: {e}")
