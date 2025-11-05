from flask import Flask, request, jsonify
from flask_pymongo import PyMongo
from flask_bcrypt import Bcrypt
from flask_cors import CORS
from predictor import predict_category
import datetime
import os
from werkzeug.utils import secure_filename
import uuid
from bson import ObjectId
import requests  # For OpenStreetMap API calls

app = Flask(__name__)
CORS(app)  # allow React frontend to call Flask backend

# MongoDB connection
app.config["MONGO_URI"] = "mongodb://localhost:27017/civicvoice"
mongo = PyMongo(app)
bcrypt = Bcrypt(app)

# Configuration for image uploads
UPLOAD_FOLDER = r'[Enter the path of the folder where you want to store the issue images]'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

# Ensure upload directory exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Helper function to format datetime for frontend
def format_date(date_obj):
    if isinstance(date_obj, datetime.datetime):
        return date_obj.strftime("%d %B %Y")
    return str(date_obj)

# ---------------- REVERSE GEOCODING WITH OPENSTREETMAP ----------------
@app.route("/api/reverse_geocode", methods=["GET"])
def reverse_geocode():
    try:
        # Get latitude and longitude from query parameters
        lat = request.args.get('lat')
        lng = request.args.get('lng')
        
        # Validate required parameters
        if not lat or not lng:
            return jsonify({"error": "Missing latitude or longitude parameters"}), 400
        
        # Validate that lat and lng are valid numbers
        try:
            lat_float = float(lat)
            lng_float = float(lng)
            
            # Basic validation for coordinate ranges
            if not (-90 <= lat_float <= 90):
                return jsonify({"error": "Invalid latitude value"}), 400
            if not (-180 <= lng_float <= 180):
                return jsonify({"error": "Invalid longitude value"}), 400
                
        except ValueError:
            return jsonify({"error": "Invalid coordinate format"}), 400
        
        # Use OpenStreetMap Nominatim (free alternative)
        nominatim_url = "https://nominatim.openstreetmap.org/reverse"
        params = {
            'lat': lat,
            'lon': lng,
            'format': 'json',
            'addressdetails': 1,
            'zoom': 18
        }
        
        headers = {
            'User-Agent': 'CivicVoice-App/1.0'  # Required by Nominatim
        }
        
        try:
            response = requests.get(nominatim_url, params=params, headers=headers, timeout=10)
            response.raise_for_status()
            
        except requests.exceptions.Timeout:
            return jsonify({"error": "Request to geocoding service timed out"}), 500
        except requests.exceptions.RequestException as e:
            print(f"Nominatim API request error: {str(e)}")
            return jsonify({"error": "Failed to connect to geocoding service"}), 500
        
        try:
            data = response.json()
        except ValueError:
            return jsonify({"error": "Invalid response from geocoding service"}), 500
        
        # Check if we got a valid response
        if 'error' in data or not data.get('display_name'):
            return jsonify({"error": "No address found for the given coordinates"}), 404
        
        # Extract address information
        display_name = data.get('display_name', '')
        
        # Try to extract locality from address components
        address = data.get('address', {})
        locality_parts = []
        
        # Priority order for locality extraction (optimized for Indian addresses)
        locality_keys = [
            'suburb',           # Best for residential areas
            'neighbourhood',    # Local neighborhood
            'residential',      # Residential area name
            'village',          # For village areas
            'town',            # Town name
            'city_district',   # District within city
            'sublocality',     # Sublocality (common in India)
            'locality',        # General locality
            'hamlet',          # Small settlement
            'city_block',      # City block
            'quarter'          # City quarter
        ]
        
        # Find the best locality name
        for key in locality_keys:
            if address.get(key):
                locality_parts.append(address[key])
                break
        
        # If no specific locality found, try to extract from display_name
        if not locality_parts:
            # Split display_name and take the first meaningful part
            name_parts = display_name.split(',')
            for part in name_parts[:3]:  # Check first 3 parts
                clean_part = part.strip()
                if clean_part and not clean_part.isdigit():
                    locality_parts.append(clean_part)
                    break
        
        # Final fallback
        final_address = locality_parts[0] if locality_parts else display_name.split(',')[0].strip()
        
        # Clean up the address (remove numbers if it starts with them)
        import re
        final_address = re.sub(r'^\d+\s*', '', final_address).strip()
        
        if not final_address:
            final_address = "Unknown Location"
        
        return jsonify({
            "address": final_address,
            "full_address": display_name,
            "coordinates": {
                "lat": lat_float,
                "lng": lng_float
            }
        }), 200
        
    except Exception as e:
        print(f"Error in reverse_geocode: {str(e)}")
        return jsonify({"error": "An error occurred while processing the location"}), 500

# ---------------- SIGNUP ----------------
@app.route("/api/signup", methods=["POST"])
def signup():
    data = request.json
    name = data.get("name")
    username = data.get("username")
    email = data.get("email")
    address = data.get("address")  # Add address fields
    city = data.get("city")
    zipcode = data.get("zipcode")
    password = data.get("password")

    if not name or not username or not email or not password:
        return jsonify({"error": "Missing required fields"}), 400

    # check if user already exists (by username or email)
    if mongo.db.users.find_one({"$or": [{"email": email}, {"username": username}]}):
        return jsonify({"error": "User already exists"}), 400

    hashed_pw = bcrypt.generate_password_hash(password).decode("utf-8")
    user = {
        "name": name,
        "username": username,
        "email": email,
        "address": address,  # Store address info
        "city": city,
        "zipcode": zipcode,
        "password": hashed_pw,
        "role": "user",
        "created_at": datetime.datetime.utcnow()
    }
    
    try:
        mongo.db.users.insert_one(user)
        return jsonify({
            "message": "Signup successful",
            "user": {
                "name": name, 
                "username": username, 
                "email": email,
                "address": address,
                "city": city,
                "zipcode": zipcode,
                "role": "user"
            }
        }), 201
    except Exception as e:
        return jsonify({"error": "Database error occurred"}), 500


# ---------------- LOGIN ----------------
@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    username = data.get("username", "").strip()
    password = data.get("password", "")

    if not username or not password:
        return jsonify({"error": "Username and password are required"}), 400

    # 1. Find user in MongoDB
    user = mongo.db.users.find_one({"username": username})
    if not user:
        return jsonify({"error": "Invalid credentials"}), 401

    # 2. Check password
    if not bcrypt.check_password_hash(user["password"], password):
        return jsonify({"error": "Invalid credentials"}), 401
    

    print(123)

    # 3. Success
    return jsonify({
        "message": "Login successful",
        "user": {
            "name": user["name"],
            "username": user["username"],
            "email": user.get("email", ""),
            "address": user.get("address", ""),
            "city": user.get("city", ""),
            "zipcode": user.get("zipcode", ""),
            "role": user.get("role", "user")
        }
    }), 200


# ---------------- FORGOT PASSWORD ----------------
@app.route("/api/forgot_password", methods=["POST"])
def forgot_password():
    try:
        data = request.get_json(silent=True) or {}
        email = data.get("email", "").strip()
        new_password = data.get("new_password", "")

        # Validate required fields
        if not email or not new_password:
            return jsonify({"error": "Email and new password are required"}), 400

        # Validate email format (basic validation)
        if "@" not in email or "." not in email.split("@")[-1]:
            return jsonify({"error": "Invalid email format"}), 400

        # Validate password length
        if len(new_password) < 6:
            return jsonify({"error": "Password must be at least 6 characters long"}), 400

        # Find user by email
        user = mongo.db.users.find_one({"email": email})
        if not user:
            return jsonify({"error": "No user found with this email address"}), 404

        # Hash the new password
        hashed_password = bcrypt.generate_password_hash(new_password).decode("utf-8")

        # Update user's password in MongoDB
        result = mongo.db.users.update_one(
            {"email": email},
            {
                "$set": {
                    "password": hashed_password,
                    "password_updated_at": datetime.datetime.utcnow()
                }
            }
        )

        if result.modified_count == 0:
            return jsonify({"error": "Failed to update password"}), 500

        return jsonify({
            "message": "Password reset successfully",
            "username": user["username"]
        }), 200

    except Exception as e:
        print(f"Error in forgot_password: {str(e)}")
        return jsonify({"error": "An error occurred while resetting the password"}), 500


# ---------------- UPDATE PROFILE ----------------
@app.route("/api/update_profile/<username>", methods=["PUT"])
def update_profile(username):
    try:
        data = request.get_json(silent=True) or {}
        allowed_fields = ["email", "username", "city", "address", "zipcode"]
        update_data = {f: data[f].strip() for f in allowed_fields if data.get(f) and data.get(f).strip()}

        if not update_data:
            return jsonify({"error": "No valid fields to update"}), 400

        # Validate user existence
        user = mongo.db.users.find_one({"username": username})
        if not user:
            return jsonify({"error": "User not found"}), 404

        # Validate email format if provided
        if "email" in update_data:
            email = update_data["email"]
            if "@" not in email or "." not in email.split("@")[-1]:
                return jsonify({"error": "Invalid email format"}), 400
            
            # Prevent duplicate email
            existing = mongo.db.users.find_one({"email": email, "username": {"$ne": username}})
            if existing:
                return jsonify({"error": "Email already in use"}), 400

        # Validate username if provided
        if "username" in update_data:
            new_username = update_data["username"]
            if len(new_username) < 3:
                return jsonify({"error": "Username must be at least 3 characters"}), 400
            
            # Prevent duplicate username
            existing = mongo.db.users.find_one({"username": new_username, "_id": {"$ne": user["_id"]}})
            if existing:
                return jsonify({"error": "Username already taken"}), 400

        # Validate zipcode if provided
        if "zipcode" in update_data:
            zipcode = update_data["zipcode"]
            if zipcode and not zipcode.isdigit():
                return jsonify({"error": "ZIP code must contain only digits"}), 400
            if zipcode and len(zipcode) not in [5, 6]:
                return jsonify({"error": "ZIP code must be 5-6 digits"}), 400

        # Add update timestamp
        update_data["updated_at"] = datetime.datetime.utcnow()

        # Apply update
        result = mongo.db.users.update_one({"username": username}, {"$set": update_data})

        if result.modified_count == 0:
            return jsonify({"error": "No changes detected"}), 400

        # Get updated user data (use new username if it was changed)
        final_username = update_data.get("username", username)
        updated_user = mongo.db.users.find_one({"username": final_username}, {"_id": 0, "password": 0})
        
        return jsonify({
            "message": "Profile updated successfully",
            "user": updated_user
        }), 200

    except Exception as e:
        print(f"Error in update_profile: {str(e)}")
        return jsonify({"error": "Failed to update profile"}), 500


# ---------------- GET ISSUES (with optional category filter) ----------------
@app.route("/api/issues", methods=["GET"])
def get_issues():
    try:
        # Get optional category filter from query parameters
        category_filter = request.args.get('category')
        
        # Build MongoDB query
        query = {}
        if category_filter:
            query["category"] = category_filter.strip()
        
        # Fetch issues from MongoDB with optional category filter, sorted by date (newest first)
        issues_cursor = mongo.db.issues.find(query).sort("date_reported", -1)
        issues_list = []
        
        for issue in issues_cursor:
            # Convert ObjectId to string and format data for frontend
            issue_data = {
                "id": str(issue["_id"]),
                "title": f"{issue.get('locality', '')}, {issue.get('zipcode', '')}",
                "description": issue.get("description", ""),
                "date": format_date(issue.get("date_reported", "")),
                "author": issue.get("reported_by", "Anonymous"),
                "locality": issue.get("locality", ""),
                "zipcode": issue.get("zipcode", ""),
                "status": issue.get("status", "Reported"),
                "category": issue.get("category", "Uncategorized"),  # Include category field
                "tags": ["Corporator", "MLA", "MP"],  # Default tags, you can modify this logic
                "votes": issue.get("likes", 0),  # Use 'likes' from database or default to 0
                "image": f"/{issue.get('image_url', '')}" if issue.get('image_url') else None
            }
            issues_list.append(issue_data)
        
        message = "Issues fetched successfully"
        if category_filter:
            message = f"Issues for category '{category_filter}' fetched successfully"
        
        return jsonify({
            "message": message,
            "issues": issues_list,
            "count": len(issues_list),
            "category": category_filter
        }), 200

    except Exception as e:
        print(f"Error fetching issues: {str(e)}")
        return jsonify({"error": "Failed to fetch issues"}), 500


# ---------------- GET MY ISSUES ----------------
@app.route("/api/my_issues/<username>", methods=["GET"])
def get_my_issues(username):
    try:
        # Validate username parameter
        if not username or not username.strip():
            return jsonify({"error": "Username is required"}), 400

        # Fetch issues from MongoDB for the specific user, sorted by date (newest first)
        issues_cursor = mongo.db.issues.find({"reported_by": username.strip()}).sort("date_reported", -1)
        issues_list = []
        
        for issue in issues_cursor:
            # Convert ObjectId to string and format data for frontend
            issue_data = {
                "id": str(issue["_id"]),
                "title": f"{issue.get('locality', '')}, {issue.get('zipcode', '')}",
                "description": issue.get("description", ""),
                "date": format_date(issue.get("date_reported", "")),
                "author": issue.get("reported_by", "Anonymous"),
                "locality": issue.get("locality", ""),
                "zipcode": issue.get("zipcode", ""),
                "status": issue.get("status", "Reported"),
                "category": issue.get("category", "Uncategorized"),  # Include category field
                "tags": ["Corporator", "MLA", "MP"],  # Default tags, you can modify this logic
                "votes": issue.get("likes", 0),  # Use 'likes' from database or default to 0
                "image": f"/{issue.get('image_url', '')}" if issue.get('image_url') else None
            }
            issues_list.append(issue_data)
        
        return jsonify({
            "message": f"Issues for user '{username}' fetched successfully",
            "issues": issues_list,
            "count": len(issues_list),
            "username": username
        }), 200

    except Exception as e:
        print(f"Error fetching user issues: {str(e)}")
        return jsonify({"error": "Failed to fetch user issues"}), 500


# ---------------- LIKE ISSUE ----------------
@app.route("/api/issues/<issue_id>/like", methods=["POST"])
def like_issue(issue_id):
    try:
        # Validate ObjectId format
        if not ObjectId.is_valid(issue_id):
            return jsonify({"error": "Invalid issue ID format"}), 400
        
        # Convert string ID to ObjectId
        object_id = ObjectId(issue_id)
        
        # Check if issue exists
        issue = mongo.db.issues.find_one({"_id": object_id})
        if not issue:
            return jsonify({"error": "Issue not found"}), 404
        
        # Increment likes field (initialize to 1 if doesn't exist)
        result = mongo.db.issues.update_one(
            {"_id": object_id},
            {"$inc": {"likes": 1}}
        )
        
        if result.modified_count == 0:
            return jsonify({"error": "Failed to update likes"}), 500
        
        # Get updated likes count
        updated_issue = mongo.db.issues.find_one({"_id": object_id})
        updated_likes = updated_issue.get("likes", 1)
        
        return jsonify({
            "message": "Issue liked successfully",
            "likes": updated_likes,
            "issue_id": issue_id
        }), 200
        
    except Exception as e:
        print(f"Error in like_issue: {str(e)}")
        return jsonify({"error": "An error occurred while liking the issue"}), 500


# ---------------- UPDATE ISSUE STATUS (ADMIN ROUTE) ----------------
@app.route("/api/issues/<issue_id>/status", methods=["PUT"])
def update_issue_status(issue_id):
    try:
        # Validate ObjectId format
        if not ObjectId.is_valid(issue_id):
            return jsonify({"error": "Invalid issue ID format"}), 400
        
        # Convert string ID to ObjectId
        object_id = ObjectId(issue_id)
        
        # Get JSON data
        data = request.get_json()
        if not data or "status" not in data:
            return jsonify({"error": "Status field is required"}), 400
        
        new_status = data["status"].strip()
        
        # Validate status value
        valid_statuses = ["Reported", "In Progress", "Resolved"]
        if new_status not in valid_statuses:
            return jsonify({"error": f"Invalid status. Must be one of: {', '.join(valid_statuses)}"}), 400
        
        # Check if issue exists
        issue = mongo.db.issues.find_one({"_id": object_id})
        if not issue:
            return jsonify({"error": "Issue not found"}), 404
        
        # Update the status
        result = mongo.db.issues.update_one(
            {"_id": object_id},
            {"$set": {"status": new_status, "status_updated_at": datetime.datetime.utcnow()}}
        )
        
        if result.modified_count == 0:
            return jsonify({"error": "Failed to update status"}), 500
        
        return jsonify({
            "message": "Issue status updated successfully",
            "status": new_status,
            "issue_id": issue_id
        }), 200
        
    except Exception as e:
        print(f"Error in update_issue_status: {str(e)}")
        return jsonify({"error": "An error occurred while updating the issue status"}), 500


# ---------------- REPORT ISSUE (with AI hybrid prediction) ----------------
@app.route("/api/report_issue", methods=["POST"])
def report_issue():
    try:
        # Handle both multipart/form-data and JSON requests
        if request.content_type and 'multipart/form-data' in request.content_type:
            description = request.form.get("description", "").strip()
            locality = request.form.get("locality")
            zipcode = request.form.get("zipcode")
            reported_by = request.form.get("reported_by")
            image_file = request.files.get("image")
        else:
            data = request.get_json()
            if not data:
                return jsonify({"error": "No data provided"}), 400
            
            description = data.get("description", "").strip()
            locality = data.get("locality")
            zipcode = data.get("zipcode")
            reported_by = data.get("reported_by")
            image_file = None

        # Either description or image must be provided
        has_description = bool(description and len(description) >= 10)
        has_image = bool(image_file and image_file.filename)

        if not has_description and not has_image:
            return jsonify({"error": "Please provide either a description (minimum 10 characters) or an image"}), 400

        # Validate required fields
        if not locality or not zipcode:
            return jsonify({"error": "Missing required fields: locality and zipcode"}), 400

        # Validate description if provided
        if description and len(description) < 10:
            return jsonify({"error": "Description must be at least 10 characters"}), 400

        # Validate zipcode format (5-6 digits)
        if not zipcode.strip().isdigit() or len(zipcode.strip()) not in [5, 6]:
            return jsonify({"error": "ZIP code must be 5-6 digits"}), 400

        # ---------------- Image Handling ----------------
        image_url = None
        image_path = "placeholder.jpg"  # Default placeholder for NLP-only cases

        if has_image:
            image_file.seek(0, os.SEEK_END)
            file_size = image_file.tell()
            image_file.seek(0)

            if file_size > MAX_FILE_SIZE:
                return jsonify({"error": "Image size should be less than 5MB"}), 400

            if allowed_file(image_file.filename):
                file_extension = image_file.filename.rsplit('.', 1)[1].lower()
                unique_filename = f"{uuid.uuid4().hex}.{file_extension}"
                image_path = os.path.join(UPLOAD_FOLDER, unique_filename)

                try:
                    image_file.save(image_path)
                    image_url = f"issues/{unique_filename}"  # For frontend access
                except Exception as e:
                    print(f"Error saving image: {e}")
                    return jsonify({"error": "Failed to save image"}), 500
            else:
                return jsonify({"error": "Invalid file type. Only PNG, JPG, and JPEG are allowed"}), 400

        # ---------------- AI Prediction ----------------
        try:
            from predictor import predict_category  # Import here to avoid circular import issues
            result = predict_category(description, image_path)
            category = result.get("category", "Uncategorized")
            source = result.get("source", "Unknown")
        except Exception as e:
            print(f"Error in AI prediction: {str(e)}")
            category = "Uncategorized"
            source = "Fallback"

        # ---------------- Save to MongoDB ----------------
        issue = {
            "description": description if description else "",
            "locality": locality.strip(),
            "zipcode": zipcode.strip(),
            "category": category.strip(),
            "source": source,
            "image_url": image_url,
            "reported_by": reported_by.strip() if reported_by else "Anonymous",
            "status": "Reported",
            "likes": 0,
            "date_reported": datetime.datetime.utcnow()
        }

        result = mongo.db.issues.insert_one(issue)

        if result.inserted_id:
            return jsonify({
                "message": "Issue reported successfully",
                "issue_id": str(result.inserted_id),
                "category": category,
                "source": source
            }), 201
        else:
            return jsonify({"error": "Failed to save issue"}), 500

    except Exception as e:
        print(f"Error in report_issue: {str(e)}")
        return jsonify({"error": "An error occurred while processing your request"}), 500

    
# ---------------- GET ISSUES SUMMARY ----------------
@app.route("/api/issues/summary", methods=["GET"])
def get_issues_summary():
    try:
        # Get optional category filter from query parameters
        category_filter = request.args.get('category')
        
        # Build MongoDB query
        query = {}
        if category_filter:
            query["category"] = category_filter.strip()
        
        # Count issues by status with optional category filter
        reported_count = mongo.db.issues.count_documents({**query, "status": "Reported"})
        in_progress_count = mongo.db.issues.count_documents({**query, "status": "In Progress"})
        resolved_count = mongo.db.issues.count_documents({**query, "status": "Resolved"})
        
        # Calculate total issues
        total_issues = reported_count + in_progress_count + resolved_count
        
        # Calculate response rate (percentage of resolved issues)
        response_rate = round((resolved_count / total_issues * 100), 2) if total_issues > 0 else 0
        
        result = {
            "reported": reported_count,
            "in_progress": in_progress_count,
            "resolved": resolved_count,
            "response_rate": response_rate,
            "total": total_issues
        }
        
        if category_filter:
            result["category"] = category_filter
        
        return jsonify(result), 200

    except Exception as e:
        print(f"Error fetching issues summary: {str(e)}")
        return jsonify({
            "reported": 0,
            "in_progress": 0,
            "resolved": 0,
            "response_rate": 0,
            "total": 0
        }), 500


# ---------------- GET CATEGORIES ----------------
@app.route("/api/categories", methods=["GET"])
def get_categories():
    try:
        # Get distinct categories from the database
        categories = mongo.db.issues.distinct("category")
        
        # Define standard categories
        standard_categories = [
            "Infrastructure & Utilities",
            "Sanitation & Waste Management", 
            "Public Health & Hygiene"
        ]
        
        # Combine standard categories with any custom ones from database
        all_categories = list(set(standard_categories + [cat for cat in categories if cat not in standard_categories]))
        
        # Get issue count for each category
        category_stats = []
        for category in all_categories:
            count = mongo.db.issues.count_documents({"category": category})
            if count > 0:  # Only include categories that have issues
                category_stats.append({
                    "name": category,
                    "count": count
                })
        
        # Sort by count (descending)
        category_stats.sort(key=lambda x: x['count'], reverse=True)
        
        return jsonify({
            "message": "Categories fetched successfully",
            "categories": category_stats,
            "total_categories": len(category_stats)
        }), 200

    except Exception as e:
        print(f"Error fetching categories: {str(e)}")
        return jsonify({"error": "Failed to fetch categories"}), 500


# ---------------- DELETE ISSUE ----------------
@app.route("/api/issues/<issue_id>", methods=["DELETE"])
def delete_issue(issue_id):
    try:
        # Validate ObjectId format
        if not ObjectId.is_valid(issue_id):
            return jsonify({"error": "Invalid issue ID format"}), 400
        
        # Convert string ID to ObjectId
        object_id = ObjectId(issue_id)
        
        # Check if issue exists
        issue = mongo.db.issues.find_one({"_id": object_id})
        if not issue:
            return jsonify({"error": "Issue not found"}), 404
        
        # Delete the image file if it exists
        if issue.get('image_url'):
            image_path = os.path.join(UPLOAD_FOLDER, os.path.basename(issue['image_url']))
            if os.path.exists(image_path):
                try:
                    os.remove(image_path)
                    print(f"Deleted image file: {image_path}")
                except Exception as e:
                    print(f"Warning: Could not delete image file {image_path}: {str(e)}")
        
        # Delete the issue from MongoDB
        result = mongo.db.issues.delete_one({"_id": object_id})
        
        if result.deleted_count == 0:
            return jsonify({"error": "Failed to delete issue"}), 500
        
        return jsonify({
            "message": "Issue deleted successfully",
            "issue_id": issue_id
        }), 200
        
    except Exception as e:
        print(f"Error in delete_issue: {str(e)}")
        return jsonify({"error": "An error occurred while deleting the issue"}), 500
    
# ---------------- GET ANALYTICS DATA (ADMIN ROUTE) ----------------
@app.route("/api/analytics", methods=["GET"])
def get_analytics():
    try:
        # Get optional category filter from query parameters
        category_filter = request.args.get('category')
        
        # Build MongoDB query
        query = {}
        if category_filter and category_filter != 'all':
            query["category"] = category_filter.strip()
        
        # Count issues by status with optional category filter
        reported_count = mongo.db.issues.count_documents({**query, "status": "Reported"})
        in_progress_count = mongo.db.issues.count_documents({**query, "status": "In Progress"})
        resolved_count = mongo.db.issues.count_documents({**query, "status": "Resolved"})
        
        # Calculate total issues
        total_issues = reported_count + in_progress_count + resolved_count
        
        # Get all available categories
        all_categories = mongo.db.issues.distinct("category")
        # Filter out empty or None categories
        categories = [cat for cat in all_categories if cat and cat.strip()]
        
        # Calculate response rate (percentage of resolved issues)
        response_rate = round((resolved_count / total_issues * 100), 2) if total_issues > 0 else 0
        
        result = {
            "reported": reported_count,
            "in_progress": in_progress_count,
            "resolved": resolved_count,
            "categories": sorted(categories),
            "total": total_issues,
            "response_rate": response_rate
        }
        
        if category_filter and category_filter != 'all':
            result["filtered_category"] = category_filter
        
        return jsonify(result), 200

    except Exception as e:
        print(f"Error fetching analytics: {str(e)}")
        return jsonify({
            "error": "Failed to fetch analytics data",
            "reported": 0,
            "in_progress": 0,
            "resolved": 0,
            "categories": [],
            "total": 0,
            "response_rate": 0
        }), 500


if __name__ == "__main__":
    app.run(debug=True)