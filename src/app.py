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
from models import db, User, People, Planet, FavoritePeople, FavoritePlanet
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
CURRENT_USER_ID = 1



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

        query_results = User.query.all()

        if not query_results:
            return jsonify({"msg": "Usuarios no encontrados"}), 400

        results = list(map(lambda item: item.serialize(), query_results))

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


@app.route('/users/favorites', methods=['GET'])
def list_favorites():
  try:
        
        user = User.query.get(CURRENT_USER_ID)
        if not user:
            return jsonify({"msg": "Usuario no encontrado"}), 404

        planets = [fav.serialize()
               for fav in user.favorites_planets if fav.serialize()]
        people = [fav.serialize()
              for fav in user.favorites_people if fav.serialize()]

        return jsonify({
         "user_id": user.id,
         "favorites": {
         "planets": planets,
         "people": people
        }
    }), 200

  except Exception as e:
       print(f"Error al obtener los planetas: {e}")
       return jsonify({"msg": "Internal Server Error", "error": str(e)}), 500
  

@app.route('/favorite/planet/<int:planet_id>', methods=['POST'])
def add_favorite_planet(planet_id):
  try:  
    
    planet = Planet.query.get(planet_id)
    if not planet:
        return jsonify({"msg": "Planeta no existe"}), 404
    
   
    existing_fav = FavoritePlanet.query.filter_by(user_id=CURRENT_USER_ID, planet_id=planet_id).first()
    if existing_fav:
        return jsonify({"msg": "Este planeta ya está en favoritos"}), 400

    new_fav = FavoritePlanet(user_id=CURRENT_USER_ID, planet_id=planet_id)
    db.session.add(new_fav)
    db.session.commit()
    return jsonify({"msg": "Planeta añadido a favoritos"}), 201
  
  except Exception as e:
       print(f"Error al obtener los planetas: {e}")
       return jsonify({"msg": "Internal Server Error", "error": str(e)}), 500
  

@app.route('/favorite/planet/<int:people_id>', methods=['POST'])
def add_favorite_people(people_id):
  try:  
    
    planet = People.query.get(people_id)
    if not planet:
        return jsonify({"msg": "Personaje no existe"}), 404
    
   
    existing_fav = FavoritePeople.query.filter_by(user_id=CURRENT_USER_ID, people_id=people_id).first()
    if existing_fav:
        return jsonify({"msg": "Este personaje ya está en favoritos"}), 400

    new_fav = FavoritePeople(user_id=CURRENT_USER_ID, people_id=people_id)
    db.session.add(new_fav)
    db.session.commit()
    return jsonify({"msg": "Personaje añadido a favoritos"}), 201
  
  except Exception as e:
       print(f"Error al obtener los personajes: {e}")
       return jsonify({"msg": "Internal Server Error", "error": str(e)}), 500
  

@app.route('/favorite/planet/<int:planet_id>', methods=['DELETE'])
def delete_favorite_planet(planet_id):
  try:  
    fav = FavoritePlanet.query.filter_by(user_id=CURRENT_USER_ID, planet_id=planet_id).first()
    if not fav:
        return jsonify({"msg": "Planeta favorito no encontrado"}), 404

    db.session.delete(fav)
    db.session.commit()
    return jsonify({"msg": "Planeta favorito eliminado"}), 200
  
  except Exception as e:
       print(f"Error al eliminar los planetas: {e}")
       return jsonify({"msg": "Internal Server Error", "error": str(e)}), 


@app.route('/favorite/people/<int:people_id>', methods=['DELETE'])
def delete_favorite_people(people_id):
  try:  
    fav = FavoritePeople.query.filter_by(user_id=CURRENT_USER_ID, people_id=people_id).first()
    if not fav:
        return jsonify({"msg": "Personaje favorito no encontrado"}), 404

    db.session.delete(fav)
    db.session.commit()
    return jsonify({"msg": "Personaje favorito eliminado"}), 200
  
  except Exception as e:
       print(f"Error al eliminar los personajes: {e}")
       return jsonify({"msg": "Internal Server Error", "error": str(e)}), 500
  





# this only runs if `$ python src/app.py` is executed
if __name__ == '__main__':
    PORT = int(os.environ.get('PORT', 3000))
    app.run(host='0.0.0.0', port=PORT, debug=False)
