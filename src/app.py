"""
This module takes care of starting the API Server, Loading the DB and Adding the endpoints
"""
import os
from flask import Flask, request, jsonify, url_for
from flask_migrate import Migrate
from flask_swagger import swagger
from flask_cors import CORS
from utils import APIException, generate_sitemap
from admin import setup_admin
from models import db, User, People, Planet, Favorites
# from models import Person

app = Flask(__name__)
app.url_map.strict_slashes = False

db_url = os.getenv("DATABASE_URL")
if db_url is not None:
    app.config['SQLALCHEMY_DATABASE_URI'] = db_url.replace(
        "postgres://", "postgresql://")
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:////tmp/test.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

MIGRATE = Migrate(app, db)
db.init_app(app)
CORS(app)
setup_admin(app)




# Handle/serialize errors like a JSON object


@app.errorhandler(APIException)
def handle_invalid_usage(error):
    return jsonify(error.to_dict()), error.status_code

# generate sitemap with all your endpoints


@app.route('/')
def sitemap():
    return generate_sitemap(app)
# ///////////////////////////////////////////// GET


@app.route('/user', methods=['GET'])
def get_all_user():
    try:

        all_users = User.query.all()

        if not all_users:
            return jsonify({"msg": "Usuarios no encontrados"}), 400

        results = list(map(lambda item: item.serialize(), all_users))

        response_body = {
            "msg": "La solicitud fue exitosa ",
            "results": results
        }

        return jsonify(response_body), 200

    except Exception as e:
        print(f"Error al obtener usuarios: {e}")
        return jsonify({"msg": "Internal Server Error", "error": str(e)}), 500



@app.route('/people', methods=['GET'])
def get_all_people():
    try:

        all_people = People.query.all()

        if not all_people:
            return jsonify({"msg": "Personajes no encontrados"}), 400

        results = list(map(lambda item: item.serialize(), all_people))

        response_body = {
            "msg": "La solicitud fue exitosa ",
            "results": results
        }

        return jsonify(response_body), 200

    except Exception as e:
        print(f"Error al obtener los personajes: {e}")
        return jsonify({"msg": "Internal Server Error", "error": str(e)}), 500
    


@app.route('/planets', methods=['GET'])
def get_all_planets():
    try:

        all_planet = Planet.query.all()

        if not all_planet:
            return jsonify({"msg": "Planetas no encontrados"}), 400

        results = list(map(lambda item: item.serialize(), all_planet))

        response_body = {
            "msg": "La solicitud fue exitosa ",
            "results": results
        }

        return jsonify(response_body), 200

    except Exception as e:
        print(f"Error al obtener los planetas: {e}")
        return jsonify({"msg": "Internal Server Error", "error": str(e)}), 500


@app.route('/people/<int:people_id>', methods=['GET'])
def people_by_id(people_id):
    try:

        query_results = People.query.filter_by(id=people_id).first()

        if not query_results:
            return jsonify({"msg": "El personaje no existe"}), 400

        response_body = {
            "msg": "Personaje encontrado",
            "results": query_results.serialize()
        }

        return jsonify(response_body), 200

    except Exception as e:
        print(f"Error al obtener personajes: {e}")
        return jsonify({"msg": "Internal Server Error", "error": str(e)}), 500


@app.route('/planets/<int:planets_id>', methods=['GET'])
def planets_by_id(planets_id):
    try:

        query_results = Planet.query.filter_by(id=planets_id).first()

        if not query_results:
            return jsonify({"msg": "El planeta no existe"}), 400

        response_body = {
            "msg": "Planeta encontrado",
            "results": query_results.serialize()
        }

        return jsonify(response_body), 200

    except Exception as e:
        print(f"Error al obtener los planetas: {e}")
        return jsonify({"msg": "Internal Server Error", "error": str(e)}), 500


@app.route("/users/<int:user_id>/favorites", methods=["GET"])
def get_user_favorites(user_id):
    user = User.query.get(user_id)
    if not user:
        return jsonify({"msg": "User not found"}), 404

    response = []

    for fav in user.favorites:
        if fav.people:
            response.append({
                "type": "people",
                "data": fav.people.serialize()
            })
        if fav.planet:
            response.append({
                "type": "planet",
                "data": fav.planet.serialize()
            })

    return jsonify(response), 200

  

@app.route("/users/<int:user_id>/favorite/planet/<int:planet_id>", methods=["POST"])
def add_user_favorite_planet(user_id, planet_id):
    user = User.query.get(user_id)
    if not user:
        return jsonify({"msg": "Usuario no encontrado"}), 404

    planet = Planet.query.get(planet_id)
    if not planet:
        return jsonify({"msg": "Planeta no encontrado"}), 404

    exists = Favorites.query.filter_by(
        id_user=user_id,
        id_planet=planet_id
    ).first()

    if exists:
        return jsonify({"msg": "El planeta ya está en favoritos"}), 400

    fav = Favorites(id_user=user_id, id_planet=planet_id)
    db.session.add(fav)
    db.session.commit()

    return jsonify({"msg": "Planeta agregado a favoritos"}), 201

       
  
@app.route("/users/<int:user_id>/favorite/people/<int:people_id>", methods=["POST"])
def add_user_favorite_people(user_id, people_id):
    user = User.query.get(user_id)
    if not user:
        return jsonify({"msg": "Usuario no encontrado"}), 404

    person = People.query.get(people_id)
    if not person:
        return jsonify({"msg": "Personaje no encontrado"}), 404
    exists = Favorites.query.filter_by(
        id_user=user_id,
        id_people=people_id
    ).first()

    if exists:
        return jsonify({"msg": "Personaje ya está en favoritos"}), 400

    fav = Favorites(id_user=user_id, id_people=people_id)
    db.session.add(fav)
    db.session.commit()

    return jsonify({"msg": "Personaje agregado a favoritos"}), 201


@app.route("/users/<int:user_id>/favorite/planet/<int:planet_id>", methods=["DELETE"])
def delete_user_favorite_planet(user_id, planet_id):
    fav = Favorites.query.filter_by(
        id_user=user_id,
        id_planet=planet_id
    ).first()

    if not fav:
        return jsonify({"msg": "Planeta favorito no encontrado"}), 404

    db.session.delete(fav)
    db.session.commit()

    return jsonify({"msg": "Planeta eliminado"}), 200



@app.route("/users/<int:user_id>/favorite/people/<int:people_id>", methods=["DELETE"])
def delete_user_favorite_people(user_id, people_id):
    fav = Favorites.query.filter_by(
        id_user=user_id,
        id_people=people_id
    ).first()

    if not fav:
        return jsonify({"msg": "Personaje favorito no encontrado"}), 404

    db.session.delete(fav)
    db.session.commit()

    return jsonify({"msg": "Personaje eliminado"}), 200









# this only runs if `$ python src/app.py` is executed
if __name__ == '__main__':
    PORT = int(os.environ.get('PORT', 3000))
    app.run(host='0.0.0.0', port=PORT, debug=False)
