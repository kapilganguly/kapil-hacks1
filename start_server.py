from waitress import serve
from app import app, initialize_app
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

if __name__ == "__main__":
    try:
        logger.info("Initializing app (DB load + background tasks)...")
        initialize_app(start_background_tasks=True)
        logger.info("Initialization complete - starting waitress on 0.0.0.0:8080")
        serve(app, host='0.0.0.0', port=8080, threads=4)
    except Exception as e:
        logger.error(f"Failed to start server: {str(e)}")
        raise