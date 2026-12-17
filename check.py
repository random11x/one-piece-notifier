import json
import os
import re
from decimal import Decimal
from pathlib import Path
from urllib.parse import urljoin
from urllib.request import Request, urlopen
from html.parser import HTMLParser

URL = 'https://tcbonepiecechapters.com/mangas/5/one-piece'
STATE = Path('last_chapter.txt')

class Chapters(HTMLParser):
	def __init__(self):
		super().__init__()
		self.href = None
		self.parts = []
		self.chapters = {}

	def handle_starttag(self, tag, attrs):
		if tag == 'a':
			self.href = dict(attrs).get('href')
			self.parts = []

	def handle_data(self, data):
		if self.href:
			self.parts.append(data)

	def handle_endtag(self, tag):
		if tag == 'a' and self.href:
			match = re.search(r'One\s+Piece\s+Chapter\s+(\d+(?:\.\d+)?)', ' '.join(self.parts), re.I)
			if match:
				self.chapters[Decimal(match[1])] = urljoin(URL, self.href)
			self.href = None

def notify(message):
	webhook = os.getenv('DISCORD_WEBHOOK_URL', '').strip()
	user = os.getenv('DISCORD_USER_ID', '').strip()

	if not webhook:
		raise RuntimeError('DISCORD_WEBHOOK_URL secret is missing.')

	if user in ('@everyone', '@here'):
		prefix = f'{user} '
		mentions = {'parse': ['everyone']}
	elif re.fullmatch(r'role:[0-9]{17,20}', user):
		role = user.split(':', 1)[1]
		prefix = f'<@&{role}> '
		mentions = {'parse': [], 'roles': [role]}
	elif re.fullmatch(r'[0-9]{17,20}', user) and 0 < int(user) < 2**64:
		prefix = f'<@{user}> '
		mentions = {'parse': [], 'users': [user]}
	else:
		prefix = ''
		mentions = {'parse': []}

	payload = {
		'content': prefix + message,
		'allowed_mentions': mentions
	}

	request = Request(
		webhook,
		data=json.dumps(payload).encode('utf-8'),
		headers={
			'Content-Type': 'application/json',
			'User-Agent': 'OnePieceNotifier/1.0'
		},
		method='POST'
	)

	with urlopen(request, timeout=30) as response:
		print(f'Discord notification sent: HTTP {response.status}')

def main():
	request = Request(URL, headers={'User-Agent': 'OnePieceNotifier/1.0'})

	with urlopen(request, timeout=30) as response:
		parser = Chapters()
		parser.feed(response.read().decode('utf-8', errors='replace'))

	if not parser.chapters:
		raise RuntimeError('No chapter links found; site may have changed or blocked access.')

	latest = max(parser.chapters)
	print(f'Latest chapter: {latest}')

	if not STATE.exists():
		notify(f'✅ One Piece alerts enabled! Currently tracking chapter {latest}.')
		STATE.write_text(str(latest) + '\n')
		return

	previous = Decimal(STATE.read_text().strip())

	for chapter in sorted(n for n in parser.chapters if n > previous):
		notify(f'🏴‍☠️ **One Piece Chapter {chapter} is out!**\n<{parser.chapters[chapter]}>')
		STATE.write_text(str(chapter) + '\n')

	if latest <= previous:
		print('No new chapters found.')

if __name__ == '__main__':
	main()
