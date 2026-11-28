"""Ledgebound - Never-Ending Vertical Climber by Muhammad Ali (60 FPS)"""
import json
import math
import os
import random
import sys

_APP_DIR = os.path.dirname(os.path.abspath(__file__))
if _APP_DIR not in sys.path:
	sys.path.insert(0, _APP_DIR)

try:
	import pygame
except ImportError:
	pygame = None

try:
	from game_audio import play_game_music, play_menu_music, stop_audio
except Exception:
	def play_game_music(): pass
	def play_menu_music(): pass
	def stop_audio(): pass

WIDTH, HEIGHT = 540, 720
FPS = 60
SAVE_FILE = os.path.join(_APP_DIR, 'ledgebound_save.json')


def load_best_score():
	try:
		with open(SAVE_FILE, 'r', encoding='utf-8') as f:
			return int(json.load(f).get('best', 0))
	except Exception:
		return 0


def save_best_score(score):
	try:
		with open(SAVE_FILE, 'w', encoding='utf-8') as f:
			json.dump({'best': int(score)}, f)
	except Exception:
		pass


def run_ledgebound():
	if pygame is None:
		print('pygame-ce is not installed! Run: pip install pygame-ce')
		return
	pygame.init()
	screen = pygame.display.set_mode((WIDTH, HEIGHT))
	pygame.display.set_caption('Ledgebound - Never-Ending Tower Climb by Muhammad Ali')
	clock = pygame.time.Clock()
	font_big = pygame.font.SysFont('Segoe UI', 34, bold=True)
	font_hud = pygame.font.SysFont('Segoe UI', 18, bold=True)
	font_small = pygame.font.SysFont('Segoe UI', 14, bold=True)
	best_score = load_best_score()
	state = 'menu'
	px, py, vx, vy = WIDTH // 2 - 16, HEIGHT - 120, 0.0, 0.0
	jetpack_timer = 0
	score = 0
	coins = 0
	ledges = []
	items = []
	meteors = []

	def spawn_ledge(y_pos, force_solid=False):
		lw = random.randint(82, 128)
		lx = random.randint(24, WIDTH - lw - 24)
		kind = 'solid' if force_solid else random.choices(('solid', 'moving', 'crumble'), weights=(62, 22, 16))[0]
		ledges.append({'x': float(lx), 'y': float(y_pos), 'w': lw, 'h': 16, 'kind': kind, 'vx': random.choice((-2.2, 2.2)) if kind == 'moving' else 0.0, 'broken': False})
		if not force_solid and random.random() < 0.36:
			ikind = random.choices(('coin', 'spring', 'jetpack'), weights=(65, 25, 10))[0]
			items.append({'x': lx + lw // 2, 'y': y_pos - 18, 'kind': ikind})

	def reset_climb():
		nonlocal px, py, vx, vy, jetpack_timer, score, coins, ledges, items, meteors, state
		px, py, vx, vy = float(WIDTH // 2 - 16), float(HEIGHT - 120), 0.0, -11.0
		jetpack_timer, score, coins = 0, 0, 0
		ledges, items, meteors = [], [], []
		ledges.append({'x': 40.0, 'y': float(HEIGHT - 44), 'w': WIDTH - 80, 'h': 22, 'kind': 'solid', 'vx': 0.0, 'broken': False})
		cur_y = HEIGHT - 130
		while cur_y > -120:
			spawn_ledge(cur_y, force_solid=(cur_y > HEIGHT - 260))
			cur_y -= random.randint(74, 96)
		state = 'play'
		play_game_music()

	play_menu_music()
	running = True
	while running:
		clock.tick(FPS)
		for event in pygame.event.get():
			if event.type == pygame.QUIT:
				running = False
			elif event.type == pygame.KEYDOWN:
				if event.key == pygame.K_ESCAPE:
					if state == 'play':
						state = 'menu'
						play_menu_music()
					else:
						running = False
				elif event.key in (pygame.K_RETURN, pygame.K_SPACE) and state != 'play':
					reset_climb()
			elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and state != 'play':
				reset_climb()
		if state == 'play':
			keys = pygame.key.get_pressed()
			move = 0.0
			if keys[pygame.K_a] or keys[pygame.K_LEFT]:
				move -= 6.2
			if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
				move += 6.2
			vx = move
			px += vx
			if px < -24:
				px = WIDTH - 8
			elif px > WIDTH - 8:
				px = -24
			if jetpack_timer > 0:
				jetpack_timer -= 1
				vy = -13.5
			else:
				vy += 0.44
			prev_bottom = py + 42
			py += vy
			for l in ledges:
				if l['kind'] == 'moving':
					l['x'] += l['vx']
					if l['x'] <= 16 or l['x'] + l['w'] >= WIDTH - 16:
						l['vx'] *= -1
				if vy > 0 and not l['broken']:
					if l['x'] - 22 <= px <= l['x'] + l['w'] - 8 and prev_bottom <= l['y'] + 6 and py + 42 >= l['y']:
						if l['kind'] == 'crumble':
							l['broken'] = True
						else:
							vy = -11.8
			for it in list(items):
				if abs((px + 16) - it['x']) < 28 and abs((py + 21) - it['y']) < 28:
					if it['kind'] == 'coin':
						coins += 1
						score += 25
					elif it['kind'] == 'spring':
						vy = -18.5
					elif it['kind'] == 'jetpack':
						jetpack_timer = 135
					items.remove(it)
			if random.random() < min(0.012 + score * 0.000002, 0.035) and jetpack_timer == 0:
				meteors.append({'x': float(random.randint(30, WIDTH - 30)), 'y': -24.0, 'vy': random.uniform(4.5, 7.2)})
			for m in list(meteors):
				m['y'] += m['vy']
				if m['y'] > HEIGHT + 40:
					meteors.remove(m)
				elif abs((px + 16) - m['x']) < 22 and abs((py + 21) - m['y']) < 24 and jetpack_timer == 0:
					py = HEIGHT + 100
			if py < HEIGHT * 0.42:
				shift = HEIGHT * 0.42 - py
				py = HEIGHT * 0.42
				score += int(shift * 0.35)
				for l in ledges:
					l['y'] += shift
				for it in items:
					it['y'] += shift
				for m in meteors:
					m['y'] += shift
			ledges = [l for l in ledges if l['y'] < HEIGHT + 30]
			items = [it for it in items if it['y'] < HEIGHT + 30]
			top_y = min(l['y'] for l in ledges) if ledges else HEIGHT - 100
			while top_y > -120:
				top_y -= random.randint(74, 96)
				spawn_ledge(top_y)
			if py > HEIGHT + 45:
				if score > best_score:
					best_score = score
					save_best_score(best_score)
				state = 'gameover'
				play_menu_music()
		screen.fill((13, 19, 34))
		for sy in range(0, HEIGHT, 48):
			pygame.draw.line(screen, (20, 30, 52), (0, sy), (WIDTH, sy), 1)
		if state == 'menu':
			t1 = font_big.render('LEDGEBOUND', True, (255, 233, 166))
			t2 = font_hud.render('NEVER-ENDING VERTICAL CLIMB', True, (168, 236, 241))
			t3 = font_hud.render(f'BEST HEIGHT SCORE: {best_score}', True, (158, 255, 200))
			t4 = font_hud.render('Press SPACE or Click to Climb!', True, (255, 244, 214))
			t5 = font_small.render('A/D or Left/Right: Steer  |  Esc: Exit', True, (190, 204, 224))
			screen.blit(t1, (WIDTH // 2 - t1.get_width() // 2, 180))
			screen.blit(t2, (WIDTH // 2 - t2.get_width() // 2, 232))
			screen.blit(t3, (WIDTH // 2 - t3.get_width() // 2, 295))
			screen.blit(t4, (WIDTH // 2 - t4.get_width() // 2, 375))
			screen.blit(t5, (WIDTH // 2 - t5.get_width() // 2, 430))
		else:
			for l in ledges:
				if l['broken']:
					continue
				lcol = (131, 199, 149) if l['kind'] == 'solid' else ((92, 200, 255) if l['kind'] == 'moving' else (245, 187, 89))
				pygame.draw.rect(screen, lcol, (int(l['x']), int(l['y']), l['w'], l['h']), border_radius=5)
			for it in items:
				icol = (255, 215, 80) if it['kind'] == 'coin' else ((127, 255, 127) if it['kind'] == 'spring' else (255, 110, 75))
				pygame.draw.circle(screen, icol, (int(it['x']), int(it['y'])), 9)
			for m in meteors:
				pygame.draw.circle(screen, (232, 75, 95), (int(m['x']), int(m['y'])), 12)
			pygame.draw.rect(screen, (77, 184, 255), (int(px), int(py), 32, 42), border_radius=6)
			pygame.draw.circle(screen, (255, 245, 210), (int(px + 22), int(py + 14)), 4)
			if jetpack_timer > 0:
				pygame.draw.polygon(screen, (255, 165, 50), [(int(px + 6), int(py + 42)), (int(px + 16), int(py + 62)), (int(px + 26), int(py + 42))])
			screen.blit(font_hud.render(f'HEIGHT: {score}   COINS: {coins}', True, (255, 233, 166)), (14, 12))
			screen.blit(font_small.render(f'BEST: {best_score}', True, (158, 255, 200)), (14, 38))
			if state == 'gameover':
				pygame.draw.rect(screen, (16, 24, 39), (60, 240, WIDTH - 120, 190))
				pygame.draw.rect(screen, (216, 173, 93), (60, 240, WIDTH - 120, 190), 3)
				g1 = font_big.render('YOU LOST!', True, (255, 110, 120))
				g2 = font_hud.render(f'Height: {score}  |  Best: {best_score}', True, (255, 233, 166))
				g3 = font_hud.render('Press SPACE or Click to Climb Again', True, (158, 255, 200))
				screen.blit(g1, (WIDTH // 2 - g1.get_width() // 2, 260))
				screen.blit(g2, (WIDTH // 2 - g2.get_width() // 2, 315))
				screen.blit(g3, (WIDTH // 2 - g3.get_width() // 2, 365))
		pygame.display.flip()
	stop_audio()
	pygame.quit()


if __name__ == '__main__':
	run_ledgebound()
