"""
Stagebound Relaxed Classic Retro Soundtrack
"""
import math
import os
import struct
import tempfile
import threading
import wave

_MUTED = False
_CURRENT_TRACK = None
_LOCK = threading.Lock()
_TEMP_DIR = tempfile.gettempdir()


def set_muted(muted):
	global _MUTED
	_MUTED = bool(muted)
	if _MUTED:
		stop_audio()
	elif _CURRENT_TRACK:
		_play_track(_CURRENT_TRACK, force=True)


def stop_audio():
	try:
		import winsound
		winsound.PlaySound(None, winsound.SND_PURGE)
	except Exception:
		pass


def _hz(note):
	if note is None:
		return 0.0
	return 440.0 * (2.0 ** ((note - 69) / 12.0))


def _render_retro_wav(filename, melody, bass, step_sec=0.25):
	path = os.path.join(_TEMP_DIR, filename)
	sr = 22050
	steps = max(len(melody), len(bass))
	step_samples = int(sr * step_sec)
	buf = bytearray()

	for s in range(steps):
		f_m = _hz(melody[s % len(melody)])
		f_b = _hz(bass[s % len(bass)])

		for i in range(step_samples):
			pos = i / max(1, step_samples)
			t = (s * step_samples + i) / sr

			# Smooth fade-in and fade-out on every note so there are zero clicks
			env = math.sin(min(1.0, pos * 14.0) * (math.pi / 2.0)) * (1.0 - 0.55 * pos)

			# Soft retro pulse-triangle hybrid lead (warm & classic, not harsh)
			lead = 0.0
			if f_m > 0:
				p = (f_m * t) % 1.0
				soft_sq = math.tanh(2.4 * math.sin(2.0 * math.pi * p))
				lead = soft_sq * env * 0.22

			# Warm triangle bass
			sub = 0.0
			if f_b > 0:
				bp = (f_b * t) % 1.0
				tri = 4.0 * abs(bp - 0.5) - 1.0
				b_env = math.sin(min(1.0, pos * 14.0) * (math.pi / 2.0)) * (1.0 - 0.35 * pos)
				sub = tri * b_env * 0.26

			sample = max(-32767, min(32767, int((lead + sub) * 22000)))
			buf.extend(struct.pack('<h', sample))

	with wave.open(path, 'wb') as wf:
		wf.setnchannels(1)
		wf.setsampwidth(2)
		wf.setframerate(sr)
		wf.writeframes(bytes(buf))
	return path


def _play_track(track_name, force=False):
	global _CURRENT_TRACK
	with _LOCK:
		if not force and _CURRENT_TRACK == track_name:
			return
		_CURRENT_TRACK = track_name
		if _MUTED:
			return
		try:
			import winsound
			if track_name == 'menu':
				wav = _render_retro_wav(
					'sb_retro_calm_menu.wav',
					(60, 64, 67, 72, 71, 67, 64, None, 62, 65, 69, 74, 72, 69, 67, None),
					(48, 48, 55, 55, 48, 48, 55, 55, 50, 50, 57, 57, 43, 43, 55, 55),
					step_sec=0.27,
				)
			elif track_name == 'boss':
				wav = _render_retro_wav(
					'sb_retro_calm_boss.wav',
					(57, 60, 59, 57, 62, 60, 59, 55, 57, 64, 62, 60, 59, 60, 57, None),
					(45, 45, 43, 43, 41, 41, 40, 40, 45, 45, 43, 43, 41, 40, 38, 40),
					step_sec=0.21,
				)
			else:
				wav = _render_retro_wav(
					'sb_retro_calm_game.wav',
					(64, 67, 69, 72, 71, 69, 67, None, 62, 65, 67, 71, 69, 67, 64, None),
					(48, 55, 48, 55, 45, 52, 45, 52, 41, 48, 41, 48, 43, 50, 43, 50),
					step_sec=0.24,
				)
			winsound.PlaySound(wav, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_LOOP)
		except Exception:
			pass


def play_menu_music():
	_play_track('menu')


def play_game_music():
	_play_track('game')


def play_boss_music():
	_play_track('boss')
