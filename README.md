# Auth API - Python (FastAPI)

Authentication API with JWT and Refresh Tokens, compatible with Python 3.8.10.

## Features

- ✅ JWT Authentication with access tokens
- ✅ Refresh tokens for extended sessions
- ✅ Secure password hashing with bcrypt
- ✅ SQLite database (similar to H2)
- ✅ Cookie-based authentication (httpOnly, secure, sameSite)
- ✅ CORS configuration
- ✅ Pydantic validation
- ✅ Role-based access control (admin, analista)
- ✅ Default users created automatically
- ✅ Compatible with Python 3.8.10

## Requirements

- **Python 3.8.10** (or 3.8+)
- pip

## Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
# Edit .env with your secrets
```

## Environment Variables

Required environment variables in `.env`:

```env
NODE_ENV=production
PORT=3000

# REQUIRED: JWT Secrets - Generate strong random values
JWT_SECRET=your-secure-random-string
REFRESH_TOKEN_SECRET=your-different-secure-random-string

# Token expiration times
JWT_EXPIRATION=30m
REFRESH_TOKEN_EXPIRATION=1d

# CORS configuration
CORS_ORIGIN=http://localhost:3000

# Database path
DB_PATH=database.db
```

Generate secrets with:
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

## Running the Application

### Development

```bash
python main.py
```

### Production

```bash
uvicorn main:app --host 0.0.0.0 --port 3000
```

### Docker

```bash
# Build
docker build -t auth-api-python .

# Run
docker run -p 3000:3000 --env-file .env auth-api-python
```

## API Endpoints

### POST /auth/login
Login with username and password.

**Request:**
```json
{
  "username": "admin",
  "password": "123456"
}
```

**Response:**
```json
{
  "accessToken": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refreshToken": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "id": 1,
    "name": "Administrator",
    "username": "admin",
    "role": "admin",
    "createdAt": "2024-04-20T00:00:00",
    "updatedAt": "2024-04-20T00:00:00"
  }
}
```

### POST /auth/refresh
Refresh access token using refresh token from cookie.

**Response:**
```json
{
  "accessToken": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

### POST /auth/logout
Logout by removing refresh token and clearing cookies.

**Response:**
```json
{
  "message": "Logged out successfully"
}
```

### GET /auth/auth
Validate if the user is authenticated. Useful for Nginx auth_request.

**Response:**
```json
{
  "authenticated": true,
  "user": {
    "id": 1,
    "name": "Administrator",
    "username": "admin",
    "role": "admin"
  }
}
```

## Default Users

Two default users are created automatically on startup:

### Admin User
- **Username:** admin
- **Password:** 123456
- **Role:** admin

### Analyst User
- **Username:** analista
- **Password:** 123456
- **Role:** analista

⚠️ **Important:** Change these passwords in production!

### Roles

- **admin**: Full administrative access
- **analista**: Limited access for analysis operations

## Project Structure

```
auth_python/
├── app/
│   ├── core/
│   │   ├── config.py          # Environment configuration
│   │   └── database.py         # Database setup
│   ├── models/
│   │   └── user.py             # User model
│   ├── schemas/
│   │   └── auth.py             # Pydantic schemas
│   ├── services/
│   │   └── auth_service.py     # Authentication logic
│   └── routers/
│       └── auth.py             # API endpoints
├── main.py                     # Application entry point
├── requirements.txt             # Python dependencies
├── Dockerfile                  # Docker configuration
└── .env.example                # Environment variables template
```

## Security

- Passwords are hashed using bcrypt
- JWT tokens use HS256 algorithm
- Cookies are httpOnly, secure (in production), and sameSite=strict
- Environment variables are validated on startup
- No hardcoded secrets

## Deployment on EC2

See [EC2_DEPLOYMENT.md](EC2_DEPLOYMENT.md) for detailed deployment instructions.

## License

MIT
