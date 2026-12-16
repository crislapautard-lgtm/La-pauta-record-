# Notas de avance

## Modificado
- `main.py`: estaba cortado en `stop_recording` (terminaba en `self.de`). Se recuperó el final
  desde el commit 48a28f7 y se conservó el botón flotante "Detener y guardar", que ahora se cierra al detener.

## Probado
- Grabar, detener y crear el MP4 con FFmpeg real: con dos audios, con uno y sin audio.
- La prueba fue en Linux, con pantalla, audio e interfaz simulados.

## Falta
- Probar el .exe en Windows.
- El README anuncia 720p/1080p y 8/15/30 FPS, pero el programa graba a 6 FPS y 35% de escala.

## Siguiente paso
- Unir esta rama a `main` para que GitHub Actions compile el .exe, y probarlo.
