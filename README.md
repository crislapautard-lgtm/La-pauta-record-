# LA PAUTA RECORDER

Grabador ligero para Windows con captura de pantalla, micrófono/interfaz y audio del sistema.

## Funciones
- Captura de escritorio y exportación MP4 mediante FFmpeg.
- Selección de entrada de audio y captura Loopback del audio del PC.
- Grabación simultánea de pantalla y fuentes de audio.
- Panel **TikTok LIVE** para transmitir la pantalla directamente a TikTok mediante RTMP/RTMPS.
- Ajustes de resolución, FPS y bitrate para el directo.
- Control de iniciar y detener la transmisión.

## TikTok LIVE
1. Abre **Configurar TikTok LIVE** dentro de La Pauta Recorder.
2. Pulsa **Iniciar sesión oficial en TikTok**. La aplicación abre TikTok en tu navegador.
3. Inicia sesión y completa cualquier verificación directamente en TikTok.
4. Si TikTok ofrece LIVE Producer/RTMP a tu cuenta, copia el servidor RTMP y la clave en el panel.
5. Configura resolución, FPS y bitrate; selecciona opcionalmente un micrófono/interfaz de Windows y pulsa **Iniciar LIVE**.

**Importante:** TikTok no habilita la clave RTMP para todas las cuentas o regiones. Si tu cuenta no muestra servidor y clave, La Pauta no puede generarlos ni saltarse esa restricción. La contraseña de TikTok nunca se introduce ni se guarda en La Pauta. La clave RTMP solo permanece en memoria durante esa sesión y se borra al cerrar el panel.

El panel transmite la pantalla de Windows y, si se indica, una entrada de audio DirectShow. La captura de audio de escritorio/Loopback en la transmisión requiere una integración adicional; la grabación local de audio del PC es independiente.

## Compilación
GitHub Actions compila el ejecutable para Windows 64 bits. El artefacto se publica en Actions como `LaPautaCapture`.
