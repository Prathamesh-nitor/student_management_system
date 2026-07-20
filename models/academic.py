"""
Academic Model Module
Defines Course and Enrollment tables for the student management system.
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, CheckConstraint, func
from sqlalchemy.orm import relationship, validates

from config.database import Base


class Course(Base):
    """Represents a course offered in the system."""

    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    code = Column(String(20), unique=True, nullable=False, index=True)
    name = Column(String(120), nullable=False, index=True)
    description = Column(Text, nullable=True)
    credits = Column(Integer, nullable=False, default=3)
    is_active = Column(Integer, nullable=False, default=1)

    __table_args__ = (
        CheckConstraint("credits > 0 AND credits <= 10", name="check_course_credits_valid"),
        CheckConstraint("is_active IN (0, 1)", name="check_course_active_flag"),
    )

    enrollments = relationship("Enrollment", back_populates="course", cascade="all, delete-orphan")

    @validates("code")
    def validate_code(self, key, code):
        if not code or not code.strip():
            raise ValueError("Course code cannot be empty")
        return code.strip().upper()

    @validates("name")
    def validate_name(self, key, name):
        if not name or not name.strip():
            raise ValueError("Course name cannot be empty")
        return name.strip()

    @validates("credits")
    def validate_credits(self, key, credits):
        if credits <= 0 or credits > 10:
            raise ValueError("Credits must be between 1 and 10")
        return credits

    def to_dict(self):
        return {
            "id": self.id,
            "code": self.code,
            "name": self.name,
            "description": self.description,
            "credits": self.credits,
            "is_active": bool(self.is_active),
        }

    def __repr__(self):
        return f"<Course(id={self.id}, code='{self.code}', name='{self.name}')>"


class Enrollment(Base):
    """Links a student to a course."""

    __tablename__ = "enrollments"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True)
    enrolled_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    status = Column(String(20), nullable=False, default="active")
    grade = Column(String(5), nullable=True)

    __table_args__ = (
        CheckConstraint(
            "status IN ('active', 'completed', 'dropped')",
            name="check_enrollment_status_valid",
        ),
    )

    student = relationship("Student")
    course = relationship("Course", back_populates="enrollments")

    @validates("status")
    def validate_status(self, key, status):
        allowed_statuses = {"active", "completed", "dropped"}
        if not status or status.lower() not in allowed_statuses:
            raise ValueError("Enrollment status must be active, completed, or dropped")
        return status.lower()

    @validates("grade")
    def validate_grade(self, key, grade):
        if grade is None:
            return grade
        cleaned = grade.strip().upper()
        allowed = {"A", "B", "C", "D", "F", "A+", "B+", "C+", "D+"}
        if cleaned not in allowed:
            raise ValueError("Grade must be a valid letter grade")
        return cleaned

    def to_dict(self):
        return {
            "id": self.id,
            "student_id": self.student_id,
            "course_id": self.course_id,
            "enrolled_at": self.enrolled_at.isoformat() if self.enrolled_at else None,
            "status": self.status,
            "grade": self.grade,
        }

    def __repr__(self):
        return f"<Enrollment(id={self.id}, student_id={self.student_id}, course_id={self.course_id})>"
