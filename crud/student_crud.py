"""
Student CRUD Operations Module
Implements Create, Read, Update, Delete operations for Student model
"""
import logging
from typing import Any, Dict, Optional

from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from models.student import Student

logger = logging.getLogger(__name__)


class StudentCRUD:
    """Class containing all CRUD operations for Student model"""

    @staticmethod
    def add_student(
        db: Session,
        name: str,
        age: int,
        course: str,
        email: str,
        phone_number: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Add a new student to the database
        """
        try:
            new_student = Student(
                name=name,
                age=age,
                course=course,
                email=email,
                phone_number=phone_number,
            )

            db.add(new_student)
            db.commit()
            db.refresh(new_student)

            logger.info(f"Student added successfully: {new_student.email}")

            return {
                'success': True,
                'message': 'Student added successfully',
                'data': new_student.to_dict(),
            }

        except IntegrityError as e:
            db.rollback()
            logger.error(f"Integrity error adding student: {str(e)}")

            if 'unique constraint' in str(e).lower() or 'duplicate key' in str(e).lower():
                return {
                    'success': False,
                    'message': f'Email {email} already exists',
                    'data': None,
                }

            return {
                'success': False,
                'message': 'Database integrity error',
                'data': None,
            }

        except ValueError as e:
            db.rollback()
            logger.error(f"Validation error: {str(e)}")
            return {
                'success': False,
                'message': str(e),
                'data': None,
            }

        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Database error adding student: {str(e)}")
            return {
                'success': False,
                'message': 'Database error occurred',
                'data': None,
            }

    @staticmethod
    def get_all_students(db: Session) -> Dict[str, Any]:
        try:
            students = db.query(Student).all()
            logger.info(f"Retrieved {len(students)} students")
            return {
                'success': True,
                'message': f'Retrieved {len(students)} students',
                'data': [student.to_dict() for student in students],
            }
        except SQLAlchemyError as e:
            logger.error(f"Database error retrieving students: {str(e)}")
            return {
                'success': False,
                'message': 'Database error occurred',
                'data': [],
            }

    @staticmethod
    def get_student_by_id(db: Session, student_id: int) -> Dict[str, Any]:
        try:
            student = db.query(Student).filter(Student.id == student_id).first()

            if student:
                logger.info(f"Student found: ID {student_id}")
                return {
                    'success': True,
                    'message': 'Student found',
                    'data': student.to_dict(),
                }
            else:
                logger.warning(f"Student not found: ID {student_id}")
                return {
                    'success': False,
                    'message': f'Student with ID {student_id} does not exist',
                    'data': None,
                }

        except SQLAlchemyError as e:
            logger.error(f"Database error retrieving student: {str(e)}")
            return {
                'success': False,
                'message': 'Database error occurred',
                'data': None,
            }

    @staticmethod
    def update_student(db: Session, student_id: int, **kwargs) -> Dict[str, Any]:
        try:
            student = db.query(Student).filter(Student.id == student_id).first()

            if not student:
                logger.warning(f"Student not found for update: ID {student_id}")
                return {
                    'success': False,
                    'message': f'Student with ID {student_id} does not exist',
                    'data': None,
                }

            updated_fields = []
            for key, value in kwargs.items():
                if value is not None and hasattr(student, key):
                    setattr(student, key, value)
                    updated_fields.append(key)

            if not updated_fields:
                return {
                    'success': False,
                    'message': 'No valid fields provided for update',
                    'data': None,
                }

            db.commit()
            db.refresh(student)

            logger.info(f"Student updated successfully: ID {student_id}, fields: {updated_fields}")

            return {
                'success': True,
                'message': f'Student updated successfully. Updated fields: {", ".join(updated_fields)}',
                'data': student.to_dict(),
            }

        except IntegrityError as e:
            db.rollback()
            logger.error(f"Integrity error updating student: {str(e)}")

            if 'unique constraint' in str(e).lower() or 'duplicate key' in str(e).lower():
                return {
                    'success': False,
                    'message': 'Email already exists',
                    'data': None,
                }

            return {
                'success': False,
                'message': 'Database integrity error',
                'data': None,
            }

        except ValueError as e:
            db.rollback()
            logger.error(f"Validation error: {str(e)}")
            return {
                'success': False,
                'message': str(e),
                'data': None,
            }

        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Database error updating student: {str(e)}")
            return {
                'success': False,
                'message': 'Database error occurred',
                'data': None,
            }

    @staticmethod
    def delete_student(db: Session, student_id: int) -> Dict[str, Any]:
        try:
            student = db.query(Student).filter(Student.id == student_id).first()

            if not student:
                logger.warning(f"Student not found for deletion: ID {student_id}")
                return {
                    'success': False,
                    'message': f'Student with ID {student_id} does not exist',
                    'data': None,
                }

            student_info = student.to_dict()
            db.delete(student)
            db.commit()

            logger.info(f"Student deleted successfully: ID {student_id}")

            return {
                'success': True,
                'message': f'Student with ID {student_id} deleted successfully',
                'data': student_info,
            }

        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Database error deleting student: {str(e)}")
            return {
                'success': False,
                'message': 'Database error occurred',
                'data': None,
            }

    @staticmethod
    def get_student_by_email(db: Session, email: str) -> Dict[str, Any]:
        try:
            student = db.query(Student).filter(Student.email == email.lower()).first()

            if student:
                logger.info(f"Student found by email: {email}")
                return {
                    'success': True,
                    'message': 'Student found',
                    'data': student.to_dict(),
                }
            else:
                return {
                    'success': False,
                    'message': f'Student with email {email} does not exist',
                    'data': None,
                }

        except SQLAlchemyError as e:
            logger.error(f"Database error retrieving student by email: {str(e)}")
            return {
                'success': False,
                'message': 'Database error occurred',
                'data': None,
            }
