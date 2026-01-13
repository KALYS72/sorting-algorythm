import csv
from itertools import groupby
from operator import itemgetter
from datetime import datetime
from functools import reduce

def get_events(file_name):
    events = []
    with open(file_name, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            dt_str = f"{row['date']} {row['time']}"
            dt = datetime.strptime(dt_str, "%Y-%m-%d %H:%M")
            ts = dt.timestamp()
            new_row = row.copy()
            new_row['datetime'] = dt
            del new_row['date']
            del new_row['time']
            events.append(new_row)
        events.sort(key=lambda x: (x['user'], x['datetime']))
    return events


def sort_users(report_events):
    users = {}
    for user, user_events in groupby(report_events, key=itemgetter('user')):
        users[user] = {
            'active_session': False,
            'login': 0,
            'logout': 0,
            'click': 0
        }
        stats = users[user]
        for event in user_events:
            if event['action'] == 'login':
                if not stats['active_session']:
                    stats['active_session'] = True
                    stats['login'] += 1
            elif event['action'] == 'logout':
                if stats['active_session']:
                    stats['active_session'] = False
                    stats['logout'] += 1
            elif event['action'] == 'click':
                if stats['active_session']:
                    stats['click'] += 1
    return users


def get_report(file_name):
    events = get_events(file_name)
    users = sort_users(events)
    user_activity_lines = []
    for user, stats in users.items():
        total_events = stats['login'] + stats['logout'] + stats['click']
        completed = stats['logout']
        incomplete = stats['login'] - stats['logout']
        user_activity_lines.append(
            f"- {user}: {total_events} events ({stats['login']} sessions: {completed} completed, {incomplete} incomplete)"
        )
        stats['total'] = total_events

    total_events = reduce(lambda acc, user_stats: acc + user_stats['login'] + user_stats['logout'] + user_stats['click'],users.values(),0)
    total_login = reduce(lambda acc, user_stats: acc + user_stats['login'], users.values(), 0)
    total_logout = reduce(lambda acc, user_stats: acc + user_stats['logout'], users.values(), 0)
    total_click = reduce(lambda acc, user_stats: acc + user_stats['click'], users.values(), 0)

    top_users = sorted(users.items(), key=lambda x: x[1]['total'], reverse=True)
    scoreboard = []
    rank = 1
    for username, stats in top_users:
        scoreboard.append(f"{rank}. {username} - {stats['total']} events")
        rank += 1

    report = f"""
===== REPORT =====

Total events: {total_events}

Users Activity:
{chr(10).join(user_activity_lines)} 

Actions summary:
- login: {total_login}
- click: {total_click}
- logout: {total_logout}

Top users:
{chr(10).join(scoreboard)}
"""
    return report
    
print(get_report("events.csv"))
