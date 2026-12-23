"""Django test runner that writes one JSON line per test result (H3-S3).

Use it instead of tests/runtests.py:
    S3_H3_OUT=results.jsonl python s3_h3_testrunner.py <django checkout> --parallel 1 <labels>
Each line is {"id": test.id(), "status": ...} with the status one
of ok, fail, error, skip, xfail, xpass.  Tests that fail to load appear as unittest.loader._FailedTest ids.
"""
import json
import os
import unittest



def _make_result_class(base):
    class S3Result(base):
        def _emit(self, test, status):
            path = os.environ.get("S3_H3_OUT")
            if not path:
                return
            with open(path, "a", encoding="utf-8") as fh:
                fh.write(json.dumps({"id": test.id(), "status": status}) + "\n")

        def addSuccess(self, test):
            super().addSuccess(test)
            self._emit(test, "ok")

        def addFailure(self, test, err):
            super().addFailure(test, err)
            self._emit(test, "fail")

        def addError(self, test, err):
            super().addError(test, err)
            self._emit(test, "error")

        def addSkip(self, test, reason):
            super().addSkip(test, reason)
            self._emit(test, "skip")

        def addExpectedFailure(self, test, err):
            super().addExpectedFailure(test, err)
            self._emit(test, "xfail")

        def addUnexpectedSuccess(self, test):
            super().addUnexpectedSuccess(test)
            self._emit(test, "xpass")

    return S3Result


def install():
    """Make Django's DiscoverRunner write the results of every test to S3_H3_OUT."""
    from django.test.runner import DiscoverRunner

    if getattr(DiscoverRunner, "_s3_h3", False):
        return
    orig = DiscoverRunner.get_resultclass

    def get_resultclass(self):
        return _make_result_class(orig(self) or unittest.TextTestResult)

    DiscoverRunner.get_resultclass = get_resultclass
    DiscoverRunner._s3_h3 = True


if __name__ == "__main__":
    # python s3_h3_testrunner.py <django checkout> [arguments of tests/runtests.py]
    import runpy
    import sys

    root = os.path.realpath(sys.argv[1])
    tests_dir = os.path.join(root, "tests")
    sys.path.insert(0, tests_dir)
    sys.path.insert(0, root)
    install()
    sys.argv = [os.path.join(tests_dir, "runtests.py")] + sys.argv[2:]
    runpy.run_path(sys.argv[0], run_name="__main__")
