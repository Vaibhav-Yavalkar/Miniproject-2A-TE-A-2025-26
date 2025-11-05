🗳️ CivicVoice

CivicVoice is a citizen engagement platform built with React (frontend), Flask (backend), and MongoDB (database). It allows users to report civic issues, track their status, and engage with the community through features like voting, likes, and category-based filtering. An admin dashboard provides tools to update issue statuses and monitor reports.

✨ Features
👤 User Features

1)Login / Signup with secure authentication (bcrypt).

2)Report issues with description, locality (manual or detect location), and image upload.


Categorize issues into:

*Infrastructure & Utilities

*Sanitation & Waste Management

*Public Health & Hygiene

-View issues in an interactive feed (Issues.jsx) with filters and sorting.
-Like issues (with persistence across sessions, count visible to all users).
-My Posts section to view and delete user’s own reported issues.


🛠️ Admin Features

#Admin login for privileged access.
#Change issue status to: Pending, In Progress, or Resolved.
#Monitor dashboard cards: Total issues, In Progress, Resolved, and response rate.


📍 Location Features

@Detect location automatically (via OpenStreetMap) when reporting issues.
@Auto-fill locality, city, and pincode fields.

💾 Backend Features
-Flask REST API (app.py) with routes for login, signup, reporting issues, fetching issues, likes, status updates, and deletion.

MongoDB collections:

~users (with name, username, email, password hash, address, etc.)
~issues (with description, locality, zipcode, category, status, likes, image path, etc.)


🚀 Tech Stack

#Frontend: React, React Router, Tailwind CSS, React Icons
#Backend: Flask, Flask-PyMongo, Flask-Bcrypt, Flask-CORS
#Database: MongoDB (Compass for management)
#Authentication: JWT / bcrypt hashing
#APIs: OpenStreetMap for location detection

⚙️ Installation
Clone the repository
git clone https://github.com/tanay2618/civicvoice.git
cd civicvoice

Backend setup

-Navigate to backend folder (if separated).
-Install dependencies:
-pip install -r requirements.txt


Run Flask server:

python app.py

Frontend setup

Navigate to frontend folder.
Install dependencies:
npm install
Start development server:
npm run dev

🛠️ Future Improvements

ML-based issue categorization from descriptions.
Notifications for status updates.
Analytics dashboard for admins.

Drive link to download AI models:
https://drive.google.com/drive/folders/1A1bR72PxxjbHbG1PmGd0zNikeP8FTbKR?usp=drive_link