from dotenv import load_dotenv
load_dotenv()
import os
import logging
import config_defaults
import PIL.Image
if not hasattr(PIL.Image, 'ANTIALIAS'):
    PIL.Image.ANTIALIAS = PIL.Image.LANCZOS
from apscheduler.schedulers.blocking import BlockingScheduler
from src.orchestrator import ShortsOrchestrator
# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("logs/agent.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)
log = logging.getLogger(__name__)


def job():
    """Generate and upload one Short for each available song."""
    try:
        orch = ShortsOrchestrator()
        orch.run_batch()
    except Exception as e:
        log.error(f"Batch failed: {e}", exc_info=True)


if __name__ == "__main__":
    log.info("Starting Shorts Agent...")

    if os.environ.get("GITHUB_ACTIONS") == "true":
        # In GitHub Actions: run one cycle and exit
        job()
    else:
        # Local dev: run once, then schedule hourly
        job()
        sched = BlockingScheduler()
        sched.add_job(
            job,
            "interval",
            minutes=60,
            id="shorts_cycle",
            max_instances=1,
            coalesce=True,
        )
        log.info("Scheduler running. Ctrl+C to stop.")
        try:
            sched.start()
        except KeyboardInterrupt:
            log.info("Shutting down...")