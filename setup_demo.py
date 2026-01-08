#!/usr/bin/env python3
"""Setup demo data for Team Mood Management system."""

import requests
import json
from datetime import datetime

API_BASE = 'http://localhost:5000'

def create_team_member(team_id, name, email):
    """Create a team member."""
    response = requests.post(
        f'{API_BASE}/api/admin/team-members',
        json={
            'team_id': team_id,
            'user_id': f'user-{name.lower()}',
            'name': name,
            'email': email
        }
    )
    return response.json()

def submit_mood(member_id, emoji):
    """Submit a mood check-in."""
    response = requests.post(
        f'{API_BASE}/api/mood/checkin',
        json={
            'team_member_id': member_id,
            'emoji': emoji,
            'timestamp': datetime.now().isoformat()
        }
    )
    return response.json()

def get_dashboard(team_id):
    """Get dashboard data."""
    response = requests.get(f'{API_BASE}/api/dashboard/{team_id}')
    return response.json()

if __name__ == '__main__':
    print('\n' + '='*70)
    print('  Team Mood Management - Demo Setup')
    print('='*70 + '\n')

    team_id = 'team-1'
    
    # Create team members
    print('Creating team members...')
    members = [
        ('Alice', 'alice@example.com'),
        ('Bob', 'bob@example.com'),
        ('Charlie', 'charlie@example.com'),
    ]
    
    member_ids = []
    for name, email in members:
        result = create_team_member(team_id, name, email)
        if result.get('success'):
            member_id = result['data']['id']
            member_ids.append(member_id)
            print(f'  ✓ Created {name} ({member_id})')
        else:
            print(f'  ✗ Failed to create {name}: {result.get("error")}')
    
    # Submit moods
    print('\nSubmitting moods...')
    moods = ['😄', '🙂', '😐']
    for member_id, (name, _), mood in zip(member_ids, members, moods):
        result = submit_mood(member_id, mood)
        if result.get('success'):
            print(f'  ✓ {name} submitted mood {mood}')
        else:
            print(f'  ✗ Failed to submit mood for {name}: {result.get("error")}')
    
    # Get dashboard
    print('\nFetching dashboard...')
    result = get_dashboard(team_id)
    if result.get('success'):
        data = result['data']
        stats = data['today_stats']
        print(f'  Team Average: {stats["average_emoji"]} ({stats["average_numeric"]:.1f})')
        print(f'  Submissions: {stats["total_submissions"]}/{stats["total_team_members"]}')
        print(f'  Members below threshold: {stats["below_threshold_count"]}')
    
    print('\n' + '='*70)
    print('  Demo setup complete!')
    print('  Open http://localhost:8080 in your browser')
    print('='*70 + '\n')
