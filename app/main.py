from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .config import CORS_ORIGINS
from .database import Base, Note, User, engine, get_db
from .schemas import Credentials, NoteIn, NoteOut, Token
from .security import check_password, create_token, current_user, hash_password

Base.metadata.create_all(engine)

app = FastAPI(title="Notes API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/auth/register", response_model=Token, status_code=201)
def register(data: Credentials, db: Session = Depends(get_db)):
    user = User(username=data.username.lower(), password_hash=hash_password(data.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        raise HTTPException(409, "Такой логин уже занят")
    return Token(access_token=create_token(user.id))


@app.post("/auth/login", response_model=Token)
def login(data: Credentials, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.username == data.username.lower()))
    if not user or not check_password(data.password, user.password_hash):
        raise HTTPException(400, "Неверный логин или пароль")
    return Token(access_token=create_token(user.id))


def own_note(note_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)) -> Note:
    note = db.get(Note, note_id)
    if not note or note.user_id != user.id:
        raise HTTPException(404, "Заметка не найдена")
    return note


@app.get("/notes", response_model=list[NoteOut])
def list_notes(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return db.scalars(select(Note).where(Note.user_id == user.id).order_by(Note.id.desc())).all()


@app.post("/notes", response_model=NoteOut, status_code=201)
def create_note(data: NoteIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    note = Note(user_id=user.id, text=data.text)
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


@app.put("/notes/{note_id}", response_model=NoteOut)
def update_note(data: NoteIn, note: Note = Depends(own_note), db: Session = Depends(get_db)):
    note.text = data.text
    db.commit()
    db.refresh(note)
    return note


@app.delete("/notes/{note_id}", status_code=204)
def delete_note(note: Note = Depends(own_note), db: Session = Depends(get_db)):
    db.delete(note)
    db.commit()
