from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# Import all models so that db.create_all() knows about every table
from models.user import User
from models.staff_profile import StaffProfile
from models.trek import Trek
from models.booking import Booking
from models.notification import Notification
