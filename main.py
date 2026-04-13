from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from models import UserLogin, UserInDB, TokenData
from auth import hashPassword, verifyPassword, createToken, verifyToken, createToken



db: dict[str, UserInDB] = {
    "LP@email.com": UserInDB(
        name="Luis Pablo",
        email="LP@email.com",
        hashedPwd=hashPassword("labubu24"),
        isAdmin=False,
    ),
    "admin@email.com": UserInDB(
        name="Eduardo",
        email="admin@email.com",
        hashedPwd=hashPassword("soyADMIN"),
        isAdmin=True,
    ),
}

header = HTTPBearer()


#rutas: 
app = FastAPI()

#debug
@app.get("/health")  
def health():
    return {"message":"healthy"}

@app.get("/users")  
def list_users():
    data = [{"name": u.name,
             "mail": u.email,
            "pwd": u.hashedPwd,
            "isAdmin": u.isAdmin}
            for u in db.values()]
    return data

@app.post("/login")
def login(body: UserLogin):
    user = db.get(body.email)
    if not user or not verifyPassword(body.password, user.hashedPwd):
        raise HTTPException(status_code=401, detail="Credenciales incorrectas")

    token = createToken({"sub": user.email, "isAdmin": user.isAdmin})
    return {"access_token": token}

@app.get("/greeting")
def greeting(credentials: HTTPAuthorizationCredentials = Depends(header)):
    token = credentials.credentials
    payload = verifyToken(token) #Modelo Token: email y isAdmin

    if not payload:
        raise HTTPException(status_code=401, detail="Token Inválido")

    user = db.get(payload.email)
    return {"message": f"Hola {user.name}"}

@app.get("/greetingAdmin")
def admin_panel(credentials: HTTPAuthorizationCredentials = Depends(header)):
    token = credentials.credentials
    payload = verifyToken(token) #email y isAdmin

    if not payload:
        raise HTTPException(status_code=401, detail="Token inválido")

    user = db.get(payload.email)

    if not user.isAdmin:
        raise HTTPException(status_code=403, detail="No eres admin")

    return {"message": f"SALUDOS ADMINISTRADOR {user.name}!!!!"}