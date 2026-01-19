import os
from flask_admin import Admin
from flask_admin.contrib.sqla import ModelView
from models import db, User, People, Planet, Favorites


class UserAdmin(ModelView):
    column_list = ("id", "email", "is_active" )
    column_exclude_list = ("password",)


class PeopleAdmin(ModelView):
    column_list = ("id", "name", "gender", "hair_color", "eye_color", "height", "mass", "skin_color")


class PlanetAdmin(ModelView):
    column_list = ("id", "name", "climate", "diameter", "gravity", "orbital_period", "rotation_period", "terrain")


class FavoritesAdmin(ModelView):
    column_list = ("id", "id_user", "id_people", "id_planet")


def setup_admin(app):
    app.secret_key = os.environ.get("FLASK_APP_KEY", "sample key")
    app.config["FLASK_ADMIN_SWATCH"] = "cerulean"

    admin = Admin(app, name="4Geeks Admin", template_mode="bootstrap3")

    admin.add_view(UserAdmin(User, db.session))
    admin.add_view(PeopleAdmin(People, db.session))
    admin.add_view(PlanetAdmin(Planet, db.session))
    admin.add_view(FavoritesAdmin(Favorites, db.session))
