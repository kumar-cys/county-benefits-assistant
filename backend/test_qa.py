import httpx
client=httpx.Client()
questions=['What is the income limit for a household of one?', 'What documents do I need to apply for benefits?', 'How long does it take to review my application?', 'How much is the monthly benefit?', 'Can I receive this benefit while living outside the country?']
for q in questions:
    print('Q:', q)
    try:
        print('A:', client.post('http://localhost:8000/ask', json={'question':q, 'session_id':'test-1'}, timeout=30.0).json())
    except Exception as e:
        print('Error:', e)
