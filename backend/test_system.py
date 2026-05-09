#!/usr/bin/env python3
"""
Comprehensive test suite for the Voice AI Agent backend.
Make sure the backend server is running before executing:
    python main.py
Then in a separate terminal:
    python test_system.py
"""

import requests
import json
import sys

BASE_URL = 'http://localhost:5000/api'
PASS = '✅'
FAIL = '❌'
results = []


def check(name, condition, detail=''):
    status = PASS if condition else FAIL
    results.append(condition)
    print(f"  {status} {name}" + (f" — {detail}" if detail else ''))


def section(title):
    print(f"\n{'='*55}")
    print(f"  {title}")
    print('='*55)


# ------------------------------------------------------------------ #
#  1. Health check                                                     #
# ------------------------------------------------------------------ #
section('1. Health Check')
try:
    r = requests.get(f'{BASE_URL}/health', timeout=5)
    check('Server reachable', r.status_code == 200)
    check('Status ok', r.json().get('status') == 'ok')
except Exception as e:
    print(f"  {FAIL} Cannot reach server: {e}")
    print("\nMake sure the backend is running:  python main.py")
    sys.exit(1)


# ------------------------------------------------------------------ #
#  2. Todos — CRUD                                                     #
# ------------------------------------------------------------------ #
section('2. Todos CRUD')

# Create
r = requests.post(f'{BASE_URL}/process-text', json={'text': 'Add a high priority task: write unit tests'})
check('Add todo via agent', r.status_code == 200 and r.json().get('success'))

r = requests.post(f'{BASE_URL}/process-text', json={'text': 'Add task: buy milk'})
check('Add second todo', r.status_code == 200 and r.json().get('success'))

# Read
r = requests.get(f'{BASE_URL}/todos')
check('GET /todos returns success', r.status_code == 200 and r.json().get('success'))
todos = r.json().get('todos', [])
check('At least 2 todos exist', len(todos) >= 2, f"found {len(todos)}")

# IDs are unique
ids = [t['id'] for t in todos]
check('All todo IDs are unique', len(ids) == len(set(ids)))

# Toggle complete via REST
if todos:
    tid = todos[-1]['id']
    r = requests.patch(f'{BASE_URL}/todos/{tid}/complete', json={'completed': True})
    check('PATCH toggle complete', r.status_code == 200 and r.json().get('success'))

    # Verify
    r = requests.get(f'{BASE_URL}/todos')
    updated = next((t for t in r.json()['todos'] if t['id'] == tid), None)
    check('Todo marked completed', updated and updated['completed'] is True)

# Delete via REST
if todos:
    tid = todos[0]['id']
    r = requests.delete(f'{BASE_URL}/todos/{tid}')
    check('DELETE todo', r.status_code == 200 and r.json().get('success'))

    r = requests.get(f'{BASE_URL}/todos')
    remaining_ids = [t['id'] for t in r.json().get('todos', [])]
    check('Deleted todo no longer present', tid not in remaining_ids)


# ------------------------------------------------------------------ #
#  3. Memory                                                           #
# ------------------------------------------------------------------ #
section('3. Memory System')

r = requests.post(f'{BASE_URL}/process-text', json={'text': 'Remember that I prefer dark mode'})
check('Store memory via agent', r.status_code == 200 and r.json().get('success'))

r = requests.get(f'{BASE_URL}/memories')
check('GET /memories returns success', r.status_code == 200 and r.json().get('success'))
memories = r.json().get('memories', [])
check('At least one memory stored', len(memories) >= 1, f"found {len(memories)}")

# Memory IDs unique
mem_ids = [m['id'] for m in memories]
check('All memory IDs are unique', len(mem_ids) == len(set(mem_ids)))


# ------------------------------------------------------------------ #
#  4. Text processing                                                  #
# ------------------------------------------------------------------ #
section('4. Text Processing')

r = requests.post(f'{BASE_URL}/process-text', json={'text': 'Show me all my todos'})
check('List todos via agent', r.status_code == 200 and r.json().get('success'))
check('Response is non-empty', bool(r.json().get('response', '').strip()))

r = requests.post(f'{BASE_URL}/process-text', json={'text': ''})
check('Empty input returns 400', r.status_code == 400)

r = requests.post(f'{BASE_URL}/process-text', json={'text': 'x' * 2001})
check('Oversized input returns 400', r.status_code == 400)


# ------------------------------------------------------------------ #
#  5. Text-to-speech                                                   #
# ------------------------------------------------------------------ #
section('5. Text-to-Speech')

r = requests.post(f'{BASE_URL}/text-to-speech', json={'text': 'Hello, this is a test.'})
check('TTS returns success', r.status_code == 200 and r.json().get('success'))
audio = r.json().get('audio', '')
check('Audio base64 is non-empty', len(audio) > 100)

r = requests.post(f'{BASE_URL}/text-to-speech', json={'text': ''})
check('Empty TTS input returns 400', r.status_code == 400)


# ------------------------------------------------------------------ #
#  Summary                                                             #
# ------------------------------------------------------------------ #
section('Summary')
passed = sum(results)
total = len(results)
print(f"  {passed}/{total} tests passed")
if passed == total:
    print(f"\n  {PASS} All tests passed!")
else:
    failed = total - passed
    print(f"\n  {FAIL} {failed} test(s) failed.")
    sys.exit(1)
