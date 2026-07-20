"""
Student Model Module
Defines the Student table schema using SQLAlchemy ORM
"""
import re

from sqlalchemy import CheckConstraint, Column, Integer, String
from sqlalchemy.orm import validates

from config.database import Base


class Student(Base):
    """
    Student model representing the students table

    Fields:
        id: Primary key, auto-increment
        name: Student's full name
        age: Student's age (must be positive)
        course: Course enrolled in
        email: Unique email address
        phone_number: Optional contact number
    """

    __tablename__ = 'students'

    # Table columns
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), nullable=False, index=True)
    age = Column(Integer, nullable=False)
    course = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    phone_number = Column(String(20), nullable=True, index=True)

    # Table constraints
    __table_args__ = (
        CheckConstraint('age > 0 AND age < 150', name='check_age_valid'),
        CheckConstraint(
            "email ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Z|a-z]{2,}$'",
            name='check_email_format',
        ),
    )

    @validates('email')
    def validate_email(self, key, email):
        """Validate email format using regex"""
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, email):
            raise ValueError(f"Invalid email format: {email}")
        return email.lower()  # Store emails in lowercase

    @validates('phone_number')
    def validate_phone_number(self, key, phone_number):
        """Validate phone number if provided."""
        if phone_number is None:
            return phone_number

        cleaned = phone_number.strip()
        if not cleaned:
            return None

        if not re.match(r'^\+?[0-9]{10,15}$', cleaned):
            raise ValueError(f"Invalid phone number format: {phone_number}")
        return cleaned

    @validates('age')
    def validate_age(self, key, age):
        """Validate age is within reasonable range"""
        if age <= 0 or age >= 150:
            raise ValueError(f"Age must be between 1 and 149, got: {age}")
        return age

    @validates('name')
    def validate_name(self, key, name):
        """Validate name is not empty"""
        if not name or not name.strip():
            raise ValueError("Name cannot be empty")
        return name.strip()

    @validates('course')
    def validate_course(self, key, course):
        """Validate course is not empty"""
        if not course or not course.strip():
            raise ValueError("Course cannot be empty")
        return course.strip()

    def to_dict(self):
        """Convert model instance to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'age': self.age,
            'course': self.course,
            'email': self.email,
            'phone_number': self.phone_number,
        }

    def __repr__(self):
        """String representation of Student object"""
        return f"<Student(id={self.id}, name='{self.name}', email='{self.email}')>"
