# Guía de Despliegue en EC2 (Python/FastAPI)

Esta guía te ayudará a desplegar la aplicación FastAPI directamente en una instancia EC2 de AWS.

## 📋 Requisitos Previos en EC2

- Ubuntu 20.04 o superior (o Amazon Linux 2)
- Python 3.8.10 (compatible con versiones 3.8+)
- pip 20.x o superior
- Git
- Nginx (opcional, como reverse proxy)

## 🚀 Paso 1: Preparar la Instancia EC2

### Conectarse a EC2

```bash
ssh -i tu-llave.pem ubuntu@tu-ec2-ip
```

### Verificar Python

```bash
# Verificar versión de Python
python3 --version  # Debe mostrar Python 3.8.10 o superior
pip3 --version      # Debe mostrar 20.x o superior
```

### Instalar Python 3.8 (si no está instalado)

```bash
# Actualizar sistema
sudo apt update && sudo apt upgrade -y

# Instalar Python 3.8 y dependencias
sudo apt install -y python3.8 python3-pip python3-venv build-essential

# Verificar instalación
python3.8 --version
```

### Instalar Nginx (opcional pero recomendado)

```bash
sudo apt install -y nginx
```

## 📦 Paso 2: Clonar y Configurar el Proyecto

### Clonar el repositorio

```bash
cd /home/ubuntu
git clone https://github.com/jagarzon07/auth_api_python.git
cd auth_api_python
```

### Configurar variables de entorno

**Opción A: Crear .env manualmente**

```bash
cat > .env << 'EOF'
# Environment Variables - EC2 Production

NODE_ENV=production
PORT=3000

# SECRETS - IMPORTANTE: Usa tus propios valores seguros
# Genera con: python -c "import secrets; print(secrets.token_urlsafe(32))"
JWT_SECRET=TU_JWT_SECRET_AQUI
REFRESH_TOKEN_SECRET=TU_REFRESH_SECRET_AQUI

# Token Configuration
JWT_EXPIRATION=30m
REFRESH_TOKEN_EXPIRATION=1d

# CORS - IMPORTANTE: Cambia a tu dominio
CORS_ORIGIN=http://tu-dominio.com

# Database
DB_PATH=/home/ubuntu/auth_api_python/database.db
EOF
```

**Opción B: Copiar desde .env.example**

```bash
cp .env.example .env
nano .env  # Editar con tus secrets
```

### Ajustar variables para producción

Edita el archivo `.env` y cambia:

```bash
nano .env
```

**Cambios importantes:**
- `CORS_ORIGIN`: Cambia a tu dominio real (ej: `https://api.tudominio.com`)
- `DB_PATH`: Usa ruta absoluta (ej: `/home/ubuntu/auth_api_python/database.db`)
- Verifica que `NODE_ENV=production`

## 🔨 Paso 3: Instalar Dependencias

### Crear entorno virtual (recomendado)

```bash
python3 -m venv venv
source venv/bin/activate
```

### Instalar dependencias

```bash
pip install -r requirements.txt
```

## ▶️ Paso 4: Ejecutar la Aplicación

### Opción A: Con Uvicorn directo (para pruebas)

```bash
# Ejecutar
uvicorn main:app --host 0.0.0.0 --port 3000
```

### Opción B: Con Gunicorn (recomendado para producción)

```bash
# Instalar gunicorn
pip install gunicorn

# Ejecutar con Gunicorn
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:3000
```

### Opción C: Con Systemd (recomendado para auto-inicio)

```bash
# Crear archivo de servicio
sudo nano /etc/systemd/system/auth-api.service
```

Agregar:

```ini
[Unit]
Description=Auth API FastAPI
After=network.target

[Service]
User=ubuntu
Group=ubuntu
WorkingDirectory=/home/ubuntu/auth_api_python
Environment="PATH=/home/ubuntu/auth_api_python/venv/bin"
ExecStart=/home/ubuntu/auth_api_python/venv/bin/gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:3000
Restart=always

[Install]
WantedBy=multi-user.target
```

Activar servicio:

```bash
# Recargar systemd
sudo systemctl daemon-reload

# Iniciar servicio
sudo systemctl start auth-api

# Habilitar al inicio
sudo systemctl enable auth-api

# Ver logs
sudo journalctl -u auth-api -f

# Ver estado
sudo systemctl status auth-api
```

## 🔧 Paso 5: Configurar Security Groups en AWS

En la consola de AWS, configura el Security Group de tu EC2:

**Reglas de entrada (Inbound Rules):**

| Tipo | Protocolo | Puerto | Origen | Descripción |
|------|-----------|--------|--------|-------------|
| SSH | TCP | 22 | Tu IP | Acceso SSH |
| Custom TCP | TCP | 3000 | 0.0.0.0/0 | API FastAPI |
| HTTP | TCP | 80 | 0.0.0.0/0 | Nginx (opcional) |
| HTTPS | TCP | 443 | 0.0.0.0/0 | Nginx SSL (opcional) |

## 🧪 Paso 6: Verificar que Funciona

```bash
# Desde la EC2
curl http://localhost:3000

# Desde tu máquina local
curl http://tu-ec2-ip:3000

# Probar login
curl -X POST http://tu-ec2-ip:3000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"123456"}'
```

## 🔒 Paso 7: Configurar Nginx como Reverse Proxy (Opcional pero Recomendado)

### Configurar Nginx

```bash
sudo nano /etc/nginx/sites-available/auth-api
```

Agregar:

```nginx
server {
    listen 80;
    server_name tu-dominio.com;  # O tu-ec2-ip

    location / {
        proxy_pass http://localhost:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
    }
}
```

### Activar configuración

```bash
# Crear enlace simbólico
sudo ln -s /etc/nginx/sites-available/auth-api /etc/nginx/sites-enabled/

# Verificar configuración
sudo nginx -t

# Reiniciar Nginx
sudo systemctl restart nginx

# Habilitar al inicio
sudo systemctl enable nginx
```

Ahora puedes acceder en: `http://tu-dominio.com` (puerto 80)

### Configurar SSL con Let's Encrypt (Recomendado)

```bash
# Instalar Certbot
sudo apt install -y certbot python3-certbot-nginx

# Obtener certificado SSL
sudo certbot --nginx -d tu-dominio.com

# Renovación automática (ya configurada)
sudo certbot renew --dry-run
```

## 📊 Paso 8: Monitoreo y Logs

### Ver logs con Systemd

```bash
# Logs en tiempo real
sudo journalctl -u auth-api -f

# Últimas 100 líneas
sudo journalctl -u auth-api -n 100
```

### Ver logs con Gunicorn (si no usas Systemd)

```bash
# Si ejecutas directamente
# Los logs se muestran en stdout/stderr
```

## 🔄 Paso 9: Actualizar la Aplicación

```bash
# Ir al directorio del proyecto
cd /home/ubuntu/auth_api_python

# Detener el servicio
sudo systemctl stop auth-api

# Activar entorno virtual
source venv/bin/activate

# Actualizar código
git pull origin main

# Reinstalar dependencias (si hay cambios)
pip install -r requirements.txt

# Reiniciar servicio
sudo systemctl start auth-api

# Ver logs
sudo journalctl -u auth-api -f
```

## 🛡️ Paso 10: Seguridad Adicional

### Configurar Firewall UFW

```bash
# Habilitar UFW
sudo ufw enable

# Permitir SSH
sudo ufw allow 22

# Permitir HTTP/HTTPS (si usas Nginx)
sudo ufw allow 80
sudo ufw allow 443

# O permitir puerto 3000 directamente
sudo ufw allow 3000

# Ver estado
sudo ufw status
```

### Proteger .env

```bash
# Asegurar permisos del archivo .env
chmod 600 .env

# Verificar que .env no esté en Git
cat .gitignore | grep .env
```

## 📝 Comandos Útiles

```bash
# Ver procesos de Python
ps aux | grep python

# Ver puerto 3000
sudo lsof -i :3000

# Reiniciar EC2
sudo reboot

# Ver uso de disco
df -h

# Ver uso de memoria
free -h

# Ver logs del sistema
sudo journalctl -u nginx -f
```

## 🐛 Troubleshooting

### La aplicación no inicia

```bash
# Verificar logs
sudo journalctl -u auth-api -n 100

# Verificar variables de entorno
cat .env

# Verificar que Python funciona
python3 --version

# Verificar dependencias
pip list
```

### Error de permisos en database

```bash
# Dar permisos al directorio
chmod 755 /home/ubuntu/auth_api_python
chmod 644 /home/ubuntu/auth_api_python/database.db
```

### Puerto 3000 ya en uso

```bash
# Ver qué proceso usa el puerto
sudo lsof -i :3000

# Matar el proceso
sudo kill -9 PID
```

### No se puede conectar desde fuera

1. Verifica Security Groups en AWS
2. Verifica que la app escucha en 0.0.0.0 (no solo localhost)
3. Verifica firewall UFW
4. Verifica que Nginx está configurado correctamente (si lo usas)

### Error de dependencias

```bash
# Limpiar e instalar de nuevo
pip uninstall -r requirements.txt -y
pip install -r requirements.txt
```

## 📚 Recursos Adicionales

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Uvicorn Documentation](https://www.uvicorn.org/)
- [Gunicorn Documentation](https://docs.gunicorn.org/)
- [Nginx Documentation](https://nginx.org/en/docs/)
- [Let's Encrypt](https://letsencrypt.org/)
- [AWS EC2 User Guide](https://docs.aws.amazon.com/ec2/)

## ✅ Checklist de Despliegue

- [ ] EC2 instancia creada y accesible
- [ ] Python 3.8+ instalado
- [ ] Repositorio clonado
- [ ] Archivo .env configurado con secrets seguros
- [ ] CORS_ORIGIN actualizado a tu dominio
- [ ] Dependencias instaladas (`pip install -r requirements.txt`)
- [ ] Aplicación corriendo (uvicorn/gunicorn/systemd)
- [ ] Security Groups configurados
- [ ] Nginx configurado (opcional)
- [ ] SSL configurado (opcional)
- [ ] Systemd configurado para auto-inicio (opcional)
- [ ] Logs funcionando correctamente
- [ ] Endpoints probados y funcionando

## 🎯 Diferencias con la versión NestJS

- **Framework**: FastAPI en lugar de NestJS
- **Base de datos**: SQLite en lugar de sql.js (H2)
- **ORM**: SQLAlchemy en lugar de TypeORM
- **Validación**: Pydantic en lugar de class-validator
- **Password hashing**: passlib/bcrypt (mismo principio)
- **JWT**: python-jose en lugar de @nestjs/jwt
- **Cookies**: FastAPI cookie handling (mismo principio)
- **Usuario por defecto**: Creado en startup event (mismo principio)

La funcionalidad es **100% equivalente** a la versión NestJS.
