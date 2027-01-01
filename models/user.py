from flask_login import UserMixin
from bson import ObjectId
from datetime import UTC, datetime, timedelta
import secrets
from extensions import mongo, bcrypt, login_manager

@login_manager.user_loader
def load_user(user_id):
    user = mongo.db.users.find_one({'_id': ObjectId(user_id)})
    return User(user) if user else None

class User(UserMixin):
    def __init__(self, user_doc):
        self.id               = str(user_doc['_id'])
        self.name             = user_doc.get('name', '')
        self.email            = user_doc.get('email', '')
        self.role             = user_doc.get('role', 'faculty')
        self.institution_type = user_doc.get('institution_type', 'engineering')
        self.avatar           = user_doc.get('avatar', '')
        self.google_id        = user_doc.get('google_id', '')
        self.phone            = user_doc.get('phone', '')
        self.department       = user_doc.get('department', '')
        self.bio              = user_doc.get('bio', '')

    @property
    def is_superadmin(self):
        return self.role == 'superadmin'

    @property
    def is_admin(self):
        return self.role in ('admin', 'superadmin') or self.is_superadmin

    @property
    def initials(self):
        parts = self.name.strip().split()
        if len(parts) >= 2:
            return (parts[0][0] + parts[-1][0]).upper()
        return self.name[:2].upper() if self.name else 'U'

    @staticmethod
    def create(name, email, password=None, role='faculty',
               institution_type='engineering', google_id='', avatar=''):
        hashed_pw = bcrypt.generate_password_hash(password).decode('utf-8') if password else ''
        doc = {
            'name': name, 'email': email,
            'password': hashed_pw, 'role': role,
            'institution_type': institution_type,
            'google_id': google_id,
            'phone': '', 'department': '', 'bio': '', 'avatar': avatar,
            'created_at': datetime.now(UTC)
        }
        result = mongo.db.users.insert_one(doc)
        return str(result.inserted_id)

    @staticmethod
    def find_by_email(email):
        return mongo.db.users.find_one({'email': email})

    @staticmethod
    def find_by_google_id(google_id):
        return mongo.db.users.find_one({'google_id': google_id})

    @staticmethod
    def link_google(user_id, google_id):
        result = mongo.db.users.update_one(
            {'_id': user_id, 'google_id': {'$in': [None, '']}},
            {'$set': {'google_id': google_id}}
        )
        return result.modified_count == 1

    @staticmethod
    def check_password(hashed_pw, password):
        if not hashed_pw:
            return False
        return bcrypt.check_password_hash(hashed_pw, password)

    @staticmethod
    def update_password(user_id, new_password):
        hashed = bcrypt.generate_password_hash(new_password).decode('utf-8')
        mongo.db.users.update_one({'_id': ObjectId(user_id)},
                                  {'$set': {'password': hashed}})

    @staticmethod
    def update_profile(user_id, data):
        allowed = ['name', 'phone', 'department', 'bio', 'avatar']
        update  = {k: v for k, v in data.items() if k in allowed}
        mongo.db.users.update_one({'_id': ObjectId(user_id)}, {'$set': update})

    @staticmethod
    def update_role(user_id, role):
        mongo.db.users.update_one({'_id': ObjectId(user_id)}, {'$set': {'role': role}})

    @staticmethod
    def update_institution(user_id, institution_type):
        mongo.db.users.update_one({'_id': ObjectId(user_id)},
                                  {'$set': {'institution_type': institution_type}})

    @staticmethod
    def delete(user_id):
        mongo.db.users.delete_one({'_id': ObjectId(user_id)})

    @staticmethod
    def get_all():
        return list(mongo.db.users.find().sort('created_at', -1))

    @staticmethod
    def count():
        return mongo.db.users.count_documents({})

    # ── OTP methods ──────────────────────────────────────────────────────────
    @staticmethod
    def set_otp(email):
        """Generate a 6-digit OTP valid for 10 minutes."""
        otp = f"{secrets.randbelow(1_000_000):06d}"
        mongo.db.users.update_one({'email': email}, {'$set': {
            'otp_hash': bcrypt.generate_password_hash(otp),
            'otp_expires': datetime.now(UTC) + timedelta(minutes=10),
            'otp_tries': 0,
        }})
        return otp

    @staticmethod
    def verify_otp(email, otp):
        result = (False, 'Incorrect or expired code. Request a new code if needed.')
        user = mongo.db.users.find_one_and_update(
            {'email': email, 'otp_expires': {'$gt': datetime.now(UTC)}, 'otp_tries': {'$lt': 5}},
            {'$inc': {'otp_tries': 1}})
        if not user or len(otp) != 6 or not bcrypt.check_password_hash(user['otp_hash'], otp):
            return result
        # Consume the challenge atomically, even if two requests arrive together.
        consumed = mongo.db.users.update_one(
            {'_id': user['_id'], 'otp_hash': user['otp_hash']},
            {'$unset': {'otp_hash': '', 'otp_expires': '', 'otp_tries': ''}})
        return (True, 'OTP verified.') if consumed.modified_count else result
