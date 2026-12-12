import os
import json
import requests
import datetime

TOKEN = os.environ.get('VK_TOKEN')
GROUP_ID = os.environ.get('VK_GROUP_ID')

if not TOKEN or not GROUP_ID:
    print("Ошибка: не заданы VK_TOKEN или VK_GROUP_ID")
    exit(1)

url = 'https://api.vk.com/method/groups.getMembers'
params = {
    'group_id': GROUP_ID,
    'access_token': TOKEN,
    'v': '5.199',
    'count': 1000 # Берем максимум за раз
}

try:
    response = requests.get(url, params=params)
    data = response.json()
    
    if 'response' in data:
        # Получаем список ID текущих участников
        current_members = set(data['response'].get('items', []))
        count = data['response'].get('count', 0)
        
        # Читаем старый список, если он есть
        old_members = set()
        if os.path.exists('members.json'):
            with open('members.json', 'r', encoding='utf-8') as f:
                old_data = json.load(f)
                old_members = set(old_data.get('members', []))
        
        # Вычисляем, кто ушел и кто пришел
        left_members = list(old_members - current_members)
        joined_members = list(current_members - old_members)
        
        # Сохраняем новый список участников
        with open('members.json', 'w', encoding='utf-8') as f:
            json.dump({
                'members': list(current_members),
                'updated_at': str(datetime.datetime.now())
            }, f, ensure_ascii=False, indent=2)
            
        # Сохраняем статистику по отписавшимся (для сайта)
        # Если старый список был пуст (первый запуск), не пишем, что все "ушли"
        stats_data = {
            'count': count,
            'updated_at': str(datetime.datetime.now()),
            'left_today': len(left_members) if old_members else 0,
            'joined_today': len(joined_members) if old_members else 0,
            'left_ids': left_members if old_members else []
        }
        
        with open('data.json', 'w', encoding='utf-8') as f:
            json.dump(stats_data, f, ensure_ascii=False, indent=2)
            
        print(f"Успех! Всего: {count}. Ушло: {stats_data['left_today']}. Пришло: {stats_data['joined_today']}")
    else:
        print(f"Ошибка от ВК: {data}")
        
except Exception as e:
    print(f"Ошибка запроса: {e}")
