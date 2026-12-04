from app import create_app

app = create_app()

if __name__ == "__main__":
    # Local development only. Use a production WSGI server when deploying.
    app.run(host="127.0.0.1", port=5000, debug=True)
