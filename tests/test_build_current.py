import argparse
import contextlib
import importlib.util
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch


spec = importlib.util.spec_from_file_location('build_current', Path(__file__).parents[1] / 'tools/build_current.py')
build_current = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build_current)


class BuildTreeGuards(unittest.TestCase):
    def test_high_band_gain_default_and_opt_out(self):
        cases = (([], True), (['--weak-uhf-rx'], True), (['--no-weak-uhf-rx'], False))
        for options, enabled in cases:
            args = ['build_current.py', *options]
            with self.subTest(options=options), patch('sys.argv', args), \
                    patch.object(build_current, 'check_monitor_cw'), \
                    patch.object(build_current, 'prepare'), \
                    patch.object(build_current, 'out', side_effect=['eeb1b0ef', '1796523680']), \
                    patch.object(build_current, 'run') as run:
                build_current.main()
                applied = [call.args[-1] for call in run.call_args_list
                           if call.args[:3] == ('git', 'apply', '--binary')]
                self.assertEqual(applied.count(build_current.PATCH_DIR / 'weak-uhf-rx.patch'), int(enabled))

    def test_phase2_tracking_requires_phase2_and_follows_simulcast(self):
        for options in ([], ['--p25-phase2'], ['--extended-fm']):
            with self.subTest(options=options), patch('sys.argv', ['build_current.py', *options]), \
                    patch.object(build_current, 'check_monitor_cw'), \
                    patch.object(build_current, 'prepare'), \
                    patch.object(build_current, 'out', side_effect=['eeb1b0ef', '1796523680']), \
                    patch.object(build_current, 'run') as run:
                build_current.main()
                applied = [call.args[-1].name for call in run.call_args_list
                           if call.args[:3] == ('git', 'apply', '--binary')]
                self.assertEqual(applied.count('capacity-plus.patch'), 1)
                self.assertEqual(applied.count('air-grid-dtmf.patch'), 1)
                self.assertEqual(applied.count('easy-controls.patch'), 1)
                self.assertEqual(applied.count('registry-make-env.patch'), 1)
                self.assertEqual(applied.count('factory-centered-scroll-ci.patch'), 1)
                self.assertEqual(applied.count('radio-issues-dec14.patch'), 1)
                self.assertEqual(applied.count('ysf-room-memory.patch'), 1)
                self.assertEqual(applied.count('p25-trunk-manual-hold.patch'), 1)
                self.assertLess(applied.index('ysf-wiresx-reply.patch'), applied.index('ysf-room-memory.patch'))
                tracking = 'p25-phase2-rx-tracking.patch'
                self.assertEqual(applied.count('wiresx-status-confirmation.patch'), 1)
                self.assertEqual(applied.count('extended-fm.patch'), int('--extended-fm' in options))
                if '--extended-fm' in options:
                    command = run.call_args_list[-1].args
                    self.assertIn('BUILD=build/dm32-ext-fm', command)
                    self.assertIn('GITVERSION=eeb1b0ef-xfm', command)
                    self.assertIn('CONFIG_SATELLITE_TLE=y', command)
                self.assertEqual(applied.count(tracking), int('--p25-phase2' in options))
                if '--p25-phase2' in options:
                    self.assertLess(applied.index('p25-simulcast.patch'), applied.index(tracking))

    def test_caller_extensions_build_with_the_registry_fix(self):
        # Every caller extension sets a CONFIG_ that other boards' checks refuse; the registry patch keeps it to dm32
        options = ['--extension', 'p25-gps', '--extension', 'ysf-gps']
        with patch('sys.argv', ['build_current.py', *options]), \
                patch.object(build_current, 'check_monitor_cw'), \
                patch.object(build_current, 'prepare'), \
                patch.object(build_current, 'out', side_effect=['eeb1b0ef', '1796523680']), \
                patch.object(build_current, 'run') as run:
            build_current.main()
            applied = [call.args[-1].name for call in run.call_args_list
                       if call.args[:3] == ('git', 'apply', '--binary')]
            make = next(call.args for call in run.call_args_list if call.args[0] == 'make')
            self.assertLess(applied.index('registry-make-env.patch'), applied.index('p25-caller-position.patch'))
            self.assertIn('CONFIG_P25_GPS=y', make)
            self.assertIn('CONFIG_YSF_GPS=y', make)

    def test_refuses_nonempty_directory_without_initializing_git(self):
        with TemporaryDirectory() as directory:
            tree = Path(directory)
            existing = tree / 'backup.txt'
            existing.write_text('keep this file', encoding='utf-8')
            with patch.object(build_current, 'run') as run:
                run.side_effect = AssertionError('Git ran in a nonempty directory')
                with self.assertRaisesRegex(SystemExit, 'not empty'):
                    build_current.prepare(tree)
                run.assert_not_called()
            self.assertEqual(existing.read_text(encoding='utf-8'), 'keep this file')
            self.assertFalse((tree / '.git').exists())



class BuildSourceMetadata(unittest.TestCase):
    def setUp(self):
        self.parser = argparse.ArgumentParser()

    def metadata(self, version=None, timestamp=None):
        args = argparse.Namespace(source_version=version, source_date_epoch=timestamp)
        return build_current.source_metadata(self.parser, args)

    def test_archive_uses_explicit_commit_and_timestamp_without_git(self):
        with patch.object(build_current, 'out') as out:
            self.assertEqual(
                self.metadata('1d4d279d092c0d54afd8b54e9d210e0397961713', 1796249347),
                ('1d4d279d', '1796249347'),
            )
            out.assert_not_called()

    def test_archive_without_metadata_never_uses_parent_git_checkout(self):
        with TemporaryDirectory() as directory:
            parent = Path(directory)
            (parent / '.git').mkdir()
            archive = parent / 'archive'
            archive.mkdir()
            with patch.object(build_current, 'ROOT', archive), patch.object(build_current, 'out') as out:
                with contextlib.redirect_stderr(io.StringIO()) as stderr, self.assertRaises(SystemExit):
                    self.metadata()
                self.assertIn('source archives require', stderr.getvalue())
                out.assert_not_called()

    def test_incomplete_or_invalid_metadata_is_rejected(self):
        for version, timestamp in [('1d4d279d', None), (None, 0), ('not-a-commit', 0), ('1d4d279d', 2**32)]:
            with self.subTest(version=version, timestamp=timestamp):
                with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                    self.metadata(version, timestamp)

    def test_checkout_uses_git_metadata_by_default(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / '.git').mkdir()
            with patch.object(build_current, 'ROOT', root), patch.object(
                build_current, 'out', side_effect=['1d4d279d', '1796249347']
            ):
                self.assertEqual(self.metadata(), ('1d4d279d', '1796249347'))


if __name__ == '__main__':
    unittest.main()
