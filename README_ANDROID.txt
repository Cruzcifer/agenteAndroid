AGENTE DE TRADING MACRO PRO - DESPLIEGUE CLOUD + ANDROID
========================================================

QUÉ INCLUYE ESTA EDICIÓN
- Interfaz adaptable a pantallas pequeñas.
- Aplicación web con manifiesto PWA, iconos y registro de service worker.
- Proxy Nginx para servir la aplicación por HTTPS desde el hosting.
- Pantalla de acceso con contraseña APP_PASSWORD.
- SQLite configurado para usar un disco persistente (/var/data).
- Blueprint render.yaml para desplegar en Render usando Docker.
- Se conserva el motor de análisis del dashboard v3.14; no se añade ejecución automática de órdenes.

DESPLIEGUE EN RENDER
1. Rota/revoca las claves API que estaban en el .env compartido anteriormente.
2. Crea un repositorio PRIVADO en GitHub y sube el contenido de esta carpeta. No subas .env.
3. En Render, crea un Blueprint nuevo y conecta ese repositorio privado.
4. Render leerá render.yaml y creará el servicio Docker con disco persistente.
5. En el panel del servicio, define los secretos nuevos: NEWS_API_KEY, GROQ_API_KEY,
   FMP_API_KEY y TWELVE_DATA_API_KEY. APP_PASSWORD se genera inicialmente, pero
   cámbiala por una contraseña larga y única desde Environment.
6. Espera a que termine el build y abre la URL HTTPS *.onrender.com.
7. Comprueba el login, las cotizaciones, el Radar y que el Diario conserva registros
   después de reiniciar/redeployar el servicio.

RECURSOS Y COSTOS
- El blueprint usa instancia Standard y disco persistente de 1 GB para alojar
  dependencias de Python/FinBERT y mantener SQLite. Render cobra por estos recursos;
  revisa el precio vigente antes de confirmar el despliegue.
- El primer arranque puede tardar mientras FinBERT descarga su modelo.
- No se ha publicado el servicio ni se ha conectado una cuenta de hosting desde aquí.

INSTALAR EN ANDROID
1. Abre la URL HTTPS del servicio en Google Chrome.
2. Menú ⋮ > "Instalar aplicación" o "Añadir a pantalla de inicio".
3. Confirma. Se crea un icono que abre el panel en modo aplicación.
- La aplicación requiere internet; el service worker no almacena datos de mercado
  ni permite operar sin conexión.

SEGURIDAD Y OPERACIÓN
- Mantén el repositorio privado y no compartas la contraseña.
- Las claves API van solo en Environment/Secrets del hosting, nunca en Git.
- Activa autenticación de dos factores en GitHub y Render.
- La base SQLite queda en /var/data. Descarga copias de seguridad periódicas.
- APP_PASSWORD protege el panel; usa una contraseña aleatoria larga.
- No se conecta a XTB ni envía órdenes. El análisis continúa siendo manual.

EJECUCIÓN LOCAL CON DOCKER
  docker build -t macro-pro .
  docker run --rm -p 10000:10000 -e APP_PASSWORD='una-clave-larga' \
    -v macro-data:/var/data macro-pro
Luego abre http://localhost:10000.
