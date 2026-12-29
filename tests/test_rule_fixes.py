"""Rules the engine had wrong, or played differently from the owner's rulings, one class each: winning while the Evil
Twin forbids it, an evil Mayor, the Devil's Advocate and the starpass, the Chef's Recluse, and what a drunk or poisoned
Evil Twin, King and Preacher do. The Pukka who chooses themself is in tests/test_bmr.py."""
import random
import unittest

from clocktower.characters import Script, rules
from clocktower.cli import protocol
from clocktower.state import Grimoire, State, chef_choice

from test_carousel import T1, T2, T3, T4, run
from test_interactions import Test

A, B, C, D, E, F, G = 'Alex', 'Blair', 'Casey', 'Drew', 'Ellis', 'Frankie', 'Gray'


def healthy(g, name):
    g.g.states = [s for s in g.g.states if s.target != name]


def kill(g, *names):
    for x in names:
        g.g[x].alive = False


class GoodCantWinTests(Test):
    """"Good can't win if you both live": the Evil Twin (Ellis) and the good twin (Blair)."""
    def twins(self, first=T1, others=(), extra=()):
        g = self.game([first, T2, T3, *(others or (T4, )), 'Evil Twin', 'Imp', 'Soldier'], extra=extra)
        g.g.notes['Twins'] = {E: B}
        return g

    def test_the_mayor(self):
        g = self.twins('Mayor')
        kill(g, C, D, G, F)  # the Mayor and the twins are left
        rules('Mayor').end_of_day(g, g.g[A])
        self.assertIsNone(g.g.winner)
        g.g[B].alive, g.g[C].alive = False, True  # one twin dead: the Mayor's team wins
        rules('Mayor').end_of_day(g, g.g[A])
        self.assertEqual(g.g.winner, 'good')

    def test_the_alsaahir_who_may_guess_again(self):
        g = self.twins('Alsaahir')
        guess = [{'player': E, 'character': 'Evil Twin'}, {'player': F, 'character': 'Imp'}]
        self.day(g, 2)
        rules('Alsaahir').act_publicly(g, A, None, guesses=guess)
        self.assertIsNone(g.g.winner)
        kill(g, E)
        self.day(g, 3)
        rules('Alsaahir').act_publicly(g, A, None, guesses=guess)
        self.assertEqual(g.g.winner, 'good')

    def test_a_drunk_evil_twin_forbids_nothing(self):
        g = self.twins('Mayor')
        kill(g, C, D, G, F)
        self.poison(E)
        rules('Mayor').end_of_day(g, g.g[A])
        self.assertEqual(g.g.winner, 'good')

    def test_the_demon_dead_and_only_the_twins_left_evil_wins(self):
        g = self.twins()
        kill(g, F, C, D, G)
        self.assertIsNone(g.g.check_victory())  # three alive: the game goes on
        kill(g, A)
        self.assertEqual(g.g.check_victory(), 'evil')

    def test_no_extra_day_for_the_mastermind_wherever_they_sit(self):
        for chars in (['Mastermind', T2, T3, T4, 'Evil Twin', 'Imp', 'Soldier'],
                      ['Soldier', T2, T3, T4, 'Evil Twin', 'Imp', 'Mastermind']):
            g = self.game(chars)
            g.g.notes['Twins'] = {E: B}
            g.execute(F)
            self.assertIsNone(g.g.winner)
            self.assertNotIn('Mastermind', g.g.notes)  # the Demon's death did not end the game


class EvilMayorTests(Test):
    def test_the_mayors_team_wins(self):
        for team in ('good', 'evil'):
            g = self.game(['Mayor', T1, T2, T3, 'Poisoner', 'Imp', T4])
            g.g[A].alignment = team
            kill(g, C, D, E, G)
            rules('Mayor').end_of_day(g, g.g[A])
            self.assertEqual(g.g.winner, team)


class StarpassTests(Test):
    def starpass(self, against):
        g = self.game([T1, T2, T3, "Devil's Advocate", 'Poisoner', 'Imp', T4])
        g.g.add(State('safe', F, until=None, against=against))
        self.as_role(2, D, "Devil's Advocate", [A])
        self.as_role(2, E, 'Poisoner', [A])
        self.as_role(2, F, 'Imp', [F])
        run(g.night(2))
        return g.g[F].alive

    def test_only_a_protection_from_the_demon_stops_it(self):
        self.assertFalse(self.starpass('execution'))  # the Devil's Advocate's
        self.assertTrue(self.starpass('demon'))       # the Monk's
        self.assertTrue(self.starpass('any'))

    def test_the_monks_protection_counts_behind_another_players(self):
        g = self.game([T1, T2, T3, 'Monk', 'Poisoner', 'Imp', T4])
        g.g.add(State('safe', A, until=None, against='execution'))
        self.as_role(2, D, 'Monk', [F])
        self.as_role(2, E, 'Poisoner', [A])
        self.as_role(2, F, 'Imp', [F])
        run(g.night(2))
        self.assertTrue(g.g[F].alive)


class ChefTests(unittest.TestCase):
    CHARS = ['Chef', 'Imp', 'Recluse', 'Poisoner', 'Monk', 'Empath', 'Soldier']

    def values(self, script, chars=None):
        chars = chars or self.CHARS
        g = Grimoire([A, B, C, D, E, F, G], chars, script=script)
        choice = chef_choice(g, g[A])
        shown = {choice.options(random.Random(i))['number'] for i in range(300)}
        return [v['number'] for v in choice.values], shown

    def test_the_recluse_registers_for_each_pair_except_in_the_frozen_protocol(self):
        frozen, by_pair = Script('tb'), Script('tb')
        by_pair.chef_by_pair = True
        self.assertEqual(self.values(frozen), ([0, 2], {0, 2}))
        self.assertEqual(self.values(by_pair), ([0, 1, 2], {0, 1, 2}))
        self.assertEqual((protocol(frozen), protocol(by_pair)), ('v17', 'v17-chef-by-pair'))

    def test_a_certain_pair_always_counts(self):
        script = Script('tb')
        script.chef_by_pair = True
        chars = ['Chef', 'Imp', 'Poisoner', 'Recluse', 'Monk', 'Empath', 'Soldier']
        self.assertEqual(self.values(script, chars), ([1, 2], {1, 2}))


class EvilTwinMeetingTests(Test):
    CHARS = [T1, T2, T3, T4, 'Evil Twin', 'Imp', 'Soldier']

    def met(self):
        return bool(self.told(E, 'your twin is')), bool(self.told(B, 'is the Evil Twin'))

    def test_they_learn_each_other_once_the_evil_twin_is_sober_and_healthy(self):
        g = self.game(self.CHARS)
        g.g.notes['Twins'] = {E: B}
        self.poison(E)
        run(g.night(1))
        self.assertEqual(self.met(), (False, False))
        self.as_role(2, F, 'Imp', [G])
        run(g.night(2))
        self.assertEqual(self.met(), (False, False))
        healthy(g, E)
        self.assertFalse(g.g.blocked('good'))  # not met yet: their wins and losses do not apply
        self.as_role(3, F, 'Imp', [G])
        run(g.night(3))
        self.assertEqual(self.met(), (True, True))
        self.assertTrue(g.g.blocked('good'))
        self.as_role(4, F, 'Imp', [G])
        run(g.night(4))
        self.assertEqual(len(self.told(E, 'your twin is')), 1)  # told once
        g.execute(B)
        self.assertEqual(g.g.winner, 'evil')

    def test_a_poisoned_player_made_the_evil_twin(self):
        g = self.game([T1, T2, T3, T4, 'Poisoner', 'Imp', 'Soldier'], extra=['Evil Twin'],
                      forced={'Twin': {'players': [B]}})
        self.poison(E)
        run(g.change(g.g[E], 'Evil Twin'))
        self.assertEqual(self.met(), (False, False))
        g.execute(B)
        self.assertIsNone(g.g.winner)

    def test_twins_who_have_met_are_not_told_again_after_a_poisoning(self):
        g = self.game(self.CHARS)
        g.g.notes['Twins'] = {E: B}
        run(g.night(1))
        self.assertEqual(self.met(), (True, True))
        self.poison(E)
        self.as_role(2, F, 'Imp', [G])
        run(g.night(2))
        healthy(g, E)
        self.as_role(3, F, 'Imp', [G])
        run(g.night(3))
        self.assertEqual(len(self.told(E, 'your twin is')), 1)


class KingTests(Test):
    CHARS = ['King', T1, T2, T3, T4, 'Imp', 'Soldier']

    def test_the_demon_is_told_once_the_king_is_sober_and_healthy(self):
        g = self.game(self.CHARS)
        self.poison(A)
        run(g.night(1))
        self.assertFalse(self.told(F, 'is the King'))
        healthy(g, A)
        for n in (2, 3):
            self.as_role(n, F, 'Imp', [G])
            run(g.night(n))
        self.assertEqual(len(self.told(F, f'{A} is the King')), 1)

    def test_a_new_demon_is_not_told_of_a_poisoned_king(self):
        g = self.game(self.CHARS)
        run(g.night(1))
        self.poison(A)
        run(g.change(g.g[B], 'Imp'))
        self.assertFalse(self.told(B, 'is the King'))


class PreacherTests(Test):
    CHARS = ['Preacher', 'Recluse', T1, T2, 'Poisoner', 'Imp', 'Soldier']

    def preach(self, yes, target=B):
        g = self.game(self.CHARS, forced={'Preacher:': {'yes': yes}})
        self.as_role(1, A, 'Preacher', [target])
        self.as_role(1, E, 'Poisoner', [C])
        run(g.night(1))
        return g

    def test_the_recluse_may_register_as_a_minion_and_lose_their_ability(self):
        g = self.preach(True)
        self.assertTrue(self.told(B, 'the Preacher selected you'))
        self.assertTrue(g.g.has(g.g[B], 'no ability'))
        self.assertEqual((g.g[B].character, g.g[B].evil, g.g.registers_evil(g.g[B])), ('Recluse', False, {False}))
        self.poison(A)  # a poisoned Preacher: the Recluse has their ability again
        self.assertEqual(g.g.registers_evil(g.g[B]), {True, False})
        healthy(g, A)
        self.assertEqual(g.g.registers_evil(g.g[B]), {False})
        kill(g, A)
        self.assertEqual(g.g.registers_evil(g.g[B]), {True, False})

    def test_or_not_and_never_another_outsider_or_a_townsfolk(self):
        g = self.preach(False)
        self.assertFalse(self.told(B, 'Preacher'))
        self.assertFalse(g.g.has(g.g[B], 'no ability'))
        g = self.preach(True, target=C)
        self.assertFalse(self.told(C, 'Preacher'))
        self.assertFalse(g.g.has(g.g[C], 'no ability'))


if __name__ == '__main__':
    unittest.main()
