"""
Database Configuration Module
Handles Supabase PostgreSQL connection with SQLAlchemy
"""
import os
import logging
from sqlalchemy import create_engine, event, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import SQLAlchemyError
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging (without exposing credentials)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Base class for declarative models
Base = declarative_base()

class DatabaseConfig:
    """
    Secure database configuration class for Supabase PostgreSQL
    Credentials are loaded from environment variables only
    """
    
    def __init__(self):
        """Initialize database configuration from environment variables"""
        self.db_user = os.getenv('DB_USER')
        self.db_password = os.getenv('DB_PASSWORD')
        self.db_host = os.getenv('DB_HOST')
        self.db_port = os.getenv('DB_PORT', '5432')
        self.db_name = os.getenv('DB_NAME')
        
        # Validate all required credentials are present
        self._validate_credentials()
        
        # Build connection string
        self.database_url = self._build_connection_string()
        
        # Create engine with connection pooling and security settings
        self.engine = self._create_engine()
        
        # Create session factory
        self.SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self.engine
        )
    
    def _validate_credentials(self):
        """Validate that all required credentials are present"""
        required_vars = {
            'DB_USER': self.db_user,
            'DB_PASSWORD': self.db_password,
            'DB_HOST': self.db_host,
            'DB_NAME': self.db_name
        }
        
        missing_vars = [var for var, value in required_vars.items() if not value]
        
        if missing_vars:
            error_msg = f"Missing required environment variables: {', '.join(missing_vars)}"
            logger.error(error_msg)
            raise ValueError(error_msg)
        
        logger.info("Database credentials validated successfully")
    
    def _build_connection_string(self):
        """Build PostgreSQL connection string securely"""
        # Use postgresql:// scheme for SQLAlchemy
        connection_string = (
            f"postgresql://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )
        
        # Log connection attempt without exposing credentials
        logger.info(f"Building connection to {self.db_host}:{self.db_port}/{self.db_name}")
        
        return connection_string
    
    def _create_engine(self):
        """Create SQLAlchemy engine with production settings"""
        try:
            engine = create_engine(
                self.database_url,
                pool_size=5,
                max_overflow=10,
                pool_pre_ping=True,  # Verify connections before using
                pool_recycle=3600,   # Recycle connections after 1 hour
                echo=False,          # Set to True for SQL query logging in development
                connect_args={
                    "connect_timeout": 10,
                    "options": "-c timezone=utc"
                }
            )
            
            # Add connection event listeners for logging
            @event.listens_for(engine, "connect")
            def receive_connect(dbapi_conn, connection_record):
                logger.info("Database connection established")
            
            @event.listens_for(engine, "close")
            def receive_close(dbapi_conn, connection_record):
                logger.info("Database connection closed")
            
            logger.info("Database engine created successfully")
            return engine
            
        except SQLAlchemyError as e:
            logger.error(f"Failed to create database engine: {str(e)}")
            raise
    
    def create_tables(self):
        """Create all tables defined in models"""
        try:
            Base.metadata.create_all(bind=self.engine)
            logger.info("Database tables created successfully")
        except SQLAlchemyError as e:
            logger.error(f"Failed to create tables: {str(e)}")
            raise
    
    def get_db(self):
        """
        Dependency function for FastAPI/Flask to get database session
        Ensures proper session cleanup
        """
        db = self.SessionLocal()
        try:
            yield db
        except SQLAlchemyError as e:
            logger.error(f"Database session error: {str(e)}")
            db.rollback()
            raise
        finally:
            db.close()
    
    def test_connection(self):
        """Test database connectivity"""
        try:
            with self.engine.connect() as connection:
                connection.execute(text("SELECT 1"))
            logger.info("Database connection test successful")
            return True
        except SQLAlchemyError as e:
            logger.error(f"Database connection test failed: {str(e)}")
            return False


# Global database configuration instance
db_config = DatabaseConfig()