from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from typing import Optional

# Импортируем данные из main
from main import (
    users, favorites, categories,
    get_or_create_user, get_user_favorites, get_favorite,
    UserFavorite, get_user, get_recipe
)

router = APIRouter(prefix="/user", tags=["user"])
templates = Jinja2Templates(directory="templates")

@router.get("/profile", response_class=HTMLResponse)
async def user_profile(request: Request, username: str = "test_user"):
    """Профиль пользователя"""
    user = get_or_create_user(username)
    user_favorites = get_user_favorites(user.id)
    
    return templates.TemplateResponse(
        "user/profile.html",
        {
            "request": request,
            "user": user,
            "favorites": user_favorites,
            "categories": categories
        }
    )

@router.post("/favorites/add")
async def add_favorite(request: Request, recipe_id: int = Form(...), username: str = Form("test_user")):
    """Добавление в избранное"""
    user = get_or_create_user(username)
    
    # Проверяем, нет ли уже в избранном
    if not get_favorite(user.id, recipe_id):
        favorites.append(UserFavorite(user.id, recipe_id))
    
    return RedirectResponse(url=f"/recipe/{recipe_id}", status_code=303)

@router.post("/favorites/remove/{recipe_id}")
async def remove_favorite(request: Request, recipe_id: int, username: str = Form("test_user")):
    """Удаление из избранного"""
    user = get_or_create_user(username)
    
    # Ищем и удаляем
    for i, fav in enumerate(favorites):
        if fav.user_id == user.id and fav.recipe_id == recipe_id:
            favorites.pop(i)
            break
    
    return RedirectResponse(url="/user/profile", status_code=303)

@router.post("/favorites/rate/{recipe_id}")
async def rate_recipe(
    request: Request, 
    recipe_id: int, 
    rating: int = Form(...),
    username: str = Form("test_user")
):
    """Оценка рецепта"""
    user = get_or_create_user(username)
    fav = get_favorite(user.id, recipe_id)
    if fav:
        fav.rating = rating
    
    return RedirectResponse(url="/user/profile", status_code=303)