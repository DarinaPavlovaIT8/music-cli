"""Тесты настройки логирования (ЛР 11, этап 1)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import contextlib  # noqa: E402
import io  # noqa: E402
import logging  # noqa: E402
import tempfile  # noqa: E402
import unittest  # noqa: E402
from logging.handlers import RotatingFileHandler  # noqa: E402

from musiccli.logger import setup_logging  # noqa: E402


class TestSetupLogging(unittest.TestCase):
    """Проверка функции setup_logging()."""

    def setUp(self) -> None:
        # консольный обработчик пишет в stderr — глушим, чтобы не мусорить в выводе тестов
        self._stderr = contextlib.redirect_stderr(io.StringIO())
        self._stderr.__enter__()
        self._tmp = tempfile.TemporaryDirectory()
        self.log_file = Path(self._tmp.name) / "nested" / "app.log"

    def tearDown(self) -> None:
        logger = logging.getLogger("musiccli")
        for handler in list(logger.handlers):
            logger.removeHandler(handler)
            handler.close()
        logger.propagate = True
        self._tmp.cleanup()
        self._stderr.__exit__(None, None, None)

    @staticmethod
    def _console(logger: logging.Logger) -> logging.Handler:
        return next(
            h for h in logger.handlers if not isinstance(h, logging.FileHandler)
        )

    def test_creates_two_handlers_and_log_dir(self) -> None:
        logger = setup_logging(self.log_file)
        self.assertEqual(len(logger.handlers), 2)
        self.assertTrue(self.log_file.parent.exists())

    def test_console_level_info_by_default(self) -> None:
        logger = setup_logging(self.log_file, verbose=False)
        self.assertEqual(self._console(logger).level, logging.INFO)

    def test_console_level_debug_when_verbose(self) -> None:
        logger = setup_logging(self.log_file, verbose=True)
        self.assertEqual(self._console(logger).level, logging.DEBUG)

    def test_file_always_gets_debug(self) -> None:
        logger = setup_logging(self.log_file, verbose=False)
        logger.debug("отладочное")
        logger.info("информация")
        logger.warning("предупреждение")
        logger.error("ошибка")
        text = self.log_file.read_text(encoding="utf-8")
        for level in ("DEBUG", "INFO", "WARNING", "ERROR"):
            self.assertIn(f"[{level}]", text)

    def test_format(self) -> None:
        logger = setup_logging(self.log_file)
        logger.info("привет")
        line = self.log_file.read_text(encoding="utf-8").splitlines()[0]
        # [YYYY-MM-DD HH:MM:SS] [INFO] привет
        self.assertRegex(line, r"^\[\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\] \[INFO\] привет$")

    def test_file_is_appended_not_overwritten(self) -> None:
        setup_logging(self.log_file).info("первый запуск")
        setup_logging(self.log_file).info("второй запуск")
        text = self.log_file.read_text(encoding="utf-8")
        self.assertIn("первый запуск", text)
        self.assertIn("второй запуск", text)

    def test_repeated_setup_does_not_duplicate_handlers(self) -> None:
        setup_logging(self.log_file)
        logger = setup_logging(self.log_file)
        self.assertEqual(len(logger.handlers), 2)
        logger.info("одна строка")
        text = self.log_file.read_text(encoding="utf-8")
        self.assertEqual(text.count("одна строка"), 1)

    def test_file_handler_rotates_and_appends(self) -> None:
        logger = setup_logging(self.log_file)
        handler = next(h for h in logger.handlers if isinstance(h, RotatingFileHandler))
        self.assertEqual(handler.mode, "a")
        self.assertGreater(handler.maxBytes, 0)

    def test_child_logger_goes_to_same_file(self) -> None:
        setup_logging(self.log_file)
        logging.getLogger("musiccli.pipeline.processor").warning("из дочернего")
        self.assertIn("из дочернего", self.log_file.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
