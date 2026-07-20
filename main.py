"""
Student Management System - Main Application
Seeds sample data for students, courses, and enrollments.
"""
import logging

from config.database import db_config
from crud.student_crud import StudentCRUD
from models.academic import Course, Enrollment
from models.student import Student


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


def print_separator(title: str = ""):
    """Print a formatted separator."""
    print("=" * 70)
    if title:
        print(f"  {title}")
        print("=" * 70)


def print_result(result: dict):
    """Print operation result in a formatted way."""
    status = "SUCCESS" if result["success"] else "FAILED"
    print(f"{status}: {result['message']}")

    if result.get("data"):
        if isinstance(result["data"], list):
            print(f"Records found: {len(result['data'])}")
            for item in result["data"]:
                print(f"  - {item}")
        else:
            print(f"Data: {result['data']}")


def ensure_student(db, student_data):
    """Insert a student only if the email does not already exist."""
    existing = StudentCRUD.get_student_by_email(db, student_data["email"])
    if existing["success"]:
        print(f"SKIPPED STUDENT: {student_data['email']} already exists")
        return existing

    result = StudentCRUD.add_student(db, **student_data)
    print_result(result)
    return result


def ensure_course(db, course_data):
    """Insert a course only if the code does not already exist."""
    existing = db.query(Course).filter(Course.code == course_data["code"].upper()).first()
    if existing:
        print(f"SKIPPED COURSE: {course_data['code']} already exists")
        return {
            "success": True,
            "message": "Course already exists",
            "data": existing.to_dict(),
        }

    try:
        course = Course(**course_data)
        db.add(course)
        db.commit()
        db.refresh(course)
        result = {
            "success": True,
            "message": "Course added successfully",
            "data": course.to_dict(),
        }
        print_result(result)
        return result
    except Exception as e:
        db.rollback()
        logger.error(f"Error adding course {course_data['code']}: {str(e)}")
        return {
            "success": False,
            "message": str(e),
            "data": None,
        }


def ensure_enrollment(db, student_email, course_code, status="active", grade=None):
    """Insert an enrollment only if the student-course pair does not already exist."""
    student = db.query(Student).filter(Student.email == student_email.lower()).first()
    if not student:
        return {
            "success": False,
            "message": f"Student not found for enrollment: {student_email}",
            "data": None,
        }

    course = db.query(Course).filter(Course.code == course_code.upper()).first()
    if not course:
        return {
            "success": False,
            "message": f"Course not found for enrollment: {course_code}",
            "data": None,
        }

    existing = (
        db.query(Enrollment)
        .filter(Enrollment.student_id == student.id, Enrollment.course_id == course.id)
        .first()
    )
    if existing:
        print(f"SKIPPED ENROLLMENT: {student_email} -> {course_code} already exists")
        return {
            "success": True,
            "message": "Enrollment already exists",
            "data": existing.to_dict(),
        }

    try:
        enrollment = Enrollment(
            student_id=student.id,
            course_id=course.id,
            status=status,
            grade=grade,
        )
        db.add(enrollment)
        db.commit()
        db.refresh(enrollment)
        result = {
            "success": True,
            "message": "Enrollment added successfully",
            "data": enrollment.to_dict(),
        }
        print_result(result)
        return result
    except Exception as e:
        db.rollback()
        logger.error(f"Error adding enrollment {student_email} -> {course_code}: {str(e)}")
        return {
            "success": False,
            "message": str(e),
            "data": None,
        }


def print_all_table_data(db):
    """Print the current contents of the main tables."""
    print_separator("2. GET ALL STUDENTS")
    print_result(StudentCRUD.get_all_students(db))

    print_separator("3. GET ALL COURSES")
    courses = db.query(Course).order_by(Course.id).all()
    print_result({
        "success": True,
        "message": f"Retrieved {len(courses)} courses",
        "data": [course.to_dict() for course in courses],
    })

    print_separator("4. GET ALL ENROLLMENTS")
    enrollments = db.query(Enrollment).order_by(Enrollment.id).all()
    print_result({
        "success": True,
        "message": f"Retrieved {len(enrollments)} enrollments",
        "data": [enrollment.to_dict() for enrollment in enrollments],
    })


def main():
    """Main application workflow."""
    print_separator("STUDENT MANAGEMENT SYSTEM")
    print("Connecting to Supabase PostgreSQL Database...")

    if not db_config.test_connection():
        logger.error("Failed to connect to database. Please check your credentials.")
        return

    print("Database connection successful!")

    print("Creating database tables...")
    try:
        db_config.create_tables()
        print("Tables created successfully!")
    except Exception as e:
        logger.error(f"Failed to create tables: {str(e)}")
        return

    db = next(db_config.get_db())

    try:
        print_separator("1. ADD STUDENTS")
        students_to_add = [
            {
                "name": "Alice Johnson",
                "age": 20,
                "course": "Computer Science",
                "email": "alice.johnson@example.com",
                "phone_number": "+919876543210",
            },
            {
                "name": "Bob Smith",
                "age": 22,
                "course": "Mathematics",
                "email": "bob.smith@example.com",
                "phone_number": "+919876543211",
            },
            {
                "name": "Charlie Brown",
                "age": 19,
                "course": "Physics",
                "email": "charlie.brown@example.com",
                "phone_number": "+919876543212",
            },
            {
                "name": "Diana Prince",
                "age": 21,
                "course": "Engineering",
                "email": "diana.prince@example.com",
                "phone_number": "+919876543213",
            },
        ]
        for student_data in students_to_add:
            ensure_student(db, student_data)

        print_separator("2. ADD COURSES")
        courses_to_add = [
            {
                "code": "CS101",
                "name": "Introduction to Computer Science",
                "description": "Basics of programming and computational thinking.",
                "credits": 4,
                "is_active": 1,
            },
            {
                "code": "MATH201",
                "name": "Linear Algebra",
                "description": "Matrices, vector spaces, and linear transformations.",
                "credits": 3,
                "is_active": 1,
            },
            {
                "code": "PHY110",
                "name": "Fundamentals of Physics",
                "description": "Mechanics, motion, and basic physical laws.",
                "credits": 4,
                "is_active": 1,
            },
        ]
        for course_data in courses_to_add:
            ensure_course(db, course_data)

        print_separator("3. ADD ENROLLMENTS")
        enrollments_to_add = [
            {"student_email": "alice.johnson@example.com", "course_code": "CS101", "status": "active", "grade": None},
            {"student_email": "bob.smith@example.com", "course_code": "MATH201", "status": "active", "grade": None},
            {"student_email": "charlie.brown@example.com", "course_code": "PHY110", "status": "active", "grade": None},
            {"student_email": "diana.prince@example.com", "course_code": "CS101", "status": "active", "grade": None},
        ]
        for enrollment_data in enrollments_to_add:
            ensure_enrollment(db, **enrollment_data)

        print_all_table_data(db)
        print_separator("OPERATIONS COMPLETED SUCCESSFULLY")

    except Exception as e:
        logger.error(f"An error occurred: {str(e)}")
        db.rollback()

    finally:
        db.close()
        logger.info("Database session closed")


if __name__ == "__main__":
    main()
