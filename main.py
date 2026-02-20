from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from typing import Optional, List, Dict
from datetime import datetime
import uuid

# ================== МОДЕЛИ ДАННЫХ ==================

class Category:
    """Класс категории"""
    def __init__(self, id: int, name: str, description: str = ""):
        self.id = id
        self.name = name
        self.description = description

class Recipe:
    """Класс рецепта"""
    def __init__(self, id: int, title: str, description: str, ingredients: str, 
                 instructions: str, cooking_time: int, difficulty: str, 
                 category_id: int, image_url: str = None):
        self.id = id
        self.title = title
        self.description = description
        self.ingredients = ingredients
        self.instructions = instructions
        self.cooking_time = cooking_time
        self.difficulty = difficulty
        self.category_id = category_id
        self.image_url = image_url
        self.views = 0
        self.created_at = datetime.now()

class User:
    """Класс пользователя"""
    def __init__(self, username: str):
        self.id = str(uuid.uuid4())[:8]
        self.username = username
        self.created_at = datetime.now()
        self.favorites = []  # список избранных рецептов

class UserFavorite:
    """Класс избранного рецепта"""
    def __init__(self, user_id: str, recipe_id: int):
        self.user_id = user_id
        self.recipe_id = recipe_id
        self.added_at = datetime.now()
        self.rating = None
        self.notes = None

# ================== ХРАНИЛИЩЕ ДАННЫХ В ПАМЯТИ ==================

# Категории
categories = [
    Category(1, "Завтраки", "Блюда для утра"),
    Category(2, "Супы", "Первые блюда"),
    Category(3, "Салаты", "Закуски и салаты"),
    Category(4, "Горячее", "Основные блюда"),
    Category(5, "Десерты", "Сладкие блюда"),
    Category(6, "Выпечка", "Хлеб, пироги и булочки"),
]

# Рецепты
recipes = [
    Recipe(
        id=1,
        title="Овсяная каша с фруктами",
        description="Полезный и сытный завтрак",
        ingredients="Овсяные хлопья - 100г\nМолоко - 200мл\nБанан - 1шт\nЯблоко - 1шт\nМед - 1ч.л",
        instructions="1. Вскипятить молоко\n2. Добавить овсяные хлопья, варить 5 минут\n3. Нарезать фрукты\n4. Подавать с медом",
        cooking_time=15,
        difficulty="Легко",
        category_id=1,
        image_url="https://images.unsplash.com/photo-1517673132405-a56a62b18caf"
    ),
    Recipe(
        id=2,
        title="Борщ классический",
        description="Наваристый украинский борщ",
        ingredients="Свекла - 2шт\nКапуста - 300г\nКартофель - 3шт\nМорковь - 1шт\nЛук - 1шт\nТоматная паста - 2ст.л\nМясо - 500г",
        instructions="1. Сварить бульон\n2. Обжарить овощи\n3. Добавить капусту и картофель\n4. Варить до готовности",
        cooking_time=120,
        difficulty="Средне",
        category_id=2,
        image_url="https://images.unsplash.com/photo-1547592166-23ac45744acd"
    ),
    Recipe(
        id=3,
        title="Цезарь с курицей",
        description="Популярный салат с курицей и соусом",
        ingredients="Куриное филе - 300г\nСалат айсберг - 1шт\nПомидоры черри - 200г\nПармезан - 50г\nСухарики - 100г\nСоус цезарь",
        instructions="1. Обжарить курицу\n2. Нарвать салат\n3. Смешать ингредиенты\n4. Заправить соусом",
        cooking_time=30,
        difficulty="Легко",
        category_id=3,
        image_url="https://images.unsplash.com/photo-1550304943-4f24f54ddde9"
    ),
    Recipe(
        id=4,
        title="Паста карбонара",
        description="Итальянская паста с беконом",
        ingredients="Спагетти - 400г\nБекон - 200г\nЯйца - 3шт\nСыр пармезан - 100г\nЧеснок - 2 зубчика\nСливки - 100мл",
        instructions="1. Сварить пасту\n2. Обжарить бекон\n3. Смешать яйца с сыром\n4. Соединить все ингредиенты",
        cooking_time=25,
        difficulty="Средне",
        category_id=4,
        image_url="https://images.unsplash.com/photo-1612874742237-6526221588e3"
    ),
    Recipe(
        id=5,
        title="Шарлотка с яблоками",
        description="Простой и вкусный яблочный пирог",
        ingredients="Яблоки - 4шт\nЯйца - 3шт\nСахар - 1 стакан\nМука - 1 стакан\nКорица - 1ч.л",
        instructions="1. Взбить яйца с сахаром\n2. Добавить муку\n3. Нарезать яблоки\n4. Выпекать 40 минут при 180°C",
        cooking_time=60,
        difficulty="Легко",
        category_id=6,
        image_url="https://images.unsplash.com/photo-1568571780765-9276ac8b75a2"
    ),
    Recipe(
        id=6,
        title="Греческий салат",
        description="Свежий салат с фетой и оливками",
        ingredients="Помидоры - 3шт\nОгурцы - 2шт\nПерец болгарский - 1шт\nЛук красный - 1шт\nФета - 200г\nОливки - 100г\nОливковое масло - 3ст.л\nОрегано",
        instructions="1. Нарезать овощи крупными кусками\n2. Добавить оливки и фету\n3. Заправить маслом и посыпать орегано",
        cooking_time=15,
        difficulty="Легко",
        category_id=3,
        image_url="https://images.unsplash.com/photo-1540189549336-e6e99c3679fe"
    ),
    Recipe(
        id=7,
        title="Куриный суп с лапшой",
        description="Домашний куриный суп",
        ingredients="Курица - 500г\nЛапша - 200г\nМорковь - 1шт\nЛук - 1шт\nКартофель - 2шт\nЗелень",
        instructions="1. Сварить куриный бульон\n2. Добавить нарезанный картофель\n3. Обжарить лук с морковью\n4. Добавить лапшу и зелень",
        cooking_time=60,
        difficulty="Легко",
        category_id=2,
        image_url="https://images.unsplash.com/photo-1603105037880-4cd5f5f8be0d"
    ),
    Recipe(
        id=8,
        title="Блины на молоке",
        description="Тонкие и вкусные блины",
        ingredients="Молоко - 500мл\nЯйца - 2шт\nМука - 200г\nСахар - 2ст.л\nСоль - щепотка\nМасло растительное - 2ст.л",
        instructions="1. Смешать яйца с сахаром и солью\n2. Добавить молоко\n3. Постепенно всыпать муку\n4. Добавить масло\n5. Жарить на сковороде",
        cooking_time=40,
        difficulty="Средне",
        category_id=1,
        image_url="https://images.unsplash.com/photo-1519676867240-f03562e64548"
    )
]

# Пользователи
users = []

# Избранное (связь пользователей и рецептов)
favorites = []

# Счетчик для ID рецептов
next_recipe_id = max([r.id for r in recipes]) + 1

# ================== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ==================

def get_category(category_id: int) -> Optional[Category]:
    """Получить категорию по ID"""
    for cat in categories:
        if cat.id == category_id:
            return cat
    return None

def get_recipe(recipe_id: int) -> Optional[Recipe]:
    """Получить рецепт по ID"""
    for recipe in recipes:
        if recipe.id == recipe_id:
            return recipe
    return None

def get_user(username: str) -> Optional[User]:
    """Получить пользователя по имени"""
    for user in users:
        if user.username == username:
            return user
    return None

def get_or_create_user(username: str) -> User:
    """Получить или создать пользователя"""
    user = get_user(username)
    if not user:
        user = User(username)
        users.append(user)
    return user

def get_user_favorites(user_id: str) -> List[Dict]:
    """Получить избранные рецепты пользователя с деталями"""
    user_favorites = []
    for fav in favorites:
        if fav.user_id == user_id:
            recipe = get_recipe(fav.recipe_id)
            if recipe:
                user_favorites.append({
                    'favorite': fav,
                    'recipe': recipe
                })
    return user_favorites

def get_favorite(user_id: str, recipe_id: int) -> Optional[UserFavorite]:
    """Получить запись об избранном"""
    for fav in favorites:
        if fav.user_id == user_id and fav.recipe_id == recipe_id:
            return fav
    return None

# ================== СОЗДАНИЕ ТЕСТОВОГО ПОЛЬЗОВАТЕЛЯ ==================

test_user = get_or_create_user("test_user")
favorites.append(UserFavorite(test_user.id, 1))
favorites.append(UserFavorite(test_user.id, 3))
fav3 = UserFavorite(test_user.id, 5)
fav3.rating = 5
favorites.append(fav3)

print("=" * 50)
print("✅ Кулинарная книга запущена (версия без БД)")
print(f"📚 Категорий: {len(categories)}")
print(f"🍳 Рецептов: {len(recipes)}")
print(f"👤 Пользователь: test_user")
print(f"❤️ В избранном: 3 рецепта")
print("=" * 50)

# ================== СОЗДАНИЕ ПРИЛОЖЕНИЯ ==================

app = FastAPI(title="Кулинарная книга", description="Приложение для рецептов (без БД)", version="1.0.0")

templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

# ================== МАРШРУТЫ ==================

@app.get("/")
async def home(request: Request):
    """Главная страница"""
    # Получаем популярные рецепты (сортировка по просмотрам)
    popular_recipes = sorted(recipes, key=lambda x: x.views, reverse=True)[:6]
    
    return templates.TemplateResponse(
        "home.html", 
        {
            "request": request, 
            "popular_recipes": popular_recipes,
            "categories": categories
        }
    )

@app.get("/recipes/search")
async def search_recipes(request: Request, q: Optional[str] = None):
    """Поиск рецептов"""
    if q:
        q_lower = q.lower()
        results = []
        for recipe in recipes:
            if (q_lower in recipe.title.lower() or 
                q_lower in recipe.description.lower() or 
                q_lower in recipe.ingredients.lower()):
                results.append(recipe)
    else:
        results = recipes[:20]
    
    return templates.TemplateResponse(
        "search_results.html",
        {"request": request, "recipes": results, "categories": categories, "query": q}
    )

@app.get("/category/{category_id}")
async def category_recipes(request: Request, category_id: int):
    """Рецепты по категории"""
    category = get_category(category_id)
    if not category:
        return RedirectResponse(url="/", status_code=404)
    
    category_recipes = [r for r in recipes if r.category_id == category_id]
    
    return templates.TemplateResponse(
        "category.html",
        {"request": request, "recipes": category_recipes, "category": category, "categories": categories}
    )

@app.get("/recipe/{recipe_id}")
async def recipe_detail(request: Request, recipe_id: int):
    """Детальная страница рецепта"""
    recipe = get_recipe(recipe_id)
    if not recipe:
        return RedirectResponse(url="/", status_code=404)
    
    # Увеличиваем счетчик просмотров
    recipe.views += 1
    
    # Похожие рецепты (из той же категории)
    similar = [r for r in recipes if r.category_id == recipe.category_id and r.id != recipe.id][:3]
    
    # Проверяем избранное для тестового пользователя
    user = get_user("test_user")
    is_favorite = False
    user_rating = None
    if user:
        fav = get_favorite(user.id, recipe.id)
        if fav:
            is_favorite = True
            user_rating = fav.rating
    
    return templates.TemplateResponse(
        "recipe_detail.html",
        {
            "request": request, 
            "recipe": recipe, 
            "categories": categories,
            "similar_recipes": similar,
            "is_favorite": is_favorite,
            "user_rating": user_rating
        }
    )

# ================== ПОЛЬЗОВАТЕЛЬСКИЕ МАРШРУТЫ ==================

@app.get("/user/profile")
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

@app.post("/user/favorites/add")
async def add_favorite(request: Request, recipe_id: int = Form(...), username: str = Form("test_user")):
    """Добавление в избранное"""
    user = get_or_create_user(username)
    
    # Проверяем, нет ли уже в избранном
    if not get_favorite(user.id, recipe_id):
        favorites.append(UserFavorite(user.id, recipe_id))
    
    return RedirectResponse(url=f"/recipe/{recipe_id}", status_code=303)

@app.post("/user/favorites/remove/{recipe_id}")
async def remove_favorite(request: Request, recipe_id: int, username: str = Form("test_user")):
    """Удаление из избранного"""
    user = get_or_create_user(username)
    
    # Ищем и удаляем
    for i, fav in enumerate(favorites):
        if fav.user_id == user.id and fav.recipe_id == recipe_id:
            favorites.pop(i)
            break
    
    return RedirectResponse(url="/user/profile", status_code=303)

@app.post("/user/favorites/rate/{recipe_id}")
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

# ================== АДМИНСКИЕ МАРШРУТЫ ==================

@app.get("/admin/dashboard")
async def admin_dashboard(request: Request):
    """Панель управления"""
    return templates.TemplateResponse(
        "admin/dashboard.html",
        {"request": request, "recipes": recipes, "categories": categories}
    )

@app.get("/admin/recipes/new")
async def new_recipe_form(request: Request):
    """Форма создания рецепта"""
    return templates.TemplateResponse(
        "admin/recipe_form.html",
        {"request": request, "categories": categories}
    )

@app.post("/admin/recipes")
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

@app.get("/admin/recipes/edit/{recipe_id}")
async def edit_recipe_form(request: Request, recipe_id: int):
    """Форма редактирования рецепта"""
    recipe = get_recipe(recipe_id)
    if not recipe:
        raise HTTPException(status_code=404, detail="Рецепт не найден")
    
    return templates.TemplateResponse(
        "admin/recipe_form.html",
        {"request": request, "recipe": recipe, "categories": categories}
    )

@app.post("/admin/recipes/update/{recipe_id}")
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

@app.post("/admin/recipes/delete/{recipe_id}")
async def delete_recipe(request: Request, recipe_id: int):
    """Удаление рецепта"""
    global recipes
    
    # Удаляем рецепт
    recipes = [r for r in recipes if r.id != recipe_id]
    
    # Удаляем из избранного
    global favorites
    favorites = [f for f in favorites if f.recipe_id != recipe_id]
    
    return RedirectResponse(url="/admin/dashboard", status_code=303)

@app.get("/health")
async def health_check():
    return {
        "status": "healthy", 
        "message": "Кулинарная книга работает (без БД)!",
        "stats": {
            "categories": len(categories),
            "recipes": len(recipes),
            "users": len(users)
        }
    }

if __name__ == "__main__":
    import uvicorn
    print("🚀 Запуск Кулинарной книги (версия без БД)...")
    print("📝 Откройте браузер: http://127.0.0.1:8000")
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
    print("👑 Админ панель: http://127.0.0.1:8000/admin/dashboard")
    print("👤 Профиль пользователя: http://127.0.0.1:8000/user/profile")
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)