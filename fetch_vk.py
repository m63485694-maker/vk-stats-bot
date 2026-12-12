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
    'count': 1000
}

try:
    response = requests.get(url, params=params)
    data = response.json()
    
    if 'response' in data:
        current_members = set(data['response'].get('items', []))
        count = data['response'].get('count', 0)
        
        old_members = set()
        if os.path.exists('members.json'):
            with open('members.json', 'r', encoding='utf-8') as f:
                old_data = json.load(f)
                old_members = set(old_data.get('members', []))
        
        left_members = list(old_members - current_members)
        joined_members = list(current_members - old_members)
        
        # Сохраняем новый список участников
        with open('members.json', 'w', encoding='utf-8') as f:
            json.dump({
                'members': list(current_members),
                'updated_at': str(datetime.datetime.now())
            }, f, ensure_ascii=False, indent=2)
        
        # Функция для получения имен и фото по ID
        def get_users_info(user_ids):
            if not user_ids:
                return []
            
            # ВК принимает не более 1000 ID за раз, но для ушедших нам хватит и 100
            ids_str = ','.join(map(str, user_ids[:100])) 
            user_url = 'https://api.vk.com/method/users.get'
            user_params = {
                'user_ids': ids_str,
                'fields': 'photo_100', # Запрашиваем фото 100x100
                'access_token': TOKEN,
                'v': '5.199'
            }
            u_resp = requests.get(user_url, params=user_params)
            u_data = u_resp.json()
            
            users_list = []
            if 'response' in u_data:
                for u in u_data['response']:
                    # Если пользователь удален или забанен, имя может быть 'DELETED'
                    name = f"{u.get('first_name', '')} {u.get('last_name', '')}".strip()
                    if not name:
                        name = "Скрытый пользователь"
                    
                    users_list.append({
                        'id': u['id'],
                        'name': name,
                        'photo': u.get('photo_100', '')
                    })
            return users_list
        
        # Получаем имена для ушедших
        left_users_info = get_users_info(left_members)
        
        # Сохраняем статистику
        stats_data = {
            'count': count,
            'updated_at': str(datetime.datetime.now()),
            'left_today': len(left_members) if old_members else 0,
            'joined_today': len(joined_members) if old_members else 0,
            'left_users': left_users_info # Теперь тут будут имена и фото
        }
        
        with open('data.json', 'w', encoding='utf-8') as f:
            json.dump(stats_data, f, ensure_ascii=False, indent=2)
            
        print(f"Успех! Всего: {count}. Ушло: {stats_data['left_today']}. Пришло: {stats_data['joined_today']}")
    else:
        print(f"Ошибка от ВК: {data}")
        
except Exception as e:
    print(f"Ошибка запроса: {e}")
