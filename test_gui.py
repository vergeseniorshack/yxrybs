# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
"""Integration tests for the actual Tk screens and session transitions."""
import tempfile
import unittest
from app import App
from engine import NAMES, LEVELS
from extra_questions import EXTRA_NAMES


class DesktopFlow(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.app=App(self.tmp.name); self.app.update(); self.app.withdraw()
        self.errors=[]
        self.app.report_callback_exception=lambda *err:self.errors.append(err)

    def tearDown(self):
        self.app.update_idletasks(); self.app.close_app(); self.tmp.cleanup()
        self.assertEqual(self.errors,[])

    def start(self,mode='Practice'):
        self.app.mode_var.set(mode); self.app.start(); self.app.update()

    def test_practice_results_continue(self):
        self.start()
        for _ in range(20):
            self.app.answer_var.set(self.app.attempt.question.display_answer)
            self.app.submit(); self.assertTrue(self.app.attempt.solved)
            self.app.next_question(); self.app.update()
        self.assertEqual(self.app.page,'results')
        self.assertEqual(self.app.session.summary()['clean'],20)
        self.app.continue_session(); self.app.update()
        self.assertEqual(self.app.page,'drill')
        self.assertEqual(len(self.app.session.records),0)

    def test_solution_skip_and_review(self):
        self.start()
        self.app.show_solution(); self.app.enter(); self.app.skip(); self.app.finish()
        self.assertEqual(self.app.session.summary()['assisted'],1)
        self.app.start_review(); self.app.update()
        count=self.app.session.target
        for _ in range(count):
            self.app.answer_var.set(self.app.attempt.question.display_answer)
            self.app.submit(); self.app.enter(); self.app.update()
        self.assertEqual(self.app.page,'results'); self.assertEqual(self.app.store.review(),[])
        self.app.progress(); self.app.update(); self.assertEqual(self.app.page,'progress')

    def test_timer_expires_without_accepting_late_answer(self):
        self.start('Timed sprint')
        self.app.session.started-=121
        self.app.answer_var.set(self.app.attempt.question.display_answer)
        self.app.submit(); self.app.update()
        self.assertEqual(self.app.page,'results')
        self.assertEqual(self.app.session.summary()['clean'],0)
        self.assertEqual(self.app.session.records[-1]['status'],'expired')

    def test_closed_progress_persists(self):
        self.start(); self.app.show_solution(); self.app.close_app()
        self.app=App(self.tmp.name); self.app.update(); self.app.withdraw()
        self.assertEqual(len(self.app.store.review()),1)

    def test_new_skills_are_selectable_and_solutions_render(self):
        for family in EXTRA_NAMES:
            for level in LEVELS:
                self.app.home()
                self.app.track_var.set('Mixed practice'); self.app.update_skills()
                self.assertIn(NAMES[family],self.app.skill_box['values'])
                self.app.skill_var.set(NAMES[family]); self.app.level_var.set(level)
                self.app.start(); self.app.update()
                self.assertEqual(self.app.attempt.question.family,family)
                self.app.show_solution(); self.app.update()
                shown=self.app.solution_text.get('1.0','end')
                self.assertIn('QUICK CHECK',shown)
                self.assertIn('COMMON MISTAKE',shown)
                self.assertEqual(str(self.app.answer_entry.cget('state')),'disabled')
                self.app.finish()

    def test_full_solution_does_not_leak_answers_or_change_scoring(self):
        self.start()
        self.app.open_solution()
        self.assertIsNone(self.app.solution_window)
        self.app.show_solution(); self.app.open_solution(); self.app.update()
        window=self.app.solution_window
        self.assertTrue(window.winfo_exists())
        self.assertIn('WHY THIS WORKS',self.app.full_solution_text.get('1.0','end'))
        self.assertTrue(self.app.attempt.assisted)
        self.assertEqual(self.app.attempt.tries,0)
        self.app.open_solution()
        self.assertIs(self.app.solution_window,window)
        self.app.next_question(); self.app.update()
        self.assertIsNone(self.app.solution_window)
        self.assertEqual(self.app.session.summary()['assisted'],1)
        self.assertFalse(self.app.solution_visible)
        self.assertEqual(str(self.app.full_solution_button.cget('state')),'disabled')


if __name__=='__main__': unittest.main(verbosity=2)
