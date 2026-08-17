from flask import Flask, render_template, request, jsonify

# =========================================================
# PYTHON MODULES
# =========================================================

from python.bmi import calculate_bmi
from python.guessing_game import GuessingGame
from python.rock_paper_scissors import play_rps
from python.gym_ai import get_recommendations
from python.project_manager import get_projects, get_project
from python.resume_maker import generate_resume

# =========================================================
# FLASK APP
# =========================================================

app = Flask(__name__)

app.config["JSON_SORT_KEYS"] = False

# =========================================================
# GLOBAL GAME SESSION
# =========================================================

guess_game = GuessingGame()

# =========================================================
# HOME
# =========================================================


@app.route("/")
def home():

    return render_template("index.html")

# =========================================================
# PROJECT API
# =========================================================


@app.route("/api/projects", methods=["GET"])
def projects():

    try:

        return jsonify({
            "success": True,
            "projects": get_projects()
        })

    except Exception as error:

        return jsonify({
            "success": False,
            "message": "Unable to load projects.",
            "error": str(error)
        }), 500


@app.route("/api/projects/<int:project_id>", methods=["GET"])
def project(project_id):

    try:

        result = get_project(project_id)

        if result is None:

            return jsonify({
                "success": False,
                "message": "Project not found."
            }), 404

        return jsonify({
            "success": True,
            "project": result
        })

    except Exception as error:

        return jsonify({
            "success": False,
            "message": "Unable to load project.",
            "error": str(error)
        }), 500

# =========================================================
# BMI API
# =========================================================


@app.route("/api/bmi", methods=["POST"])
def bmi_api():

    data = request.get_json(silent=True) or {}

    try:

        height = float(data.get("height"))
        weight = float(data.get("weight"))

    except (TypeError, ValueError):

        return jsonify({
            "success": False,
            "message": "Please enter valid height and weight."
        }), 400

    try:

        result = calculate_bmi(
            height,
            weight
        )

        if not result.get("success", False):

            return jsonify(result), 400

        return jsonify(result)

    except Exception as error:

        return jsonify({
            "success": False,
            "message": "Unable to calculate BMI.",
            "error": str(error)
        }), 500

# =========================================================
# NUMBER GUESSING GAME
# =========================================================


@app.route("/api/guess/start", methods=["POST"])
def start_guess():

    try:

        result = guess_game.start()

        return jsonify(result)

    except Exception as error:

        return jsonify({
            "success": False,
            "message": "Unable to start guessing game.",
            "error": str(error)
        }), 500


@app.route("/api/guess/play", methods=["POST"])
def play_guess():

    data = request.get_json(silent=True) or {}

    try:

        number = int(data.get("number"))

    except (TypeError, ValueError):

        return jsonify({
            "success": False,
            "message": "Enter a valid number."
        }), 400

    try:

        result = guess_game.guess(number)

        return jsonify(result)

    except Exception as error:

        return jsonify({
            "success": False,
            "message": "Unable to process your guess.",
            "error": str(error)
        }), 500

# =========================================================
# ROCK PAPER SCISSORS
# =========================================================


@app.route("/api/rps/play", methods=["POST"])
def rps():

    data = request.get_json(silent=True) or {}

    choice = str(
        data.get("choice", "")
    ).strip().lower()

    if choice not in [
        "rock",
        "paper",
        "scissors"
    ]:

        return jsonify({
            "success": False,
            "message": "Choose rock, paper, or scissors."
        }), 400

    try:

        result = play_rps(choice)

        return jsonify(result)

    except Exception as error:

        return jsonify({
            "success": False,
            "message": "Unable to play Rock Paper Scissors.",
            "error": str(error)
        }), 500

# =========================================================
# GYM AI
# =========================================================


@app.route("/api/gym/recommend", methods=["POST"])
def gym_recommend():

    data = request.get_json(silent=True) or {}

    bmi = data.get("bmi")
    goal = data.get("goal")
    exercise = data.get("exercise")

    # -----------------------------------------------------
    # Convert BMI
    # -----------------------------------------------------

    try:

        if bmi not in [
            None,
            "",
            "null"
        ]:

            bmi = float(bmi)

        else:

            bmi = None

    except (TypeError, ValueError):

        bmi = None

    # -----------------------------------------------------
    # Validate goal
    # -----------------------------------------------------

    if not goal:

        return jsonify({
            "success": False,
            "message": "Please select your fitness goal."
        }), 400

    # -----------------------------------------------------
    # Generate recommendation
    # -----------------------------------------------------

    try:

        result = get_recommendations(
            bmi=bmi,
            goal=goal,
            exercise=exercise
        )

        return jsonify(result)

    except Exception as error:

        return jsonify({
            "success": False,
            "message": "Unable to generate gym recommendation.",
            "error": str(error)
        }), 500

# =========================================================
# RESUME MAKER
# =========================================================


@app.route(
    "/api/resume/generate",
    methods=["POST"]
)
def resume_generate():

    # -----------------------------------------------------
    # Get JSON
    # -----------------------------------------------------

    data = request.get_json(silent=True)

    if not data:

        return jsonify({
            "success": False,
            "message": "Please provide resume information."
        }), 400

    # -----------------------------------------------------
    # Required field
    # -----------------------------------------------------

    name = str(
        data.get("name", "")
    ).strip()

    if not name:

        return jsonify({
            "success": False,
            "message": "Full name is required."
        }), 400

    # -----------------------------------------------------
    # Clean input
    # -----------------------------------------------------

    resume_data = {

        "name":
            name,

        "email":
            str(
                data.get("email", "")
            ).strip(),

        "phone":
            str(
                data.get("phone", "")
            ).strip(),

        "location":
            str(
                data.get("location", "")
            ).strip(),

        "summary":
            str(
                data.get("summary", "")
            ).strip(),

        "education":
            str(
                data.get("education", "")
            ).strip(),

        "skills":
            str(
                data.get("skills", "")
            ).strip(),

        "projects":
            str(
                data.get("projects", "")
            ).strip(),

        "experience":
            str(
                data.get("experience", "")
            ).strip(),

        "achievements":
            str(
                data.get("achievements", "")
            ).strip()

    }

    # -----------------------------------------------------
    # Generate Resume
    # -----------------------------------------------------

    try:

        result = generate_resume(
            resume_data
        )

        if not result.get(
            "success",
            False
        ):

            return jsonify(result), 400

        return jsonify(result)

    except Exception as error:

        return jsonify({

            "success": False,

            "message":
                "Unable to generate resume.",

            "error":
                str(error)

        }), 500

# =========================================================
# RESUME HEALTH CHECK
# =========================================================


@app.route(
    "/api/resume/status",
    methods=["GET"]
)
def resume_status():

    return jsonify({

        "success": True,

        "tool":
            "Resume Maker AI",

        "status":
            "ready",

        "message":
            "Resume generator is available."

    })

# =========================================================
# GLOBAL API STATUS
# =========================================================


@app.route(
    "/api/status",
    methods=["GET"]
)
def status():

    return jsonify({

        "success": True,

        "status":
            "online",

        "backend":
            "Flask",

        "version":
            "2.0",

        "tools": [

            "BMI Calculator",

            "Number Guessing Game",

            "Rock Paper Scissors",

            "Gym AI",

            "Resume Maker AI",

            "Project Manager"

        ],

        "message":
            "Portfolio backend is running."

    })

# =========================================================
# 404 ERROR
# =========================================================


@app.errorhandler(404)
def page_not_found(error):

    return jsonify({

        "success": False,

        "message":
            "API endpoint not found."

    }), 404

# =========================================================
# 405 ERROR
# =========================================================


@app.errorhandler(405)
def method_not_allowed(error):

    return jsonify({

        "success": False,

        "message":
            "HTTP method is not allowed for this endpoint."

    }), 405

# =========================================================
# 500 ERROR
# =========================================================


@app.errorhandler(500)
def internal_server_error(error):

    return jsonify({

        "success": False,

        "message":
            "Internal server error."

    }), 500

# =========================================================
# RUN SERVER
# =========================================================


if __name__ == "__main__":

    print()
    print("=" * 60)
    print("        VANS H BAKSHI PORTFOLIO")
    print("=" * 60)
    print()
    print("Server:")
    print("http://127.0.0.1:5000")
    print()
    print("Available tools:")
    print("✓ BMI Calculator")
    print("✓ Number Guessing Game")
    print("✓ Rock Paper Scissors")
    print("✓ Gym AI")
    print("✓ Resume Maker AI")
    print("✓ Project Manager")
    print()
    print("=" * 60)
    print()

    app.run(

        host="127.0.0.1",

        port=5000,

        debug=True

    )
