from fastapi import APIRouter, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from typing import Optional

# Импортируем данные из main (понадобятся глобальные переменные)
from main import recipes, categories, get_recipe, next_recipe_id, Recipe

router = APIRouter(prefix="/admin", tags=["admin"])
templates = Jinja2Templates(directory="templates")

@router.get("/dashboard", response_class=HTMLResponse)
async def admin_dashboard(request: Request):
    """Панель управления"""
    return templates.TemplateResponse(
        "admin/dashboard.html",
        {"request": request, "recipes": recipes, "categories": categories}
    )

@router.get("/recipes/new", response_class=HTMLResponse)
async def new_recipe_form(request: Request):
    """Форма создания рецепта"""
    return templates.TemplateResponse(
        "admin/recipe_form.html",
        {"request": request, "categories": categories}
    )

@router.post("/recipes")
async def create_new_recipe(
    request: Request,
    title: str = Form(...),
    description: str = Form(...),
    ingredients: str = Form(...),
    instructions: str = Form(...),
    cooking_time: int = Form(...),
    difficulty: str = Form(...),
    category_id: int = Form(...),
    image_url: Optional[str] = Form(None)
):
    """Создание нового рецепта"""
    global next_recipe_id
    
    new_recipe = Recipe(
        id=next_recipe_id,
        title=title,
        description=description,
        ingredients=ingredients,
        instructions=instructions,
        cooking_time=cooking_time,
        difficulty=difficulty,
        category_id=category_id,
        image_url=image_url
    )
    recipes.append(new_recipe)
    next_recipe_id += 1
    
    return RedirectResponse(url="/admin/dashboard", status_code=303)

@router.get("/recipes/edit/{recipe_id}", response_class=HTMLResponse)
async def edit_recipe_form(request: Request, recipe_id: int):
    """Форма редактирования рецепта"""
    recipe = get_recipe(recipe_id)
    if not recipe:
        raise HTTPException(status_code=404, detail="Рецепт не найден")
    
    return templates.TemplateResponse(
        "admin/recipe_form.html",
        {"request": request, "recipe": recipe, "categories": categories}
    )

@router.post("/recipes/update/{recipe_id}")
async def update_recipe(
    request: Request,
    recipe_id: int,
    title: str = Form(...),
    description: str = Form(...),
    ingredients: str = Form(...),
    instructions: str = Form(...),
    cooking_time: int = Form(...),
    difficulty: str = Form(...),
    category_id: int = Form(...),
    image_url: Optional[str] = Form(None)
):
    """Обновление рецепта"""
    recipe = get_recipe(recipe_id)
    if recipe:
        recipe.title = title
        recipe.description = description
        recipe.ingredients = ingredients
        recipe.instructions = instructions
        recipe.cooking_time = cooking_time
        recipe.difficulty = difficulty
        recipe.category_id = category_id
        recipe.image_url = image_url
    
    return RedirectResponse(url="/admin/dashboard", status_code=303)

@router.post("/recipes/delete/{recipe_id}")
async def delete_recipe(request: Request, recipe_id: int):
    """Удаление рецепта"""
    global recipes, favorites
    from main import favorites  # Импортируем здесь, чтобы избежать циклического импорта
    
    # Удаляем рецепт
    recipes = [r for r in recipes if r.id != recipe_id]
    
    # Удаляем из избранного
    favorites = [f for f in favorites if f.recipe_id != recipe_id]
    
    return RedirectResponse(url="/admin/dashboard", status_code=303)
    return {"message": f"Рецепт {recipe_id} удален"}