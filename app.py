from flask import Flask, request, jsonify
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
from datetime import datetime
import os

app = Flask(__name__)

# Set up the MongoDB client
# The MongoDB URI is fetched from the environment variable 'MONGODB_URI'
# If not found, it constructs from individual env vars or defaults to localhost
mongo_uri = os.environ.get("MONGODB_URI")
if not mongo_uri:
    mongo_host = os.environ.get("MONGO_HOST", "localhost")
    mongo_port = os.environ.get("MONGO_PORT", "27017")
    mongo_username = os.environ.get("MONGO_USERNAME")
    mongo_password = os.environ.get("MONGO_PASSWORD")

    if mongo_username and mongo_password:
        mongo_uri = f"mongodb://{mongo_username}:{mongo_password}@{mongo_host}:{mongo_port}/?authSource=admin"
    else:
        mongo_uri = f"mongodb://{mongo_host}:{mongo_port}/"

client = MongoClient(mongo_uri)

# Connect to the database named 'flask_db'
db = client.flask_db

# Connect to the collection named 'data' within the 'flask_db' database
collection = db.data


@app.route('/')
def index():
    """Return a welcome message with the current time."""
    return f"Welcome to the Flask app! The current time is: {datetime.now()}"


@app.route('/health')
def health():
    """Health check endpoint for Kubernetes probes."""
    try:
        # Attempt to ping MongoDB to verify connection
        client.admin.command('ping')
        return jsonify({"status": "healthy", "database": "connected"}), 200
    except ConnectionFailure:
        return jsonify({"status": "unhealthy", "database": "disconnected"}), 503


@app.route('/data', methods=['GET', 'POST'])
def data():
    """
    Handle data operations.
    POST: Insert JSON data into MongoDB
    GET: Retrieve all data from MongoDB
    """
    if request.method == 'POST':
        # Validate JSON input
        data = request.get_json()
        if not data:
            return jsonify({"error": "Invalid JSON or empty body"}), 400
        
        # Insert the data into the 'data' collection in MongoDB
        collection.insert_one(data)
        return jsonify({"status": "Data inserted"}), 201
    
    elif request.method == 'GET':
        # Retrieve all documents, excluding the '_id' field
        data = list(collection.find({}, {"_id": 0}))
        return jsonify(data), 200


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)