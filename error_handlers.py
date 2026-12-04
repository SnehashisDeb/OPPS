
from flask import render_template, jsonify, request


def register_error_handlers(app):

    @app.errorhandler(400)
    def bad_request(error):
        if request.path.startswith("/api/"):
            return jsonify({
                "success": False,
                "error": "Bad request. Please check your submitted data."
            }), 400

        return render_template(
            "error.html",
            error_code=400,
            message="Your request could not be processed."
        ), 400

    @app.errorhandler(403)
    def forbidden(error):
        if request.path.startswith("/api/"):
            return jsonify({
                "success": False,
                "error": "You are not authorized to perform this action."
            }), 403

        return render_template(
            "error.html",
            error_code=403,
            message="You do not have permission to access this page."
        ), 403

    @app.errorhandler(404)
    def not_found(error):
        if request.path.startswith("/api/"):
            return jsonify({
                "success": False,
                "error": "Requested resource was not found."
            }), 404

        return render_template(
            "error.html",
            error_code=404,
            message="The page you are looking for does not exist."
        ), 404

    @app.errorhandler(500)
    def internal_server_error(error):
        app.logger.exception("Internal server error")

        if request.path.startswith("/api/"):
            return jsonify({
                "success": False,
                "error": "An unexpected server error occurred."
            }), 500

        return render_template(
            "error.html",
            error_code=500,
            message="Something went wrong. Please try again later."
        ), 500
